import { describe, expect, it, vi } from "vitest";
import { toLimbRig } from "../../src/assets/rig-manifest";
import { DampedSpringLimbSolver } from "../../src/physics/limbs/damped-spring-limb-solver";
import { length, subtract } from "../../src/physics/shared/vector";
import { loadTestManifest } from "./fixture";

function createSolver() {
  const manifest = loadTestManifest();
  return {
    manifest,
    solver: new DampedSpringLimbSolver(
      toLimbRig(manifest),
      manifest.physics.parameters,
      manifest.physics.limbSleep,
      manifest.physics.torso.pivot,
    ),
  };
}

describe("DampedSpringLimbSolver", () => {
  it("keeps limbs finite, speed-limited, and length-limited under extreme motion", () => {
    const { manifest, solver } = createSolver();
    for (let frame = 0; frame < 240; frame += 1) {
      const direction = frame % 2 === 0 ? 1 : -1;
      solver.setBodyMotion(
        { x: direction * 400, y: direction * 300 },
        { x: direction * 100_000, y: direction * 100_000 },
        true,
      );
      solver.step(1 / 120);
    }
    for (const snapshot of Object.values(solver.snapshots())) {
      expect(Number.isFinite(snapshot.tip.x)).toBe(true);
      expect(Number.isFinite(snapshot.tip.y)).toBe(true);
      expect(length(snapshot.velocity)).toBeLessThanOrEqual(manifest.physics.parameters.maxSpeed + 1e-6);
      expect(snapshot.currentLength).toBeLessThanOrEqual(
        snapshot.restLength * manifest.physics.parameters.maxStretch + 1e-6,
      );
    }
  });

  it("rejects non-finite body motion without corrupting limb state", () => {
    const warning = vi.spyOn(console, "warn").mockImplementation(() => undefined);
    const { solver } = createSolver();
    const before = solver.snapshots();
    solver.setBodyMotion({ x: Number.NaN, y: 0 }, { x: Infinity, y: 0 }, true);
    solver.step(1 / 120);
    const after = solver.snapshots();
    expect(warning).toHaveBeenCalledOnce();
    for (const id of Object.keys(after) as Array<keyof typeof after>) {
      expect(Number.isFinite(after[id].tip.x)).toBe(true);
      expect(Number.isFinite(after[id].tip.y)).toBe(true);
      expect(length(subtract(after[id].tip, before[id].tip))).toBeLessThan(2);
    }
    warning.mockRestore();
  });

  it("preserves residual limb motion immediately after release", () => {
    const { solver } = createSolver();
    for (let index = 0; index < 12; index += 1) {
      solver.setBodyMotion({ x: index * 3, y: 0 }, { x: 360, y: 0 }, true);
      solver.step(1 / 120);
    }
    const before = solver.snapshots().arm_left;
    solver.releaseBody({ x: 33, y: 0 });
    solver.step(1 / 120);
    const after = solver.snapshots().arm_left;
    expect(length(after.velocity)).toBeGreaterThan(0.1);
    expect(length(subtract(after.tip, before.tip))).toBeGreaterThan(0.001);
  });

  it("sleeps after settling and wakes on a new drag", () => {
    const { solver } = createSolver();
    solver.setBodyMotion({ x: 25, y: 0 }, { x: 260, y: 0 }, true);
    for (let index = 0; index < 12; index += 1) solver.step(1 / 120);
    solver.releaseBody({ x: 25, y: 0 });
    for (let index = 0; index < 2400 && !solver.isSleeping(); index += 1) solver.step(1 / 120);
    expect(solver.isSleeping()).toBe(true);
    solver.setBodyMotion({ x: 26, y: 0 }, { x: 120, y: 0 }, true);
    expect(solver.isSleeping()).toBe(false);
  });
});
