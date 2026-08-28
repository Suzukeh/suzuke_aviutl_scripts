use aviutl2::{AnyResult, generic::GlobalEditHandle};

mod config;
mod monitor;

pub(crate) static EDIT_HANDLE: GlobalEditHandle = GlobalEditHandle::new();

#[aviutl2::plugin(GenericPlugin)]
pub struct BatchPostProcessSu {
    monitor: monitor::MonitorController,
}

impl aviutl2::generic::GenericPlugin for BatchPostProcessSu {
    fn new(_info: aviutl2::AviUtl2Info) -> AnyResult<Self> {
        Self::init_logging();
        tracing::info!("Initializing BatchPostProcess_Su phase 1");

        Ok(Self {
            monitor: monitor::MonitorController::new(),
        })
    }

    fn plugin_info(&self) -> aviutl2::generic::GenericPluginTable {
        aviutl2::generic::GenericPluginTable {
            name: "BatchPostProcess_Su".to_string(),
            information: format!(
                "Batch output monitor for AviUtl2 / v{} / phase 1",
                env!("CARGO_PKG_VERSION")
            ),
        }
    }

    fn register(&mut self, registry: &mut aviutl2::generic::HostAppHandle) {
        EDIT_HANDLE.init(registry.create_edit_handle());
        registry.register_menus::<Self>();
        self.monitor.start();
        tracing::info!("BatchPostProcess_Su monitor started");
    }
}

impl BatchPostProcessSu {
    fn init_logging() {
        aviutl2::tracing_subscriber::fmt()
            .with_max_level(if cfg!(debug_assertions) {
                tracing::Level::DEBUG
            } else {
                tracing::Level::INFO
            })
            .event_format(aviutl2::logger::AviUtl2Formatter)
            .with_writer(aviutl2::logger::AviUtl2LogWriter)
            .init();
    }
}

#[aviutl2::generic::menus]
impl BatchPostProcessSu {
    #[edit(name = "BatchPostProcess_Su\\スクリプトを設定")]
    fn configure_script(&mut self) -> AnyResult<()> {
        config::select_script()?;
        Ok(())
    }

    #[edit(name = "BatchPostProcess_Su\\監視開始")]
    fn arm_monitor(&mut self) -> AnyResult<()> {
        self.monitor.arm()?;
        Ok(())
    }

    #[edit(name = "BatchPostProcess_Su\\監視停止")]
    fn disarm_monitor(&mut self) -> AnyResult<()> {
        self.monitor.disarm();
        Ok(())
    }

    #[edit(name = "BatchPostProcess_Su\\状態をログ出力")]
    fn log_status(&mut self) -> AnyResult<()> {
        self.monitor.log_status();
        Ok(())
    }
}

aviutl2::register_generic_plugin!(BatchPostProcessSu);
