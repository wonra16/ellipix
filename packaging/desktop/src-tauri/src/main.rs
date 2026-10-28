// Ellipix desktop app: the local desk (apps/desk) in its own window. The window shows the splash / component chooser
// (../ui), the helper app/masaustu/masaustu.py starts the bundled desk hidden on a free loopback port, the window then
// opens it. Quitting stops the desk an app window opened. The desk code is the same one the browser and the web beta use.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::path::PathBuf;
use std::process::Command;
use std::sync::atomic::{AtomicBool, Ordering};
use tauri::{AppHandle, Manager, RunEvent, Url, WebviewUrl, WebviewWindowBuilder};

/// Settings › App components links here (apps/desk/web/bolumler/ayarlar.js); .invalid never resolves on a network.
const SETTINGS_HOST: &str = "masaustu.ellipix.invalid";
/// true once this app started the desk itself (a desk already running from the browser package is left alone)
static OWNER: AtomicBool = AtomicBool::new(false);

fn package(app: &AppHandle) -> PathBuf {
    let dir = app.path().resource_dir().expect("resource dir");
    // a plain path for Python, without the \\?\ prefix Windows APIs may add
    let plain = dir.to_string_lossy().trim_start_matches(r"\\?\").to_string();
    PathBuf::from(plain).join("Ellipix")
}

fn helper(app: &AppHandle, args: &[&str]) -> Result<String, String> {
    let root = package(app);
    // Windows: the package's embedded Python. Linux: the system python3 (the desk is stdlib only; hazirla.py --linux)
    #[cfg(windows)]
    let python = root.join("python").join("python.exe");
    #[cfg(not(windows))]
    let python = PathBuf::from("python3");
    let mut cmd = Command::new(python);
    // our own code ships as .pyc on Windows (defter #310); Linux keeps the source for the system python3
    let compiled = root.join("app").join("masaustu").join("masaustu.pyc");
    let script = if compiled.is_file() { compiled } else { root.join("app").join("masaustu").join("masaustu.py") };
    cmd.arg("-I").arg(script).args(args);
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        cmd.creation_flags(0x0800_0000); // CREATE_NO_WINDOW: no console flash
    }
    let out = cmd.output().map_err(|e| format!("Yardımcı başlatılamadı: {e}"))?;
    if out.status.success() {
        Ok(String::from_utf8_lossy(&out.stdout).trim().to_string())
    } else {
        let err = String::from_utf8_lossy(&out.stderr).to_string();
        Err(err.chars().skip(err.chars().count().saturating_sub(900)).collect())
    }
}

async fn blocking(app: AppHandle, args: Vec<String>) -> Result<String, String> {
    tauri::async_runtime::spawn_blocking(move || {
        let refs: Vec<&str> = args.iter().map(String::as_str).collect();
        helper(&app, &refs)
    })
    .await
    .map_err(|e| e.to_string())?
}

/// The desk, the splash and the settings link stay in the window; every other web address is a link out.
fn is_local(url: &Url) -> bool {
    matches!(url.host_str(), Some("127.0.0.1" | "localhost" | "tauri.localhost" | SETTINGS_HOST))
}

fn open_outside(url: &str) {
    #[cfg(windows)]
    let r = {
        use std::os::windows::process::CommandExt;
        // the shell's own URL handler: the default browser, no console, the address is one argument (no cmd parsing)
        Command::new("rundll32").args(["url.dll,FileProtocolHandler", url]).creation_flags(0x0800_0000).spawn()
    };
    #[cfg(not(windows))]
    let r = Command::new("xdg-open").arg(url).spawn();
    let _ = r;
}

/// First run: the component list. Otherwise: starts the desk and returns its address.
#[tauri::command]
async fn ac(app: AppHandle) -> Result<String, String> {
    // the program file's own path: the start-at-login entry follows it (RotaHQ.exe before the rename)
    let exe = std::env::current_exe().map_err(|e| e.to_string())?;
    let out = blocking(app, vec!["ac".into(), exe.to_string_lossy().into_owned()]).await?;
    let v: serde_json::Value = serde_json::from_str(&out).map_err(|e| e.to_string())?;
    if v["sahip"].as_bool() == Some(true) {
        OWNER.store(true, Ordering::SeqCst);
    }
    Ok(out)
}

/// After the person's yes on a half-finished data folder: the last whole copy back, then the desk opens.
#[tauri::command]
async fn onar(app: AppHandle) -> Result<String, String> {
    let out = blocking(app, vec!["onar".into()]).await?;
    let v: serde_json::Value = serde_json::from_str(&out).map_err(|e| e.to_string())?;
    if v["sahip"].as_bool() == Some(true) {
        OWNER.store(true, Ordering::SeqCst);
    }
    Ok(out)
}

#[tauri::command]
async fn bilesenler(app: AppHandle) -> Result<String, String> {
    blocking(app, vec!["bilesenler".into()]).await
}

#[tauri::command]
async fn kaydet(app: AppHandle, secim: String) -> Result<String, String> {
    let exe = std::env::current_exe().map_err(|e| e.to_string())?;
    blocking(app, vec!["kaydet".into(), secim, exe.to_string_lossy().into_owned()]).await
}

/// The window starts hidden and the splash shows it after its first paint: no white WebView flash.
#[tauri::command]
fn hazir(window: tauri::WebviewWindow) {
    let _ = window.show();
}

fn main() {
    tauri::Builder::default()
        // one window: a second start (the installer's own launch plus the person's) brings this one forward, because
        // two windows share one desk and closing the one that started it left the other with no desk behind it
        .plugin(tauri_plugin_single_instance::init(|app, _args, _cwd| {
            if let Some(w) = app.get_webview_window("main") {
                let _ = w.unminimize();
                let _ = w.show();
                let _ = w.set_focus();
            }
        }))
        .invoke_handler(tauri::generate_handler![ac, onar, bilesenler, kaydet, hazir])
        .setup(|app| {
            let handle = app.handle().clone();
            WebviewWindowBuilder::new(app, "main", WebviewUrl::App("index.html".into()))
                .title("Ellipix")
                .inner_size(1280.0, 820.0)
                .min_inner_size(880.0, 600.0)
                .center()
                .visible(false)
                // lets the desk show app-only rows (Settings › App components); browsers never set it
                .initialization_script("window.ELLIPIX_MASAUSTU = 1;")
                .on_navigation(move |url: &Url| {
                    // a link out of the desk (the desk page sends it here, web/cekirdek.js): the person's own browser
                    if matches!(url.scheme(), "http" | "https") && !is_local(url) {
                        open_outside(url.as_str());
                        return false;
                    }
                    if url.host_str() == Some(SETTINGS_HOST) {
                        let h = handle.clone();
                        std::thread::spawn(move || {
                            if let (Some(w), Ok(u)) = (h.get_webview_window("main"), Url::parse("http://tauri.localhost/index.html#bilesenler")) {
                                let _ = w.navigate(u);
                            }
                        });
                        return false;
                    }
                    true
                })
                .build()?;
            let late = app.handle().clone();
            std::thread::spawn(move || {
                // safety net: if the page never says it is ready, show the window anyway
                std::thread::sleep(std::time::Duration::from_secs(4));
                if let Some(w) = late.get_webview_window("main") {
                    let _ = w.show();
                }
            });
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("Ellipix could not start")
        .run(|app, event| {
            // no tray: closing the window stops the desk and the agent bridge an app window opened (the helper
            // leaves a desk from `ellipix start` alone); before, a desk this window only joined kept running
            if let RunEvent::Exit = event {
                let owner = if OWNER.load(Ordering::SeqCst) { "--sahip" } else { "" };
                let _ = helper(app, &["dur", owner]);
            }
        });
}
