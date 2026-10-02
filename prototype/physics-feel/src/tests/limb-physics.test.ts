import { describe, expect, it, vi } from "vitest";
import { LimbPhysicsSystem } from "../physics/limb-physics";
import { length, subtract } from "../physics/physics-guards";
import { DEFAULT_RIG_MANIFEST } from "../rig/prototype-rig-manifest";
import { PHYSICS_PRESETS } from "../tuning/physics-presets";

describe("LimbPhysicsSystem prototype guards", () => {
  it("keeps every limb finite and within max stretch during extreme motion", () => {
    const system = new LimbPhysicsSystem(
      structuredClone(DEFAULT_RIG_MANIFEST),
      { ...PHYSICS_PRESETS.Wild },
    );

    for (let frame = 0; frame < 240; frame += 1) {
      const direction = frame % 2 === 0 ? 1 : -1;
      system.setBodyMotion(
        { x: direction * 400, y: direction * 300 },
        { x: direction * 100_000, y: direction * 100_000 },
        true,
      );
      system.step(1 / 120);
    }

    for (const snapshot of Object.values(system.snapshots())) {
      expect(Number.isFinite(snapshot.tip.x)).toBe(true);
      expect(Number.isFinite(snapshot.tip.y)).toBe(true);
      expect(length(snapshot.velocity)).toBeLessThanOrEqual(
        PHYSICS_PRESETS.Wild.maxSpeed + 1e-6,
      );
      expect(snapshot.currentLength).toBeLessThanOrEqual(
        snapshot.restLength * PHYSICS_PRESETS.Wild.maxStretch + 1e-6,
      );
    }
  });

  it("ignores a non-finite body update without corrupting limb state", () => {
    const warning = vi.spyOn(console, "warn").mockImplementation(() => undefined);
    const system = new LimbPhysicsSystem(
      structuredClone(DEFAULT_RIG_MANIFEST),
      { ...PHYSICS_PRESETS.Medium },
    );

    const before = system.snapshots();
    system.setBodyMotion({ x: Number.NaN, y: 0 }, { x: Infinity, y: 0 }, true);
    system.step(1 / 120);
    const after = system.snapshots();

    expect(warning).toHaveBeenCalledOnce();
    for (const id of Object.keys(after) as Array<keyof typeof after>) {
      expect(Number.isFinite(after[id].tip.x)).toBe(true);
      expect(Number.isFinite(after[id].tip.y)).toBe(true);
      expect(length(subtract(after[id].tip, before[id].tip))).toBeLessThan(2);
    }
    warning.mockRestore();
  });

  it("converges to sleep after release", () => {
    const system = new LimbPhysicsSystem(
      structuredClone(DEFAULT_RIG_MANIFEST),
      { ...PHYSICS_PRESETS.Medium },
    );
    system.setBodyMotion({ x: 25, y: 0 }, { x: 260, y: 0 }, true);
    for (let index = 0; index < 12; index += 1) system.step(1 / 120);
    system.releaseBody({ x: 25, y: 0 });
    for (let index = 0; index < 2400 && !system.isSleeping(); index += 1) {
      system.step(1 / 120);
    }
    expect(system.isSleeping()).toBe(true);
  });
});
