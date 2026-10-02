import { invoke } from "@tauri-apps/api/core";
import { getCurrentWindow } from "@tauri-apps/api/window";
import type { RigOverrides } from "../physics/types";

export async function closePrototypeWindow(): Promise<void> {
  await getCurrentWindow().close();
}

export async function loadRigOverrides(): Promise<RigOverrides | null> {
  return invoke<RigOverrides | null>("load_rig_manifest");
}

export async function saveRigOverrides(overrides: RigOverrides): Promise<string> {
  return invoke<string>("save_rig_manifest", { manifest: overrides });
}
