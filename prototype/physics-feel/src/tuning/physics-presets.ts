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
    torsoSpringHz: 5.4,
    torsoDampingRatio: 0.84,
    torsoFlex: 0.22,
  },
  Medium: {
    springHz: 3.6,
    dampingRatio: 0.72,
    gravity: 900,
    maxStretch: 1.3,
    maxSpeed: 280,
    timeScale: 1,
    torsoSpringHz: 6.2,
    torsoDampingRatio: 0.88,
    torsoFlex: 0.18,
  },
  Wild: {
    springHz: 4.8,
    dampingRatio: 0.36,
    gravity: 760,
    maxStretch: 1.42,
    maxSpeed: 420,
    timeScale: 1.05,
    torsoSpringHz: 5.2,
    torsoDampingRatio: 0.72,
    torsoFlex: 0.28,
  },
};

export const DEFAULT_PARAMETERS: PhysicsParameters = { ...PHYSICS_PRESETS.Soft };
