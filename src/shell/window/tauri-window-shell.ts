import { invoke } from "@tauri-apps/api/core";
import { getCurrentWindow } from "@tauri-apps/api/window";
import type { RigCalibration } from "../../assets/rig-manifest";
import type { WindowShell } from "./window-shell";

export class TauriWindowShell implements WindowShell {
  async close(): Promise<void> {
    await getCurrentWindow().close();
  }

  async loadRigCalibration(): Promise<RigCalibration | null> {
    return invoke<RigCalibration | null>("load_rig_calibration");
  }

  async saveRigCalibration(calibration: RigCalibration): Promise<string> {
    return invoke<string>("save_rig_calibration", { calibration });
  }
}
