export interface Vec2 {
  x: number;
  y: number;
}

export type LimbId = "arm_left" | "arm_right" | "leg_left" | "leg_right";
export type AnchorId =
  | "shoulder_left"
  | "shoulder_right"
  | "hip_left"
  | "hip_right";

export interface PhysicsParameters {
  springHz: number;
  dampingRatio: number;
  gravity: number;
  maxStretch: number;
  maxSpeed: number;
  timeScale: number;
  torsoSpringHz: number;
  torsoDampingRatio: number;
  torsoFlex: number;
  torsoStretch: number;
}

export interface BodyDeformationPose {
  bendDegrees: number;
  scaleX: number;
  scaleY: number;
}

export interface LimbConfig {
  id: LimbId;
  elementId: string;
  anchorId: AnchorId;
  anchor: Vec2;
  restTip: Vec2;
  minLengthRatio: number;
}

export interface LimbSnapshot {
  id: LimbId;
  anchor: Vec2;
  tip: Vec2;
  velocity: Vec2;
  restVector: Vec2;
  restLength: number;
  currentLength: number;
}

export interface RigManifest {
  schemaVersion: 1;
  sourceSha256: string;
  parts: {
    body: string;
    face: string;
    limbs: Record<LimbId, string>;
  };
  bodyBounds: { x: number; y: number; width: number; height: number };
  limbs: Record<LimbId, LimbConfig>;
}

export interface RigOverrides {
  schemaVersion: 1;
  anchors: Record<AnchorId, Vec2>;
}
