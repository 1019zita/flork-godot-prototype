import type { SceneLayoutConfig } from "../../render/workshop/scene-layout";
import type { RigCalibration } from "../../assets/rig-manifest";
import type { CursorPosition, WindowShell } from "./window-shell";

export class BrowserWindowShell implements WindowShell {
  async close(): Promise<void> {
    window.close();
  }

  async setPassthrough(_ignore: boolean): Promise<void> {
    // Vite preview has no native window to put into passthrough mode.
  }

  async onCursorMoved(handler: (position: CursorPosition) => void): Promise<() => void> {
    const listener = (event: PointerEvent): void => {
      handler({ x: event.clientX, y: event.clientY });
    };
    window.addEventListener("pointermove", listener);
    return () => window.removeEventListener("pointermove", listener);
  }

  async loadRigCalibration(): Promise<RigCalibration | null> {
    return null;
  }

  async saveRigCalibration(_calibration: RigCalibration): Promise<string> {
    return "browser-preview";
  }
  async loadSceneLayout(): Promise<SceneLayoutConfig | null> {
    try {
      const raw = localStorage.getItem("flork_scene_layout");
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  async saveSceneLayout(layout: SceneLayoutConfig): Promise<string> {
    try {
      localStorage.setItem("flork_scene_layout", JSON.stringify(layout));
      return "browser-localStorage";
    } catch (error) {
      return String(error);
    }
  }
}
