import { describe, expect, it } from "vitest";
import {
  BodyDeformationSystem,
  deformBodyPoint,
  TORSO_PIVOT,
} from "../physics/body-deformation";
import { PHYSICS_PRESETS } from "../tuning/physics-presets";

describe("BodyDeformationSystem", () => {
  it("keeps torso deformation subtle and leaves its head-side pivot fixed", () => {
    const system = new BodyDeformationSystem({ ...PHYSICS_PRESETS.Soft });
    system.setBodyVelocity({ x: 100_000, y: -100_000 });

    for (let index = 0; index < 180; index += 1) system.step(1 / 120);
    const pose = system.pose();
    const transformedPivot = deformBodyPoint(TORSO_PIVOT, pose);

    expect(Math.abs(pose.bendDegrees)).toBeLessThanOrEqual(3.5);
    expect(pose.scaleX).toBeGreaterThanOrEqual(0.98);
    expect(pose.scaleX).toBeLessThanOrEqual(1.02);
    expect(pose.scaleY).toBeGreaterThanOrEqual(0.972);
    expect(pose.scaleY).toBeLessThanOrEqual(1.028);
    expect(transformedPivot.x).toBeCloseTo(TORSO_PIVOT.x);
    expect(transformedPivot.y).toBeCloseTo(TORSO_PIVOT.y);
  });

  it("returns to neutral and sleeps after release", () => {
    const system = new BodyDeformationSystem({ ...PHYSICS_PRESETS.Soft });
    system.setBodyVelocity({ x: 600, y: 250 });
    for (let index = 0; index < 24; index += 1) system.step(1 / 120);
    system.release();
    for (let index = 0; index < 2400 && !system.isSleeping(); index += 1) {
      system.step(1 / 120);
    }

    expect(system.isSleeping()).toBe(true);
    expect(system.pose()).toEqual({ bendDegrees: 0, scaleX: 1, scaleY: 1 });
  });
});
