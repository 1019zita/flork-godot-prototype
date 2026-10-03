import type { PhysicsParameters } from "../../physics/shared/types";

export const PARAMETER_RANGES: Record<
  keyof PhysicsParameters,
  { min: number; max: number; step: number }
> = {
  springHz: { min: 0.8, max: 8, step: 0.1 },
  dampingRatio: { min: 0.15, max: 1.5, step: 0.01 },
  gravity: { min: 0, max: 1800, step: 10 },
  maxStretch: { min: 1, max: 1.65, step: 0.01 },
  maxSpeed: { min: 80, max: 650, step: 10 },
  timeScale: { min: 0.4, max: 1.6, step: 0.01 },
  torsoSpringHz: { min: 1.5, max: 10, step: 0.1 },
  torsoDampingRatio: { min: 0.25, max: 1.3, step: 0.01 },
  torsoFlex: { min: 0, max: 1.2, step: 0.01 },
  torsoStretch: { min: 0, max: 1.2, step: 0.01 },
};
