import type { PhysicsParameters } from "../physics/types";

export type PresetName = "Soft" | "Medium" | "Wild";

export const PHYSICS_PRESETS: Record<PresetName, PhysicsParameters> = {
  Soft: {
    springHz: 2.2,
    dampingRatio: 0.92,
    gravity: 1050,
    maxStretch: 1.32,
    maxSpeed: 210,
    timeScale: 0.95,
    torsoSpringHz: 3.2,
    torsoDampingRatio: 0.68,
    torsoFlex: 0.55,
    torsoStretch: 0.65,
  },
  Medium: {
    springHz: 3.6,
    dampingRatio: 0.72,
    gravity: 900,
    maxStretch: 1.3,
    maxSpeed: 280,
    timeScale: 1,
    torsoSpringHz: 4.5,
    torsoDampingRatio: 0.78,
    torsoFlex: 0.38,
    torsoStretch: 0.45,
  },
  Wild: {
    springHz: 4.8,
    dampingRatio: 0.36,
    gravity: 760,
    maxStretch: 1.42,
    maxSpeed: 420,
    timeScale: 1.05,
    torsoSpringHz: 2.6,
    torsoDampingRatio: 0.42,
    torsoFlex: 0.9,
    torsoStretch: 1,
  },
};

export const DEFAULT_PARAMETERS: PhysicsParameters = { ...PHYSICS_PRESETS.Soft };
