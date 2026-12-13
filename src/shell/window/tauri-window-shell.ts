import type { SceneLayoutConfig } from "../../render/workshop/scene-layout";
import { invoke } from "@tauri-apps/api/core";
import { getCurrentWindow } from "@tauri-apps/api/window";
import type { RigCalibration } from "../../assets/rig-manifest";
import type { CursorPosition, WindowShell } from "./window-shell";

/** 后端 `cursor-moved` 事件的负载：客户区物理像素。 */
interface PhysicalCursorPosition {
  x: number;
  y: number;
}

export class TauriWindowShell implements WindowShell {
  async close(): Promise<void> {
    await getCurrentWindow().close();
  }

  async setPassthrough(ignore: boolean): Promise<void> {
    await getCurrentWindow().setIgnoreCursorEvents(ignore);
  }

  async onCursorMoved(handler: (position: CursorPosition) => void): Promise<() => void> {
    return getCurrentWindow().listen<PhysicalCursorPosition>("cursor-moved", (event) => {
      const scale = window.devicePixelRatio || 1;
      handler({ x: event.payload.x / scale, y: event.payload.y / scale });
    });
  }

  async loadRigCalibration(): Promise<RigCalibration | null> {
    return invoke<RigCalibration | null>("load_rig_calibration");
  }

  async saveRigCalibration(calibration: RigCalibration): Promise<string> {
    return invoke<string>("save_rig_calibration", { calibration });
  }
  async loadSceneLayout(): Promise<SceneLayoutConfig | null> {
    return invoke<SceneLayoutConfig | null>("load_scene_layout");
  }

  async saveSceneLayout(layout: SceneLayoutConfig): Promise<string> {
    return invoke<string>("save_scene_layout", { layout });
  }
}
