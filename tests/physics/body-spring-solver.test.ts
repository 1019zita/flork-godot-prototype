import { describe, expect, it, vi } from "vitest";
import { BodySpringSolver, deformBodyPoint } from "../../src/physics/body/body-spring-solver";
import { loadTestManifest } from "./fixture";

describe("BodySpringSolver", () => {
  it("bounds torso deformation while leaving its head-side pivot fixed", () => {
    const manifest = loadTestManifest();
    const solver = new BodySpringSolver(manifest.physics.parameters, manifest.physics.torso);
    solver.setBodyVelocity({ x: 100_000, y: 0 });
    for (let index = 0; index < 180; index += 1) solver.step(1 / 120);
    const pose = solver.pose();
    const pivot = manifest.physics.torso.pivot;
    const transformedPivot = deformBodyPoint(pivot, pose, pivot);
    expect(Math.abs(pose.bendDegrees)).toBeLessThanOrEqual(manifest.physics.torso.maxBendDegrees);
    expect(pose.scaleY).toBeLessThanOrEqual(1 + manifest.physics.torso.maxStretch);
    expect(transformedPivot.x).toBeCloseTo(pivot.x);
    expect(transformedPivot.y).toBeCloseTo(pivot.y);
  });

  it("guards non-finite input and converges to sleep after release", () => {
    const manifest = loadTestManifest();
    const warning = vi.spyOn(console, "warn").mockImplementation(() => undefined);
    const solver = new BodySpringSolver(manifest.physics.parameters, manifest.physics.torso);
    solver.setBodyVelocity({ x: Number.NaN, y: Infinity });
    expect(solver.pose()).toEqual({ bendDegrees: 0, scaleX: 1, scaleY: 1 });
    expect(warning).toHaveBeenCalledOnce();
    solver.setBodyVelocity({ x: 600, y: 250 });
    for (let index = 0; index < 24; index += 1) solver.step(1 / 120);
    solver.release();
    for (let index = 0; index < 2400 && !solver.isSleeping(); index += 1) solver.step(1 / 120);
    expect(solver.isSleeping()).toBe(true);
    expect(solver.pose()).toEqual({ bendDegrees: 0, scaleX: 1, scaleY: 1 });
    warning.mockRestore();
  });
});
