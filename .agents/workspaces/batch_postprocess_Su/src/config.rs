use std::{fs, path::PathBuf};

use aviutl2::{AnyResult, config::app_data_path};

const PLUGIN_DIR: &str = "BatchPostProcess_Su";
const SCRIPT_CONFIG_FILE: &str = "script.txt";

fn plugin_data_dir() -> PathBuf {
    app_data_path().join("Plugin").join(PLUGIN_DIR)
}

fn script_config_path() -> PathBuf {
    plugin_data_dir().join(SCRIPT_CONFIG_FILE)
}

pub(crate) fn load_script() -> AnyResult<Option<PathBuf>> {
    let path = script_config_path();
    let content = match fs::read_to_string(path) {
        Ok(content) => content,
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => return Ok(None),
        Err(error) => return Err(error.into()),
    };

    let script = content.trim();
    if script.is_empty() {
        return Ok(None);
    }

    Ok(Some(PathBuf::from(script)))
}

pub(crate) fn select_script() -> AnyResult<Option<PathBuf>> {
    let selected = native_dialog::FileDialogBuilder::default()
        .set_title("BatchPostProcess_Su スクリプトを選択")
        .add_filter("スクリプト", ["bat", "cmd", "ps1", "exe"])
        .open_single_file()
        .show()?;

    let Some(path) = selected else {
        return Ok(None);
    };

    let data_dir = plugin_data_dir();
    fs::create_dir_all(&data_dir)?;
    fs::write(script_config_path(), path.to_string_lossy().as_bytes())?;
    tracing::info!("BatchPostProcess_Su script configured: {:?}", path);
    Ok(Some(path))
}
