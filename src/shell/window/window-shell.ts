import type { RigCalibration } from "../../assets/rig-manifest";

export interface WindowShell {
  close(): Promise<void>;
  /** 切换整窗穿透状态。ignore=true 时鼠标事件穿透到下层。 */
  setPassthrough(ignore: boolean): Promise<void>;
  loadRigCalibration(): Promise<RigCalibration | null>;
  saveRigCalibration(calibration: RigCalibration): Promise<string>;
}

export const VERIFIED_WINDOW_SHELL_CAPABILITIES = {
  transparent: true,
  decorations: false,
  alwaysOnTop: true,
  skipTaskbar: true,
  explicitExit: true,
  trayExit: true,
  hitRegionPassthrough: true,
} as const;
