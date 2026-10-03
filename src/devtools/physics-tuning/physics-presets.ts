import type { PhysicsParameters } from "../../physics/shared/types";

export type PresetName = "Soft" | "Medium" | "Wild";

export function createPhysicsPresets(
  confirmedSoft: PhysicsParameters,
): Record<PresetName, PhysicsParameters> {
  return {
  Soft: { ...confirmedSoft },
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
}
