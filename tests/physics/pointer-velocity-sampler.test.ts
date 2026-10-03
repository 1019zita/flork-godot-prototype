import { describe, expect, it } from "vitest";
import { PointerVelocitySampler } from "../../src/input/gesture/pointer-velocity-sampler";
import { loadTestManifest } from "./fixture";

function estimateAtFps(fps: number) {
  const sampler = new PointerVelocitySampler(loadTestManifest().physics.pointerSampling);
  const durationMs = 100;
  const stepMs = 1000 / fps;
  for (let time = 0; time < durationMs; time += stepMs) {
    sampler.add({ x: time * 0.32, y: time * -0.14 }, time);
  }
  sampler.add({ x: durationMs * 0.32, y: durationMs * -0.14 }, durationMs);
  return sampler.estimate();
}

describe("PointerVelocitySampler", () => {
  it("estimates the same trajectory across 30, 60, and 120 FPS input", () => {
    for (const velocity of [30, 60, 120].map(estimateAtFps)) {
      expect(velocity.x).toBeCloseTo(320, 6);
      expect(velocity.y).toBeCloseTo(-140, 6);
    }
  });
});
