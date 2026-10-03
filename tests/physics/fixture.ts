import manifestJson from "../../public/assets/manifests/flork.rig.json";
import { assertRigManifest, type RigManifest } from "../../src/assets/rig-manifest";

export function loadTestManifest(): RigManifest {
  const manifest: unknown = structuredClone(manifestJson);
  assertRigManifest(manifest);
  return manifest;
}
