import type {
  AnchorId,
  LimbConfig,
  LimbId,
  RigManifest,
  RigOverrides,
  Vec2,
} from "../physics/types";

const limb = (
  id: LimbId,
  elementId: string,
  anchorId: AnchorId,
  anchor: Vec2,
  restTip: Vec2,
): LimbConfig => ({
  id,
  elementId,
  anchorId,
  anchor,
  restTip,
  minLengthRatio: 0.72,
});

export const SOURCE_FLORK_SHA256 =
  "2E9FDFBFF6E96869A2E1BC4700FB71F1B99AE406D882F6B8020BF020FA69B7FA";

export const DEFAULT_RIG_MANIFEST: RigManifest = {
  schemaVersion: 1,
  sourceSha256: SOURCE_FLORK_SHA256,
  parts: {
    body: "flork-body",
    face: "flork-face",
    limbs: {
      arm_left: "flork-arm-left",
      arm_right: "flork-arm-right",
      leg_left: "flork-leg-left",
      leg_right: "flork-leg-right",
    },
  },
  bodyBounds: {
    x: 39.84,
    y: 16.02,
    width: 62.27,
    height: 86.63,
  },
  limbs: {
    arm_left: limb(
      "arm_left",
      "flork-arm-left",
      "shoulder_left",
      { x: 43.841586, y: 44.643565 },
      { x: 27.801981, y: 82.603961 },
    ),
    arm_right: limb(
      "arm_right",
      "flork-arm-right",
      "shoulder_right",
      { x: 96.237626, y: 45.712873 },
      { x: 112.81188, y: 76.188119 },
    ),
    leg_left: limb(
      "leg_left",
      "flork-leg-left",
      "hip_left",
      { x: 56.138616, y: 93.297031 },
      { x: 51.326734, y: 120.83169 },
    ),
    leg_right: limb(
      "leg_right",
      "flork-leg-right",
      "hip_right",
      { x: 83.673269, y: 93.831685 },
      { x: 89.554457, y: 120.56436 },
    ),
  },
};

export const ANCHOR_TO_LIMB: Record<AnchorId, LimbId> = {
  shoulder_left: "arm_left",
  shoulder_right: "arm_right",
  hip_left: "leg_left",
  hip_right: "leg_right",
};

export function applyRigOverrides(
  manifest: RigManifest,
  overrides: RigOverrides | null,
): RigManifest {
  if (!overrides || overrides.schemaVersion !== 1) {
    return structuredClone(manifest);
  }

  const next = structuredClone(manifest);
  for (const [anchorId, anchor] of Object.entries(overrides.anchors) as Array<
    [AnchorId, Vec2]
  >) {
    const limbId = ANCHOR_TO_LIMB[anchorId];
    if (limbId && Number.isFinite(anchor.x) && Number.isFinite(anchor.y)) {
      next.limbs[limbId].anchor = { ...anchor };
    }
  }
  return next;
}

export function createRigOverrides(manifest: RigManifest): RigOverrides {
  return {
    schemaVersion: 1,
    anchors: {
      shoulder_left: { ...manifest.limbs.arm_left.anchor },
      shoulder_right: { ...manifest.limbs.arm_right.anchor },
      hip_left: { ...manifest.limbs.leg_left.anchor },
      hip_right: { ...manifest.limbs.leg_right.anchor },
    },
  };
}
