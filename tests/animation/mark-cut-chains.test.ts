import { describe, expect, it } from "vitest";
import {
  MARKER_GRIP_ANCHOR,
  MARKER_NIB_FROM_ANCHOR,
  MARKING_TIMING,
  computeMarkingPlan,
  markPathPoint,
  markPathD,
  resolveMarkingPhase,
  resolveMarkingPropState,
} from "../../src/animation/chains/marking-stone-chain";
import {
  CUTTING_TIMING,
  CUTTER_BLADE_HUB,
  CUTTER_STONE_SEAT,
  OPEN_STONE_DELTA,
  STONE_PUSHED,
  CUTTER_SEAT_ON_TABLE,
  computeCuttingPlan,
  resolveCuttingPhase,
  resolveCuttingRawState,
  pushedStonePositionAt,
} from "../../src/animation/chains/cutting-stone-chain";
import { MARK_CUT_TIMING } from "../../src/animation/chains/chain-mark-cut";
import { rotateOffset, WAIT_POSE as WAIT_POSE_LOCAL, type ArmSolution } from "../../src/animation/chains/chain-kit";
import { AnimationDirector } from "../../src/animation/animation-director";
import { AttachmentPoints } from "../../src/animation/attachment-points";
import type { CharacterRig, HandAttachmentId } from "../../src/animation/character-rig";
import { WorkshopScene, type WorkshopObjectTransform } from "../../src/render/workshop/workshop-scene";

const MARKER_REST = { x: 95.57, y: 63.93, scale: 1, rotation: 12 };
const CUTTER_REST = { x: 118.0, y: 69.0, scale: 2, rotation: 0 };
const STONE_REST = { x: 71.78, y: 64.35, scale: 1, rotation: 0 };

class MarkCutMockScene {
  private transforms: Record<string, WorkshopObjectTransform> = {
    marker: { ...MARKER_REST },
    stone_cutter: { ...CUTTER_REST },
    raw_stone: { ...STONE_REST },
    raw_stone_open_green: { x: 88, y: 64, scale: 1, rotation: 0 },
    fx_stone_dust: { x: 122, y: 56, scale: 1, rotation: 0 },
  };
  public layers: Record<string, "props" | "held"> = {
    marker: "props", stone_cutter: "props", raw_stone: "props",
    raw_stone_open_green: "props", fx_stone_dust: "props",
  };
  public visibility: Record<string, boolean> = {
    marker: true, stone_cutter: true, raw_stone: true,
    raw_stone_open_green: false, fx_stone_dust: false,
  };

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
    this.transforms[id] = { ...this.transforms[id] };
    this.layers[id] = "props";
    if (id === "raw_stone") this.transforms[id] = { ...STONE_REST };
    if (id === "marker") this.transforms[id] = { ...MARKER_REST };
    if (id === "stone_cutter") this.transforms[id] = { ...CUTTER_REST };
    if (id === "raw_stone_open_green" || id === "fx_stone_dust") this.visibility[id] = false;
  }
  resetObjects(): void {
    for (const id of Object.keys(this.transforms)) this.resetObject(id);
  }
  setObjectPosition(id: string, pos: { x: number; y: number }): void {
    this.transforms[id] = { ...this.getObjectTransform(id), ...pos };
  }
  setObjectTransform(id: string, t: Partial<WorkshopObjectTransform>): void {
    this.transforms[id] = { ...this.getObjectTransform(id), ...t };
  }
  setObjectLayer(id: string, layer: "props" | "held"): void {
    this.layers[id] = layer;
  }
}

class MarkCutMockCharacter {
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


describe("Marking chain — plan", () => {
  const plan = computeMarkingPlan(MARKER_REST, STONE_REST);

  it("grasp target sits on the rotated grip anchor of the resting pen", () => {
    const anchorWorld = rotateOffset(MARKER_GRIP_ANCHOR, MARKER_REST.rotation);
    expect(plan.gripTarget.x).toBeCloseTo(MARKER_REST.x + anchorWorld.x, 6);
    expect(plan.gripTarget.y).toBeCloseTo(MARKER_REST.y + anchorWorld.y, 6);
  });

  it("reach lands the hand on the grasp target and draw hands trace the nib path", () => {
    const d = Math.hypot(plan.carry.handTip.x - plan.gripTarget.x, plan.carry.handTip.y - plan.gripTarget.y);
    expect(d).toBeLessThan(0.5);
    for (let i = 0; i < plan.drawHands.length; i++) {
      const u = i / (plan.drawHands.length - 1);
      const nibLocal = markPathPoint(u);
      const nib = { x: STONE_REST.x + nibLocal.x, y: STONE_REST.y + nibLocal.y };
      const nibWorld = rotateOffset(MARKER_NIB_FROM_ANCHOR, plan.drawRot);
      const expectedHand = { x: nib.x - nibWorld.x, y: nib.y - nibWorld.y };
      const dd = Math.hypot(
        plan.drawHands[i].handTip.x - expectedHand.x,
        plan.drawHands[i].handTip.y - expectedHand.y,
      );
      expect(dd).toBeLessThan(0.5);
    }
  });

  it("draw poses fold on the natural side", () => {
    for (const arm of [plan.carry, ...plan.drawHands]) {
      expect(arm.elbowRot).toBeGreaterThanOrEqual(0);
      expect(arm.elbowRot).toBeLessThanOrEqual(150);
    }
  });

  it("mark path runs down the stone's right side edge", () => {
    for (const u of [0, 0.5, 1]) {
      const p = markPathPoint(u);
      expect(p.x).toBeGreaterThan(3);
      expect(p.y).toBeGreaterThan(-9);
      expect(p.y).toBeLessThan(5);
    }
    expect(markPathD()).toContain("Q");
  });

  it("phases are ordered and the prop state sequence is monotonic", () => {
    const T = MARKING_TIMING;
    expect(T.waitStart).toBeLessThan(T.reachStart);
    expect(T.contact).toBeLessThan(T.grasp);
    expect(T.grasp).toBeLessThan(T.drawStart);
    expect(T.drawStart).toBeLessThan(T.drawEnd);
    expect(T.drawEnd).toBeLessThan(T.release);
    expect(T.release).toBeLessThan(T.settleEnd);

    const seq: string[] = [];
    for (let t = 0; t <= T.settleEnd; t += 0.05) {
      const s = resolveMarkingPropState(t);
      if (seq[seq.length - 1] !== s) seq.push(s);
    }
    expect(seq).toEqual(["RESTING_ON_SURFACE", "CONTACTING", "HELD", "CONTACTING", "RESTING_ON_SURFACE"]);
    expect(resolveMarkingPhase(T.drawStart + 0.1)).toBe("drawing");
  });
});

describe("Cutting chain — plan", () => {
  const plan = computeCuttingPlan(CUTTER_REST, STONE_REST, { x: 70, y: 98.52, scale: 1.42 });

  it("blade hub and stone seat derive from the live cutter transform", () => {
    // The placed center comes from the user's table position; hub/seat follow.
    const seatOnTable = {
      x: 70 + CUTTER_SEAT_ON_TABLE.x * 1.42,
      y: 98.52 + CUTTER_SEAT_ON_TABLE.y * 1.42,
    };
    expect(plan.feedStartStone.x).toBeCloseTo(seatOnTable.x + 2.2 * 2, 6);
    expect(plan.bladeHub.x).toBeCloseTo(seatOnTable.x, 6);
    expect(plan.bladeHub.y).toBeCloseTo(seatOnTable.y - CUTTER_STONE_SEAT.y * 2 + CUTTER_BLADE_HUB.y * 2, 6);
  });

  it("feed travels left through the blade plane", () => {
    expect(plan.feedStartStone.x).toBeGreaterThan(plan.cutterPlaced.x);
    expect(plan.feedEndStone.x).toBeLessThan(plan.feedStartStone.x);
    expect(plan.feedEndStone.y).toBeCloseTo(plan.feedStartStone.y, 6);
  });

  it("open-stone swap aligns the visible bottom with the raw stone", () => {
    expect(plan.openSwapPos.x).toBeCloseTo(plan.feedEndStone.x + OPEN_STONE_DELTA.x, 6);
    expect(plan.openSwapPos.y).toBeCloseTo(plan.feedEndStone.y + OPEN_STONE_DELTA.y, 6);
    // The opened stone must stay on the tray, not float: bottom at/above tray is fine,
    // but it must not teleport away from the machine.
    expect(Math.abs(plan.openSwapPos.x - plan.feedEndStone.x)).toBeLessThan(6);
  });

  it("push targets hug the stone while it slides left", () => {
    // The right hand starts on the stone's right edge and hands over mid-push.
    const startTarget = { x: STONE_REST.x + 6, y: STONE_REST.y - 1 };
    const d = Math.hypot(plan.rightPushStart.handTip.x - startTarget.x,
      plan.rightPushStart.handTip.y - startTarget.y);
    expect(d).toBeLessThan(0.5);
    // The relay lands the stone at its pushed spot (pure timing function).
    expect(pushedStonePositionAt(CUTTING_TIMING.pushEnd, STONE_REST)?.x)
      .toBeCloseTo(STONE_PUSHED.x, 6);
    expect(pushedStonePositionAt(CUTTING_TIMING.pushEnd, STONE_REST)?.y)
      .toBeCloseTo(STONE_PUSHED.y, 6);
  });

  it("all arm solutions fold on the natural side", () => {
    for (const arm of [plan.rightPushStart, plan.rightPushEnd, plan.leftPushStart, plan.leftPushEnd,
      plan.heaveHands.rise, plan.heaveHands.top, plan.heaveHands.place,
      plan.leftCarryStone, plan.rightMachineRest, plan.leftBrace,
      plan.leftHeave] as ArmSolution[]) {
      const fold = Math.abs(arm.elbowRot);
      expect(fold).toBeLessThanOrEqual(150);
    }
    // right arm folds positive, left arm negative
    expect(plan.rightPushStart.elbowRot).toBeGreaterThanOrEqual(0);
    expect(plan.leftPushEnd.elbowRot).toBeLessThanOrEqual(0);
  });

  it("phases and raw-stone state are ordered", () => {
    const T = CUTTING_TIMING;
    expect(T.pushStart).toBeLessThan(T.pushEnd);
    expect(T.heaveStart).toBeLessThan(T.land);
    expect(T.land).toBeLessThan(T.reachStone);
    expect(T.reachStone).toBeLessThan(T.seatArrive);
    expect(T.seatArrive).toBeLessThan(T.cutStart);
    expect(T.cutStart).toBeLessThan(T.cutEnd);
    expect(T.cutEnd).toBeLessThan(T.reveal);
    expect(T.reveal).toBeLessThan(T.retrieveEnd);
    expect(T.retrieveEnd).toBeLessThan(T.cutterStowStart);
    expect(T.cutterSinkEnd).toBeLessThan(T.settleEnd);

    const seq: string[] = [];
    for (let t = 0; t <= T.settleEnd; t += 0.05) {
      const s = resolveCuttingRawState(t);
      if (seq[seq.length - 1] !== s) seq.push(s);
    }
    expect(seq).toEqual(["RESTING_ON_SURFACE", "HELD", "RESTING_ON_SURFACE"]);
    expect(resolveCuttingPhase(T.cutStart + 0.5)).toBe("cutting");
    expect(resolveCuttingPhase(T.reveal + 0.3)).toBe("revealing");
    expect(resolveCuttingPhase(T.retrieveEnd + 0.3)).toBe("retrieving_open");
  });
});

describe("Mark-then-cut combined timeline", () => {
  it("orders marking, bridge and cutting segments", () => {
    expect(MARK_CUT_TIMING.markEnd).toBeCloseTo(MARKING_TIMING.settleEnd, 6);
    expect(MARK_CUT_TIMING.bridgeEnd).toBeGreaterThan(MARK_CUT_TIMING.markEnd);
    expect(MARK_CUT_TIMING.cutEnd).toBeCloseTo(
      MARK_CUT_TIMING.bridgeEnd + CUTTING_TIMING.settleEnd, 6,
    );
  });
});

describe("New chains — director integration", () => {
  function makeDirector() {
    const scene = new MarkCutMockScene() as unknown as WorkshopScene;
    const character = new MarkCutMockCharacter() as unknown as CharacterRig;
    const attachments = new AttachmentPoints(character, scene);
    const director = new AnimationDirector({ character, attachments, scene });
    return { director, scene, attachments };
  }

  it("cutting chain swaps to the opened stone at the reveal and restores on loop start", () => {
    const { director, scene, attachments } = makeDirector();
    director.play("chain_cutting_stone");
    director.seekTime(CUTTING_TIMING.pushRelay + 0.1);
    expect(attachments.isBound("raw_stone")).toBe(true);
    expect(director.snapshot().propState).toBe("HELD");

    director.seekTime(CUTTING_TIMING.reveal + 0.2);
    const vis = (scene as unknown as { visibility: Record<string, boolean> }).visibility;
    expect(vis["raw_stone"]).toBe(false);
    expect(vis["raw_stone_open_green"]).toBe(true);
    // The opened stone is direct-tweened (the left hand tracks kinematically),
    // so it is not attachment-bound — but it must already be gliding toward
    // its stow spot behind the scale.
    expect(attachments.isBound("raw_stone_open_green")).toBe(false);
    const gliding = scene.getObjectTransform("raw_stone_open_green");
    const swapX = 70 + 35 * 1.42 - 6.3 * 2 + (-1.53);
    expect(gliding.x).toBeLessThan(swapX + 0.1);

    director.seekTime(CUTTING_TIMING.retrieveEnd + 0.3);
    expect(attachments.isBound("raw_stone_open_green")).toBe(false);

    director.seekTime(CUTTING_TIMING.retrieveEnd + 0.6);
    // v4 has no new-stone beat: the raw stone stays consumed until the loop
    // wraps, and the opened stone sits tucked behind the scale.
    expect(vis["raw_stone"]).toBe(false);
    expect(vis["raw_stone_open_green"]).toBe(true);
    const layersAfter = (scene as unknown as { layers: Record<string, string> }).layers;
    expect(layersAfter["raw_stone_open_green"]).toBe("props");

    // Loop wrap: the machine restores the raw stone at its rest position.
    director.seekTime(0.4);
    expect(vis["raw_stone"]).toBe(true);
    const stoneAtWrap = scene.getObjectTransform("raw_stone");
    expect(stoneAtWrap.x).toBeCloseTo(STONE_REST.x, 5);
    expect(stoneAtWrap.y).toBeCloseTo(STONE_REST.y, 5);
  });

  it("combined chain reports marker then raw stone and spans both segments", () => {
    const { director, attachments } = makeDirector();
    director.play("chain_mark_then_cut");
    const snap = director.snapshot();
    expect(snap.duration).toBeCloseTo(MARK_CUT_TIMING.cutEnd, 2);

    director.seekTime(MARKING_TIMING.grasp + 0.2);
    expect(attachments.isBound("marker")).toBe(true);
    expect(director.snapshot().propState).toBe("HELD");

    director.seekTime(MARK_CUT_TIMING.bridgeEnd + CUTTING_TIMING.pushStart + 0.2);
    expect(attachments.isBound("raw_stone")).toBe(true);
  });

  it("reset after the cutting chain hides the opened stone again", () => {
    const { director, scene, attachments } = makeDirector();
    director.play("chain_cutting_stone");
    director.seekTime(CUTTING_TIMING.reveal + 0.3);
    director.reset();
    const vis = (scene as unknown as { visibility: Record<string, boolean> }).visibility;
    expect(vis["raw_stone_open_green"]).toBe(false);
    expect(attachments.isBound("raw_stone_open_green")).toBe(false);
    expect(attachments.isBound("raw_stone")).toBe(false);
  });
});
