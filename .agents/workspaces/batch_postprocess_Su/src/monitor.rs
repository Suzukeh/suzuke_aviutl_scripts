use std::{
    fs,
    io::Write,
    path::Path,
    process::Command,
    sync::atomic::{AtomicBool, Ordering},
    sync::{Arc, Mutex},
    thread,
    time::{Duration, SystemTime},
};

use aviutl2::{AnyResult, config::app_data_path, generic::EditState};

use crate::EDIT_HANDLE;

const POLL_INTERVAL: Duration = Duration::from_millis(500);

fn record(message: String) {
    tracing::info!("{}", message);

    let data_root = app_data_path();
    let plugin_root = data_root.join("Plugin").join("BatchPostProcess_Su");
    if let Err(error) = fs::create_dir_all(&plugin_root) {
        tracing::warn!("Failed to create phase 1 log directory: {}", error);
        return;
    }

    let path = plugin_root.join("phase1.log");
    match fs::OpenOptions::new().create(true).append(true).open(path) {
        Ok(mut file) => {
            if let Err(error) = writeln!(file, "{:?} {}", SystemTime::now(), message) {
                tracing::warn!("Failed to write phase 1 log: {}", error);
            }
        }
        Err(error) => tracing::warn!("Failed to open phase 1 log: {}", error),
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
struct BatchSnapshot {
    completed: Vec<String>,
    temporary: Vec<String>,
}

impl BatchSnapshot {
    fn read() -> Self {
        let data_root = app_data_path();
        let batch_root = data_root.join("Batch");

        Self {
            completed: read_matching_files(&batch_root, |name| name.ends_with(".completed.aup2")),
            temporary: read_matching_files(&data_root, |name| name.ends_with(".batch.tmp")),
        }
    }
}

fn read_matching_files(root: &Path, predicate: impl Fn(&str) -> bool) -> Vec<String> {
    let mut names = match fs::read_dir(root) {
        Ok(entries) => entries
            .filter_map(Result::ok)
            .filter_map(|entry| {
                let file_type = entry.file_type().ok()?;
                if !file_type.is_file() {
                    return None;
                }
                let name = entry.file_name().to_string_lossy().into_owned();
                predicate(&name).then_some(name)
            })
            .collect(),
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => Vec::new(),
        Err(error) => {
            tracing::warn!(
                "Failed to read batch monitor directory {:?}: {}",
                root,
                error
            );
            Vec::new()
        }
    };
    names.sort_unstable();
    names
}

#[derive(Debug)]
struct ArmedSession {
    started_at: SystemTime,
    baseline: BatchSnapshot,
    saw_save: bool,
    completion_handled: bool,
}

#[derive(Debug, Default)]
struct MonitorState {
    session: Option<ArmedSession>,
}

#[derive(Debug)]
pub(crate) struct MonitorController {
    state: Arc<Mutex<MonitorState>>,
    stop: Arc<AtomicBool>,
    started: AtomicBool,
    thread: Mutex<Option<thread::JoinHandle<()>>>,
}

impl MonitorController {
    pub(crate) fn new() -> Self {
        Self {
            state: Arc::new(Mutex::new(MonitorState::default())),
            stop: Arc::new(AtomicBool::new(false)),
            started: AtomicBool::new(false),
            thread: Mutex::new(None),
        }
    }

    pub(crate) fn start(&self) {
        if self
            .started
            .compare_exchange(false, true, Ordering::AcqRel, Ordering::Acquire)
            .is_err()
        {
            return;
        }

        let state = Arc::clone(&self.state);
        let stop = Arc::clone(&self.stop);
        let handle = thread::Builder::new()
            .name("batch-postprocess-su-monitor".to_string())
            .spawn(move || run_monitor(state, stop))
            .expect("failed to start batch monitor thread");
        *self.thread.lock().expect("monitor thread handle poisoned") = Some(handle);
    }

    pub(crate) fn arm(&self) -> AnyResult<()> {
        let snapshot = BatchSnapshot::read();
        let mut state = self.state.lock().expect("monitor state poisoned");
        state.session = Some(ArmedSession {
            started_at: SystemTime::now(),
            baseline: snapshot.clone(),
            saw_save: false,
            completion_handled: false,
        });
        record(format!(
            "armed: completed={}, temporary={}",
            snapshot.completed.len(),
            snapshot.temporary.len()
        ));
        Ok(())
    }

    pub(crate) fn disarm(&self) {
        let mut state = self.state.lock().expect("monitor state poisoned");
        if state.session.take().is_some() {
            record("disarmed".to_string());
        } else {
            record("disarm requested while idle".to_string());
        }
    }

    pub(crate) fn log_status(&self) {
        let snapshot = BatchSnapshot::read();
        let state = self.state.lock().expect("monitor state poisoned");
        let armed = state.session.is_some();
        let saw_save = state
            .session
            .as_ref()
            .is_some_and(|session| session.saw_save);
        let edit_state = EDIT_HANDLE.get_edit_state();
        record(format!(
            "status: armed={}, saw_save={}, edit_state={:?}, completed={:?}, temporary={:?}",
            armed, saw_save, edit_state, snapshot.completed, snapshot.temporary
        ));
    }
}

impl Drop for MonitorController {
    fn drop(&mut self) {
        self.stop.store(true, Ordering::Release);
        let handle = self
            .thread
            .get_mut()
            .expect("monitor thread handle poisoned")
            .take();
        if let Some(handle) = handle {
            if let Err(error) = handle.join() {
                tracing::error!("BatchPostProcess_Su monitor thread panicked: {:?}", error);
            }
        }
    }
}

fn run_monitor(state: Arc<Mutex<MonitorState>>, stop: Arc<AtomicBool>) {
    let mut previous_snapshot: Option<BatchSnapshot> = None;
    let mut previous_edit_state: Option<EditState> = None;

    while !stop.load(Ordering::Acquire) {
        let snapshot = BatchSnapshot::read();
        if previous_snapshot.as_ref() != Some(&snapshot) {
            record(format!(
                "files changed: completed={:?}, temporary={:?}",
                snapshot.completed, snapshot.temporary
            ));
            previous_snapshot = Some(snapshot.clone());
        }

        let edit_state = if EDIT_HANDLE.is_ready() {
            match EDIT_HANDLE.get_edit_state() {
                Ok(state) => Some(state),
                Err(error) => {
                    tracing::warn!("Failed to read AviUtl2 edit state: {}", error);
                    None
                }
            }
        } else {
            None
        };
        let prior_edit_state = previous_edit_state;
        if edit_state != previous_edit_state {
            record(format!("edit state changed: {:?}", edit_state));
        }

        let mut state = state.lock().expect("monitor state poisoned");
        let mut possible_completion = false;
        if let Some(session) = state.session.as_mut() {
            if edit_state == Some(EditState::Save) {
                if !session.saw_save {
                    record("observed output start".to_string());
                }
                session.saw_save = true;
            }

            if session.saw_save
                && prior_edit_state == Some(EditState::Save)
                && edit_state == Some(EditState::Edit)
                && snapshot.completed != session.baseline.completed
                && !session.completion_handled
            {
                session.completion_handled = true;
                let elapsed = session
                    .started_at
                    .elapsed()
                    .map(|duration| duration.as_secs_f32())
                    .unwrap_or_default();
                record(format!("possible batch completion after {:.1}s", elapsed));
                possible_completion = true;
            }
        }

        previous_edit_state = edit_state;
        drop(state);

        if possible_completion {
            launch_configured_script();
        }
        thread::sleep(POLL_INTERVAL);
    }

}

fn launch_configured_script() {
    let script = match crate::config::load_script() {
        Ok(Some(path)) => path,
        Ok(None) => {
            record("completion observed but no script is configured".to_string());
            return;
        }
        Err(error) => {
            record(format!("failed to load script configuration: {}", error));
            return;
        }
    };

    let working_dir = script.parent().unwrap_or_else(|| Path::new("."));
    let extension = script
        .extension()
        .and_then(|extension| extension.to_str())
        .map(|extension| extension.to_ascii_lowercase());

    let result = match extension.as_deref() {
        Some("bat") | Some("cmd") => Command::new("cmd.exe")
            .args(["/d", "/c"])
            .arg(&script)
            .current_dir(working_dir)
            .spawn(),
        Some("ps1") => Command::new("pwsh.exe")
            .args(["-NoProfile", "-File"])
            .arg(&script)
            .current_dir(working_dir)
            .spawn()
            .or_else(|_| {
                Command::new("powershell.exe")
                    .args(["-NoProfile", "-File"])
                    .arg(&script)
                    .current_dir(working_dir)
                    .spawn()
            }),
        _ => Command::new(&script).current_dir(working_dir).spawn(),
    };

    match result {
        Ok(child) => record(format!(
            "completion script started: path={:?}, pid={}",
            script,
            child.id()
        )),
        Err(error) => record(format!(
            "failed to start completion script: path={:?}, error={}",
            script, error
        )),
    }
}
