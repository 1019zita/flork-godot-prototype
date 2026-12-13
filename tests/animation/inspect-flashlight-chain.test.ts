import { describe, expect, it } from "vitest";
import {
  CHAIN_TIMING,
  FLASHLIGHT_EMERGENCE,
  FLASHLIGHT_STOW,
  computeChainPlan,
  resolveChainPhase,
  resolveChainPropState,
} from "../../src/animation/chains/inspect-flashlight-chain";
import { WAIT_POSE as WAIT_POSE_LOCAL } from "../../src/animation/chains/chain-kit";
import { AnimationDirector } from "../../src/animation/animation-director";
import { AttachmentPoints } from "../../src/animation/attachment-points";
import type { CharacterRig, HandAttachmentId } from "../../src/animation/character-rig";
import { WorkshopScene, type WorkshopObjectTransform } from "../../src/render/workshop/workshop-scene";

const STONE_REST = { x: 71.78, y: 64.35, scale: 1, rotation: 0 };
const FLASHLIGHT_HOME = { ...FLASHLIGHT_STOW, scale: 1 };

class MockScene {
  private transforms: Record<string, WorkshopObjectTransform> = {
    raw_stone: { ...STONE_REST },
    flashlight: { ...FLASHLIGHT_HOME },
  };
  public layers: Record<string, "props" | "held" | "rear" | "stash"> = {
    raw_stone: "props", flashlight: "stash",
  };
  public visibility: Record<string, boolean> = { raw_stone: true, flashlight: true };

  getSvgElement(): { getScreenCTM(): { a: number; b: number; c: number; d: number; e: number; f: number } } {
    return { getScreenCTM: () => ({ a: 2, b: 0, c: 0, d: 2, e: 100, f: 50 }) };
  }
  getObjectTransform(id: string): WorkshopObjectTransform {
    return { ...(this.transforms[id] ?? { x: 0, y: 0, scale: 1, rotation: 0 }) };
  }
  getRestTransform(id: string): WorkshopObjectTransform {
    return this.getObjectTransform(id);
  }
  getMutableObjectTransform(id: string): WorkshopObjectTransform {
    if (!this.transforms[id]) this.transforms[id] = { x: 0, y: 0, scale: 1, rotation: 0 };
    return this.transforms[id];
  }
  refreshObject(_id: string): void {}
  setObjectVisible(id: string, visible: boolean): void {
    this.visibility[id] = visible;
  }
  resetObject(id: string): void {
    if (id === "flashlight") this.transforms[id] = { ...FLASHLIGHT_HOME };
    else this.transforms[id] = { ...STONE_REST };
    this.layers[id] = id === "flashlight" ? "stash" : "props";
  }
  resetObjects(): void {
    this.resetObject("raw_stone");
    this.resetObject("flashlight");
  }
  setObjectPosition(id: string, pos: { x: number; y: number }): void {
    this.transforms[id] = { ...this.getObjectTransform(id), ...pos };
  }
  setObjectTransform(id: string, t: Partial<WorkshopObjectTransform>): void {
    this.transforms[id] = { ...this.getObjectTransform(id), ...t };
  }
  setObjectLayer(id: string, layer: "props" | "held" | "rear" | "stash"): void {
    this.layers[id] = layer;
  }
}

class MockCharacter {
  private pose = { ...WAIT_POSE_LOCAL };
  getJointElement(_id: string): { style: Record<string, string> } {
    return { style: {} };
  }
  getAttachmentElement(_id: HandAttachmentId): {
    getScreenCTM(): { a: number; b: number; c: number; d: number; e: number; f: number };
  } {
    return { getScreenCTM: () => ({ a: 2, b: 0, c: 0, d: 2, e: 276, f: 180 }) };
  }
  getCurvePose(): typeof this.pose {
    return { ...this.pose };
  }
  applyCurvePose(pose: Partial<typeof this.pose>): void {
    Object.assign(this.pose, pose);
  }
  resetCurvePose(): void {
    this.pose = { ...WAIT_POSE_LOCAL };
  }
}

describe("Inspect Flashlight Chain v3 — storage flow plan", () => {
  const plan = computeChainPlan(STONE_REST);

  it("emergence point clears the table's back edge beside the stow spot", () => {
    expect(FLASHLIGHT_EMERGENCE.x).toBeCloseTo(FLASHLIGHT_STOW.x, 6);
    expect(FLASHLIGHT_EMERGENCE.y).toBeLessThan(FLASHLIGHT_STOW.y);
    expect(FLASHLIGHT_EMERGENCE.y).toBeLessThan(58);
    expect(FLASHLIGHT_STOW.y).toBeGreaterThan(64);
  });

  it("reach lands the hand at the emergence point", () => {
    const d = Math.hypot(plan.reach.handTip.x - FLASHLIGHT_EMERGENCE.x,
      plan.reach.handTip.y - FLASHLIGHT_EMERGENCE.y);
    expect(d).toBeLessThan(0.5);
  });

  it("aim still points the head at the stone after the flip", () => {
    expect(plan.flipRot).toBe(-180);
    expect(plan.headToStoneErrorDeg).toBeLessThan(5);
    expect(Math.abs(plan.aimRot - 360 - plan.flipRot)).toBeLessThan(60);
  });

  it("arm solutions fold on the natural side", () => {
    for (const arm of [plan.reach, plan.lift, plan.aim]) {
      expect(arm.elbowRot).toBeGreaterThanOrEqual(0);
      expect(arm.elbowRot).toBeLessThanOrEqual(150);
    }
  });
});

describe("Inspect Flashlight Chain v3 — timing & phases", () => {
  it("phase boundaries are strictly ordered", () => {
    const T = CHAIN_TIMING;
    expect(T.waitStart).toBeLessThan(T.reachStart);
    expect(T.reachStart).toBeLessThan(T.emergeStart);
    expect(T.emergeStart).toBeLessThan(T.grasp);
    expect(T.grasp).toBeLessThan(T.lift);
    expect(T.lift).toBeLessThan(T.flip);
    expect(T.flip).toBeLessThan(T.aim);
    expect(T.aim).toBeLessThan(T.putdownStart);
    expect(T.putdownStart).toBeLessThan(T.stowSwitch);
    expect(T.stowSwitch).toBeLessThan(T.sinkEnd);
    expect(T.sinkEnd).toBeLessThan(T.settleEnd);
  });

  it("prop state: stowed → contacting → held → stowed", () => {
    const seq: string[] = [];
    for (let t = 0; t <= CHAIN_TIMING.settleEnd; t += 0.05) {
      const s = resolveChainPropState(t);
      if (seq[seq.length - 1] !== s) seq.push(s);
    }
    expect(seq).toEqual(["RESTING_ON_SURFACE", "CONTACTING", "HELD", "RESTING_ON_SURFACE"]);
    expect(resolveChainPhase(CHAIN_TIMING.emergeStart + 0.2)).toBe("emerging");
    expect(resolveChainPhase(CHAIN_TIMING.stowSwitch + 0.2)).toBe("stowing");
  });
});

describe("Inspect Flashlight Chain v3 — director integration", () => {
  function makeDirector() {
    const scene = new MockScene() as unknown as WorkshopScene;
    const character = new MockCharacter() as unknown as CharacterRig;
    const attachments = new AttachmentPoints(character, scene);
    const director = new AnimationDirector({ character, attachments, scene });
    return { director, scene, attachments };
  }

  it("plays as a looping timeline with the v3 duration", () => {
    const { director } = makeDirector();
    director.play("chain_inspect_flashlight");
    const snap = director.snapshot();
    expect(snap.action).toBe("chain_inspect_flashlight");
    expect(snap.looping).toBe(true);
    expect(snap.duration).toBeCloseTo(CHAIN_TIMING.settleEnd, 2);
  });

  it("binds during the held window and switches layers around it", () => {
    const { director, scene, attachments } = makeDirector();
    director.play("chain_inspect_flashlight");
    const layers = (scene as unknown as { layers: Record<string, string> }).layers;

    // Before the draw: stashed at the stow spot.
    director.seekTime(0.5);
    expect(layers["flashlight"]).toBe("stash");
    const stowed = scene.getObjectTransform("flashlight");
    expect(stowed.x).toBeCloseTo(FLASHLIGHT_STOW.x, 6);
    expect(stowed.y).toBeCloseTo(FLASHLIGHT_STOW.y, 6);

    // Held phase: bound, in the held layer.
    director.seekTime(CHAIN_TIMING.grasp + 0.3);
    expect(attachments.isBound("flashlight")).toBe(true);
    expect(layers["flashlight"]).toBe("held");
    expect(director.snapshot().propState).toBe("HELD");

    // Stow: released at the emergence, back into the stash, sunk to the spot.
    director.seekTime(CHAIN_TIMING.stowSwitch + 0.3);
    expect(attachments.isBound("flashlight")).toBe(false);
    expect(layers["flashlight"]).toBe("stash");
    director.seekTime(CHAIN_TIMING.sinkEnd + 0.3);
    const sunk = scene.getObjectTransform("flashlight");
    expect(sunk.x).toBeCloseTo(FLASHLIGHT_STOW.x, 5);
    expect(sunk.y).toBeCloseTo(FLASHLIGHT_STOW.y, 5);
    expect(sunk.rotation).toBeCloseTo(FLASHLIGHT_STOW.rotation, 5);
  });

  it("reset leaves the flashlight stowed", () => {
    const { director, scene, attachments } = makeDirector();
    director.play("chain_inspect_flashlight");
    director.seekTime(CHAIN_TIMING.grasp + 0.2);
    director.reset();
    expect(attachments.isBound("flashlight")).toBe(false);
    const layers = (scene as unknown as { layers: Record<string, string> }).layers;
    expect(layers["flashlight"]).toBe("stash");
    const t = scene.getObjectTransform("flashlight");
    expect(t.x).toBeCloseTo(FLASHLIGHT_STOW.x, 5);
  });
});
