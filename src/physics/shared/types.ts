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

export interface LimbSleepConfig {
  speed: number;
  positionError: number;
  delaySeconds: number;
}

export interface FixedStepConfig {
  seconds: number;
  maxStepsPerFrame: number;
  maxFrameDeltaSeconds: number;
}

export interface TorsoLimits {
  pivot: Vec2;
  maxBendDegrees: number;
  maxStretch: number;
  maxCompression: number;
  maxStateSpeed: number;
  sleep: LimbSleepConfig;
}

export interface PointerSamplingConfig {
  windowMs: number;
  maxSamples: number;
  maxReleaseSpeed: number;
}

export interface PhysicsRuntimeConfig {
  confirmedPreset: "soft";
  parameters: PhysicsParameters;
  fixedStep: FixedStepConfig;
  limbSleep: LimbSleepConfig;
  torso: TorsoLimits;
  pointerSampling: PointerSamplingConfig;
}

export interface BodyDeformationPose {
  bendDegrees: number;
  scaleX: number;
  scaleY: number;
}

export interface LimbConfig {
  id: LimbId;
  elementId: string;
  physicsElementId: string;
  anchorId: AnchorId;
  anchor: Vec2;
  restTip: Vec2;
  minLengthRatio: number;
}

export type LimbRig = Record<LimbId, LimbConfig>;

export interface LimbSnapshot {
  id: LimbId;
  anchor: Vec2;
  tip: Vec2;
  velocity: Vec2;
  restVector: Vec2;
  restLength: number;
  currentLength: number;
}

export type LimbSnapshots = Record<LimbId, LimbSnapshot>;
