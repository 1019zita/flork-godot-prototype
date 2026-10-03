import type { RigCalibration } from "../../assets/rig-manifest";

export interface WindowShell {
  close(): Promise<void>;
  loadRigCalibration(): Promise<RigCalibration | null>;
  saveRigCalibration(calibration: RigCalibration): Promise<string>;
}

export const VERIFIED_WINDOW_SHELL_CAPABILITIES = {
  transparent: true,
  decorations: false,
  alwaysOnTop: true,
  skipTaskbar: true,
  explicitExit: true,
} as const;
