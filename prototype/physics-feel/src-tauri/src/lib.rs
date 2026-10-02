use std::fs;

use tauri::Manager;

const MANIFEST_FILE: &str = "prototype-rig-manifest.json";

#[tauri::command]
fn load_rig_manifest(app: tauri::AppHandle) -> Result<Option<serde_json::Value>, String> {
    let path = app
        .path()
        .app_config_dir()
        .map_err(|error| error.to_string())?
        .join(MANIFEST_FILE);

    if !path.exists() {
        return Ok(None);
    }

    let contents = fs::read_to_string(&path).map_err(|error| error.to_string())?;
    let value = serde_json::from_str(&contents).map_err(|error| error.to_string())?;
    Ok(Some(value))
}

#[tauri::command]
fn save_rig_manifest(app: tauri::AppHandle, manifest: serde_json::Value) -> Result<String, String> {
    let config_dir = app
        .path()
        .app_config_dir()
        .map_err(|error| error.to_string())?;
    fs::create_dir_all(&config_dir).map_err(|error| error.to_string())?;

    let path = config_dir.join(MANIFEST_FILE);
    let contents = serde_json::to_string_pretty(&manifest).map_err(|error| error.to_string())?;
    fs::write(&path, contents).map_err(|error| error.to_string())?;
    Ok(path.to_string_lossy().into_owned())
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![
            load_rig_manifest,
            save_rig_manifest
        ])
        .run(tauri::generate_context!())
        .expect("error while running FlorkPet physics-feel prototype");
}
