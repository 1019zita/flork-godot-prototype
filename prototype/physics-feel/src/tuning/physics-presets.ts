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
  },
  Medium: {
    springHz: 3.6,
    dampingRatio: 0.72,
    gravity: 900,
    maxStretch: 1.3,
    maxSpeed: 280,
    timeScale: 1,
  },
  Wild: {
    springHz: 4.8,
    dampingRatio: 0.36,
    gravity: 760,
    maxStretch: 1.42,
    maxSpeed: 420,
    timeScale: 1.05,
  },
};

export const DEFAULT_PARAMETERS: PhysicsParameters = { ...PHYSICS_PRESETS.Medium };
