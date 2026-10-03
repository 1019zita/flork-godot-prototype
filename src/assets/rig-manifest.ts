import type {
  AnchorId,
  LimbId,
  LimbRig,
  PhysicsRuntimeConfig,
  Vec2,
} from "../physics/shared/types";

type Pair = [number, number];

interface ManifestLimb {
  elementId: string;
  physicsElementId: string;
  anchorId: AnchorId;
  anchorLocal: Pair;
  restTipLocal: Pair;
  minLengthRatio: number;
}

export interface RigManifest {
  schemaVersion: 1;
  id: "flork";
  svg: string;
  source: {
    path: string;
    sha256: string;
  };
  viewBox: [number, number, number, number];
  rootElementId: string;
  parts: {
    body: { elementId: string };
    face: { elementId: string };
    head: { elementId: string };
    torso: { elementId: string };
    limbs: Record<LimbId, ManifestLimb>;
  };
  bodyBounds: { x: number; y: number; width: number; height: number };
  hitRegions: Array<{
    id: "body";
    shape: "ellipse";
    center: Pair;
    radius: Pair;
  }>;
  physics: PhysicsRuntimeConfig;
}

export interface RigCalibration {
  schemaVersion: 1;
  rigId: "flork";
  anchors: Record<AnchorId, Pair>;
}

const LIMB_IDS: LimbId[] = ["arm_left", "arm_right", "leg_left", "leg_right"];

export async function loadRigManifest(path: string): Promise<RigManifest> {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`Failed to load rig manifest: ${response.status}`);
  const value: unknown = await response.json();
  assertRigManifest(value);
  return value;
}

export function assertRigManifest(value: unknown): asserts value is RigManifest {
  if (!isRecord(value) || value.schemaVersion !== 1 || value.id !== "flork") {
    throw new Error("Invalid rig manifest identity");
  }
  if (!isRecord(value.source) || !isSha256(value.source.sha256)) {
    throw new Error("Invalid rig source provenance");
  }
  if (!isFiniteTuple(value.viewBox, 4) || !isRecord(value.parts)) {
    throw new Error("Invalid rig geometry header");
  }
  const limbs = isRecord(value.parts.limbs) ? value.parts.limbs : null;
  if (!limbs) throw new Error("Rig manifest has no limbs");
  for (const id of LIMB_IDS) {
    const limb = limbs[id];
    if (
      !isRecord(limb) ||
      typeof limb.elementId !== "string" ||
      typeof limb.physicsElementId !== "string" ||
      !isFiniteTuple(limb.anchorLocal, 2) ||
      !isFiniteTuple(limb.restTipLocal, 2) ||
      !isFiniteNumber(limb.minLengthRatio)
    ) {
      throw new Error(`Invalid rig limb: ${id}`);
    }
  }
  if (!isRecord(value.physics)) throw new Error("Rig manifest has no physics config");
  assertFiniteTree(value.physics, "physics");
}

export function applyRigCalibration(
  manifest: RigManifest,
  calibration: RigCalibration | null,
): RigManifest {
  const next = structuredClone(manifest);
  if (!calibration || calibration.schemaVersion !== 1 || calibration.rigId !== next.id) {
    return next;
  }
  for (const id of LIMB_IDS) {
    const limb = next.parts.limbs[id];
    const point = calibration.anchors[limb.anchorId];
    if (isFiniteTuple(point, 2)) limb.anchorLocal = [...point];
  }
  return next;
}

export function createRigCalibration(manifest: RigManifest): RigCalibration {
  return {
    schemaVersion: 1,
    rigId: manifest.id,
    anchors: Object.fromEntries(
      LIMB_IDS.map((id) => {
        const limb = manifest.parts.limbs[id];
        return [limb.anchorId, [...limb.anchorLocal]];
      }),
    ) as Record<AnchorId, Pair>,
  };
}

export function toLimbRig(manifest: RigManifest): LimbRig {
  return Object.fromEntries(
    LIMB_IDS.map((id) => {
      const limb = manifest.parts.limbs[id];
      return [
        id,
        {
          id,
          elementId: limb.elementId,
          physicsElementId: limb.physicsElementId,
          anchorId: limb.anchorId,
          anchor: pairToVec(limb.anchorLocal),
          restTip: pairToVec(limb.restTipLocal),
          minLengthRatio: limb.minLengthRatio,
        },
      ];
    }),
  ) as LimbRig;
}

const pairToVec = ([x, y]: Pair): Vec2 => ({ x, y });

function assertFiniteTree(value: unknown, path: string): void {
  if (typeof value === "number") {
    if (!Number.isFinite(value)) throw new Error(`Non-finite manifest value: ${path}`);
    return;
  }
  if (typeof value === "string" || typeof value === "boolean") return;
  if (Array.isArray(value)) {
    value.forEach((entry, index) => assertFiniteTree(entry, `${path}[${index}]`));
    return;
  }
  if (!isRecord(value)) throw new Error(`Invalid manifest value: ${path}`);
  for (const [key, entry] of Object.entries(value)) {
    assertFiniteTree(entry, `${path}.${key}`);
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isFiniteNumber(value: unknown): value is number {
  return typeof value === "number" && Number.isFinite(value);
}

function isFiniteTuple(value: unknown, length: number): value is number[] {
  return Array.isArray(value) && value.length === length && value.every(isFiniteNumber);
}

function isSha256(value: unknown): value is string {
  return typeof value === "string" && /^[A-F0-9]{64}$/.test(value);
}
