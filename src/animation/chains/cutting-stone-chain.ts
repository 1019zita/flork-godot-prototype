import type { Vec2 } from "../../physics/shared/types";
import type { AnimationContext } from "../animation-registry";
import type { CurvePose } from "../character-rig";
import { WAIT_POSE, solveArmForHandTarget, type ArmSolution } from "./chain-kit";
import { STOW_SPOTS, RAW_STONE_STOW, setArmBehindTable } from "./prop-storage";
import { updateBladeFx, updateTableShake, updateStoneOverCutter, type ShakeSubject } from "./chain-fx";

/**
 * Phase 3.1B action B — cutting_stone chain (v4, user choreography):
 * idle → both hands push the marked stone left to the empty spot behind the
 * digital scale (the stone stays there) → both arms dive behind the stall and
 * heave the big cutter out → drop it on the spot directly in front of the boss
 * (cartoon shake) → the RIGHT hand steadies the machine while the LEFT hand
 * takes the stone and brings it to the wheel → feed through the blade →
 * reveal → the LEFT hand alone retrieves the opened stone and stows it behind
 * the scale → both arms heave the cutter back to its original stash spot and
 * layer → idle. One action per time window; nothing squeezed.
 */

/** Blade hub offset from the cutter's transform center, scene units (scale 1). */
export const CUTTER_BLADE_HUB: Vec2 = { x: 3.1, y: 0.5 };
export const CUTTER_BLADE_RADIUS = 7.0;
/** Stone center in the tray under the blade (from cutter center, scale 1). */
export const CUTTER_STONE_SEAT: Vec2 = { x: 3.1, y: 6.3 };
/** Feed travel while the blade cuts (start → end offsets from the seat). */
export const CUT_FEED_START: Vec2 = { x: 2.2, y: 0 };
export const CUT_FEED_END: Vec2 = { x: -1.6, y: 0 };
/** Hand rides this far above the stone center while carrying. */
export const STONE_CARRY_LIFT = 5.2;
/** Open-stone placement delta relative to the raw stone (visible-bottom aligned). */
export const OPEN_STONE_DELTA: Vec2 = { x: -1.53, y: -0.86 };
/** The cutter lands directly in front of the boss (the marked stone's old spot). */
export const CUTTER_SEAT_ON_TABLE: Vec2 = { x: 2, y: -24.5 };
/** The pushed stone rests behind the digital scale (bottom on the cloth). */
export const STONE_PUSHED: Vec2 = { x: 30, y: 66 };
/** Where the opened stone is stowed behind the scale. */
export const OPEN_STONE_STOW: Vec2 = { x: 32, y: 68 };

export const CUTTING_TIMING = {
  waitStart: 0,
  pushStart: 1.2,
  pushRelay: 2.6,
  pushEnd: 3.9,
  reachBack: 3.9,
  heaveStart: 4.6,
  clearEdge: 5.9,
  carry: 6.0,
  land: 7.0,
  shakeEnd: 7.75,
  reachStone: 7.85,
  grasp: 8.65,
  carryStone: 8.7,
  seatArrive: 10.2,
  seatSettle: 10.7,
  cutStart: 10.7,
  cutEnd: 13.1,
  reveal: 13.6,
  retrieveEnd: 15.2,
  cutterStowStart: 15.6,
  cutterClearBack: 16.9,
  cutterSinkEnd: 17.7,
  settleEnd: 18.8,
} as const;

export type CuttingPhase =
  | "waiting"
  | "pushing_stone"
  | "heaving_cutter"
  | "placing_cutter"
  | "carrying_stone"
  | "cutting"
  | "revealing"
  | "retrieving_open"
  | "stowing_cutter"
  | "releasing";

export function resolveCuttingPhase(t: number): CuttingPhase {
  const T = CUTTING_TIMING;
  if (t < T.pushStart) return "waiting";
  if (t < T.pushEnd) return "pushing_stone";
  if (t < T.land) return "heaving_cutter";
  if (t < T.reachStone) return "placing_cutter";
  if (t < T.seatArrive) return "carrying_stone";
  if (t < T.cutEnd) return "cutting";
  if (t < T.retrieveEnd) return "revealing";
  if (t < T.cutterStowStart) return "retrieving_open";
  return "stowing_cutter";
}

export function resolveCuttingRawState(
  t: number,
): "RESTING_ON_SURFACE" | "CONTACTING" | "HELD" {
  const T = CUTTING_TIMING;
  if (t < T.pushStart) return "RESTING_ON_SURFACE";
  if (t < T.reveal) return "HELD";
  return "RESTING_ON_SURFACE";
}

export interface CuttingPlan {
  cutterStow: Vec2;
  cutterClear: Vec2;
  cutterPlaced: Vec2;
  bladeHub: Vec2;
  bladeRadius: number;
  feedStartStone: Vec2;
  feedEndStone: Vec2;
  openSwapPos: Vec2;
  /** push choreography: both hands start behind the stone, the left finishes */
  rightPushStart: ArmSolution;
  rightPushEnd: ArmSolution;
  leftPushStart: ArmSolution;
  leftPushEnd: ArmSolution;
  heaveHands: { rise: ArmSolution; top: ArmSolution; place: ArmSolution };
  leftHeave: ArmSolution;
  leftBrace: ArmSolution;
  /** the left hand carries the pushed stone to its reach limit near the blade */
  leftCarryStone: ArmSolution;
  /** the right hand resting on the machine during the cut */
  rightMachineRest: ArmSolution;
  /** the left hand rides the retrieved open stone back across the table */
  leftRetrieveStart: ArmSolution;
  leftRetrieveMid: ArmSolution;
  leftRetrieveEnd: ArmSolution;
  leftMagDiveHold: ArmSolution;
}

/**
 * Pure plan from the LIVE rest transforms. The cutter lands directly in front
 * of the boss (the marked stone's old spot); the stone is pushed behind the
 * digital scale; the left hand carries the stone as far as its reach allows
 * and a short slide settles it into the tray.
 */
export function computeCuttingPlan(
  cutterRest: { x: number; y: number; scale: number; rotation: number },
  stoneRest: { x: number; y: number; scale: number },
  tableRest: { x: number; y: number; scale: number },
): CuttingPlan {
  if (Math.abs(cutterRest.rotation) > 1e-6) {
    throw new Error("cutting chain expects the cutter resting at rotation 0");
  }
  const s = cutterRest.scale;
  const cutterStow = { x: STOW_SPOTS.stone_cutter.x, y: STOW_SPOTS.stone_cutter.y };
  const clearY = 60 - (23.68 * s) / 2 - 1.5;
  const cutterClear = { x: cutterStow.x, y: clearY };
  const seatOnTable = {
    x: tableRest.x + CUTTER_SEAT_ON_TABLE.x * tableRest.scale,
    y: tableRest.y + CUTTER_SEAT_ON_TABLE.y * tableRest.scale,
  };
  const cutterPlaced = {
    x: seatOnTable.x - CUTTER_STONE_SEAT.x * s,
    y: seatOnTable.y - CUTTER_STONE_SEAT.y * s,
  };
  const bladeHub = {
    x: cutterPlaced.x + CUTTER_BLADE_HUB.x * s,
    y: cutterPlaced.y + CUTTER_BLADE_HUB.y * s,
  };
  const cutStoneHome = {
    x: cutterPlaced.x + CUTTER_STONE_SEAT.x * s,
    y: cutterPlaced.y + CUTTER_STONE_SEAT.y * s,
  };
  const feedStartStone = { x: cutStoneHome.x + CUT_FEED_START.x * s, y: cutStoneHome.y + CUT_FEED_START.y * s };
  const feedEndStone = { x: cutStoneHome.x + CUT_FEED_END.x * s, y: cutStoneHome.y + CUT_FEED_END.y * s };

  // Push: both hands bend their elbows and travel TO the stone (the stone
  // never snaps to the hands — the bind uses the live continuity offset).
  // The right hand pushes from the stone's right edge to the relay point at
  // the right arm's limit; the left hand takes over and finishes behind the
  // digital scale.
  const pushRelayStone = { x: 63, y: 64.9 };
  const rightPushStart = solveArmForHandTarget(5, "right", {
    x: stoneRest.x + 6, y: stoneRest.y - 1,
  });
  const rightPushEnd = solveArmForHandTarget(5, "right", {
    x: pushRelayStone.x + 5, y: pushRelayStone.y - 5.5,
  });
  const leftPushStart = solveArmForHandTarget(5, "left", {
    x: pushRelayStone.x - 5, y: pushRelayStone.y - 6,
  });
  const leftPushEnd = solveArmForHandTarget(5, "left", {
    x: STONE_PUSHED.x + 7, y: STONE_PUSHED.y - 6,
  });

  // Heave: the hands ride the cutter's near (left-top) edge.
  const heaveHands = {
    rise: solveArmForHandTarget(5, "right", { x: cutterStow.x - 14, y: cutterStow.y - 4 }),
    top: solveArmForHandTarget(5, "right", { x: cutterClear.x - 16, y: cutterClear.y - 2 }),
    place: solveArmForHandTarget(6, "right", { x: cutterPlaced.x - 16, y: cutterPlaced.y - 21 }),
  };
  const leftHeave = solveArmForHandTarget(5, "left", { x: cutterStow.x - 22, y: cutterStow.y - 6 });
  const leftBrace = solveArmForHandTarget(8, "left", { x: 60, y: 74 });

  // The left hand carries the pushed stone toward the blade as far as its
  // reach allows; a short slide then settles the stone into the tray.
  const leftCarryStone = solveArmForHandTarget(8, "left", {
    x: feedStartStone.x, y: feedStartStone.y - STONE_CARRY_LIFT * stoneRest.scale,
  });
  const rightMachineRest = solveArmForHandTarget(6, "right", {
    x: cutterPlaced.x + 14, y: cutterPlaced.y - 8,
  });

  const openSwapPos = {
    x: feedEndStone.x + OPEN_STONE_DELTA.x * stoneRest.scale,
    y: feedEndStone.y + OPEN_STONE_DELTA.y * stoneRest.scale,
  };

  // The left hand rides the retrieved stone across the table (the stone is
  // bound to hand_left during the retrieve — the hand is the driver).
  const leftRetrieveStart = solveArmForHandTarget(7, "left", {
    x: openSwapPos.x, y: openSwapPos.y - STONE_CARRY_LIFT * stoneRest.scale,
  });
  const leftRetrieveMid = solveArmForHandTarget(6, "left", {
    x: (openSwapPos.x + OPEN_STONE_STOW.x) / 2,
    y: (openSwapPos.y + OPEN_STONE_STOW.y) / 2 - STONE_CARRY_LIFT * stoneRest.scale,
  });
  const leftRetrieveEnd = solveArmForHandTarget(6, "left", {
    x: OPEN_STONE_STOW.x, y: OPEN_STONE_STOW.y - STONE_CARRY_LIFT * stoneRest.scale,
  });
  const leftMagDiveHold = leftRetrieveStart;

  return {
    cutterStow, cutterClear, cutterPlaced,
    bladeHub, bladeRadius: CUTTER_BLADE_RADIUS * s,
    feedStartStone, feedEndStone, openSwapPos,
    rightPushStart, rightPushEnd, leftPushStart, leftPushEnd,
    heaveHands, leftHeave, leftBrace, leftCarryStone, rightMachineRest,
    leftRetrieveStart, leftRetrieveMid, leftRetrieveEnd, leftMagDiveHold,
  };
}

/** The stone position at the push relay (where the right hand hands over). */
export const PUSH_RELAY_STONE: Vec2 = { x: 63, y: 64.9 };

/** Stone position while it is pushed then relay-slid (before it is lifted). */
export function pushedStonePositionAt(t: number, stoneRest: Vec2): Vec2 | null {
  const T = CUTTING_TIMING;
  const lerp = (a: Vec2, b: Vec2, k: number): Vec2 => ({
    x: a.x + (b.x - a.x) * k,
    y: a.y + (b.y - a.y) * k,
  });
  if (t < T.pushStart) return stoneRest;
  if (t < T.pushRelay) return lerp(stoneRest, PUSH_RELAY_STONE, (t - T.pushStart) / (T.pushRelay - T.pushStart));
  if (t < T.pushEnd) return lerp(PUSH_RELAY_STONE, STONE_PUSHED, (t - T.pushRelay) / (T.pushEnd - T.pushRelay));
  if (t < T.seatArrive) return STONE_PUSHED;
  return null; // from here the stone is seated / fed — see seatedStonePositionAt
}

/** Stone position during the seat settle and the feed, pure f(t). */
export function seatedStonePositionAt(t: number, plan: CuttingPlan): Vec2 | null {
  const T = CUTTING_TIMING;
  const lerp = (a: Vec2, b: Vec2, k: number): Vec2 => ({
    x: a.x + (b.x - a.x) * k,
    y: a.y + (b.y - a.y) * k,
  });
  const seat = {
    x: plan.cutterPlaced.x + CUTTER_STONE_SEAT.x * (plan.bladeRadius / CUTTER_BLADE_RADIUS),
    y: plan.cutterPlaced.y + CUTTER_STONE_SEAT.y * (plan.bladeRadius / CUTTER_BLADE_RADIUS),
  };
  if (t < T.seatArrive || t >= T.reveal) return null;
  if (t < T.seatSettle) {
    const k = (t - T.seatArrive) / (T.seatSettle - T.seatArrive);
    return lerp({ x: seat.x - 4.5, y: seat.y - 3.5 }, seat, k);
  }
  const feedK = Math.min(1, (t - T.seatSettle) / (T.cutEnd - T.seatSettle));
  return lerp(seat, { x: seat.x + CUT_FEED_END.x * 2, y: seat.y + CUT_FEED_END.y * 2 }, feedK);
}

/** Cutter proxy position along its storage→placed→storage journey, pure f(t). */
export function cutterPositionAt(t: number, plan: CuttingPlan): Vec2 {
  const T = CUTTING_TIMING;
  const lerp = (a: Vec2, b: Vec2, k: number): Vec2 => ({
    x: a.x + (b.x - a.x) * k,
    y: a.y + (b.y - a.y) * k,
  });
  if (t < T.heaveStart) return plan.cutterStow;
  if (t < T.clearEdge) return lerp(plan.cutterStow, plan.cutterClear, (t - T.heaveStart) / (T.clearEdge - T.heaveStart));
  if (t < T.land) {
    const carryEnd = T.land - 0.25;
    const carryK = Math.min(1, (t - T.clearEdge) / (carryEnd - T.clearEdge));
    const pos = lerp(plan.cutterClear, { x: plan.cutterPlaced.x, y: plan.cutterClear.y }, carryK);
    if (t < carryEnd) return pos;
    const dropK = (t - carryEnd) / 0.25;
    return { x: pos.x, y: pos.y + (plan.cutterPlaced.y - pos.y) * dropK * dropK };
  }
  if (t < T.cutterStowStart) return plan.cutterPlaced;
  if (t < T.cutterClearBack) return lerp(plan.cutterPlaced, plan.cutterClear, (t - T.cutterStowStart) / (T.cutterClearBack - T.cutterStowStart));
  if (t < T.cutterSinkEnd) return lerp(plan.cutterClear, plan.cutterStow, (t - T.cutterClearBack) / (T.cutterSinkEnd - T.cutterClearBack));
  return plan.cutterStow;
}

/** True while the cutter sits behind the stall (stash layer). */
export function cutterInStash(t: number): boolean {
  const T = CUTTING_TIMING;
  return t < T.clearEdge || t >= T.cutterStowStart;
}

/** Table shake decay envelope start: elapsed time since the landing. */
export function shakeElapsed(t: number): number {
  return t - CUTTING_TIMING.land;
}

/**
 * Adds the cutting segments at absolute time `at` (labels prefixed `prefix`).
 * Returns the per-frame state machine closure.
 */
export function buildCuttingSegments(
  timeline: gsap.core.Timeline,
  context: AnimationContext,
  at: number,
  prefix: string,
): (localT: number) => void {
  const { character, scene } = context;
  const cutterRest = scene.getRestTransform("stone_cutter");
  const stoneRest = scene.getRestTransform("raw_stone");
  const tableRest = scene.getRestTransform("table");
  const plan = computeCuttingPlan(cutterRest, stoneRest, tableRest);
  const T = CUTTING_TIMING;

  const shakeSubjects: ShakeSubject[] = [
    { id: "table", base: { ...tableRest }, rotShare: 1 },
    { id: "digital_scale", base: scene.getRestTransform("digital_scale"), rotShare: 0.4 },
    { id: "marker", base: scene.getRestTransform("marker"), rotShare: 0.4 },
    { id: "marker_cap", base: scene.getRestTransform("marker_cap"), rotShare: 0.4 },
    // The stone's shake base is where it actually is at the landing (it was
    // pushed away before the cutter comes down) — never its original rest.
    { id: "raw_stone", base: { ...STONE_PUSHED, rotation: 0 }, rotShare: 0.4 },
  ];

  const pose: CurvePose = { ...WAIT_POSE };
  const applyPose = () => character.applyCurvePose(pose);
  const stoneCarryOffset = { x: 0, y: STONE_CARRY_LIFT * stoneRest.scale };

  timeline.addLabel(`${prefix}wait`, at + T.waitStart);
  timeline.addLabel(`${prefix}push`, at + T.pushStart);
  timeline.addLabel(`${prefix}heave`, at + T.heaveStart);
  timeline.addLabel(`${prefix}land`, at + T.land);
  timeline.addLabel(`${prefix}cut`, at + T.cutStart);
  timeline.addLabel(`${prefix}reveal`, at + T.reveal);
  timeline.addLabel(`${prefix}stow`, at + T.cutterStowStart);

  timeline.set(pose, { ...WAIT_POSE }, at);

  // 1. Waiting sway.
  timeline.to(pose, { duration: 0.6, torsoBend: 1.4, ease: "sine.inOut", onUpdate: applyPose }, at + T.waitStart);

  // 2. Push: both hands hold the stone's back and shove it left together; the
  //    right hand hands over mid-push and the left completes the last stretch
  //    so the stone rests behind the digital scale.
  timeline.to(pose, {
    duration: T.pushRelay - T.pushStart, torsoBend: 5,
    armRightShoulder: plan.rightPushEnd.shoulderRot, armRightElbow: plan.rightPushEnd.elbowRot,
    armLeftShoulder: plan.leftPushStart.shoulderRot, armLeftElbow: plan.leftPushStart.elbowRot,
    ease: "power2.inOut", onUpdate: applyPose,
  }, at + T.pushStart);
  timeline.to(pose, {
    duration: T.pushEnd - T.pushRelay, torsoBend: 3,
    armLeftShoulder: plan.leftPushEnd.shoulderRot, armLeftElbow: plan.leftPushEnd.elbowRot,
    ease: "power2.inOut", onUpdate: applyPose,
  }, at + T.pushRelay);

  // 3. Both arms dive behind the stall and heave the big cutter up over the
  //    table edge (the whole body leans back — heavy!).
  timeline.to(pose, {
    duration: 0.35, torsoBend: -2,
    armRightShoulder: plan.heaveHands.rise.shoulderRot, armRightElbow: plan.heaveHands.rise.elbowRot,
    armLeftShoulder: plan.leftHeave.shoulderRot, armLeftElbow: plan.leftHeave.elbowRot,
    ease: "sine.out", onUpdate: applyPose,
  }, at + T.reachBack);
  timeline.to(pose, {
    duration: T.clearEdge - T.heaveStart, torsoBend: -6,
    armRightShoulder: plan.heaveHands.top.shoulderRot, armRightElbow: plan.heaveHands.top.elbowRot,
    armLeftShoulder: plan.leftBrace.shoulderRot - 10, armLeftElbow: plan.leftBrace.elbowRot,
    ease: "power2.inOut", onUpdate: applyPose,
  }, at + T.heaveStart);

  // 4. Carry a short way and drop the cutter directly in front of the boss —
  //    the landing triggers the cartoon table shake.
  timeline.to(pose, {
    duration: T.land - T.carry, torsoBend: 6,
    armRightShoulder: plan.heaveHands.place.shoulderRot, armRightElbow: plan.heaveHands.place.elbowRot,
    armLeftShoulder: plan.leftBrace.shoulderRot, armLeftElbow: plan.leftBrace.elbowRot,
    ease: "power2.inOut", onUpdate: applyPose,
  }, at + T.carry);

  // 5. The left hand takes the pushed stone and brings it toward the wheel;
  //    the right hand rests on the machine to steady it.
  timeline.to(pose, {
    duration: T.grasp - T.reachStone, torsoBend: 5,
    armLeftShoulder: plan.leftPushEnd.shoulderRot, armLeftElbow: plan.leftPushEnd.elbowRot,
    ease: "power2.out", onUpdate: applyPose,
  }, at + T.reachStone);
  timeline.to(pose, {
    duration: T.seatArrive - T.grasp, torsoBend: 7,
    armLeftShoulder: plan.leftCarryStone.shoulderRot, armLeftElbow: plan.leftCarryStone.elbowRot,
    armRightShoulder: plan.rightMachineRest.shoulderRot, armRightElbow: plan.rightMachineRest.elbowRot,
    ease: "power2.inOut", onUpdate: applyPose,
  }, at + T.grasp);

  // 6. Feed the stone through the blade (two eased hops), the right hand
  //    keeping the machine steady.
  timeline.to(pose, {
    duration: (T.cutEnd - T.cutStart) / 2, torsoBend: 8,
    armRightShoulder: plan.rightMachineRest.shoulderRot, armRightElbow: plan.rightMachineRest.elbowRot,
    ease: "sine.inOut", onUpdate: applyPose,
  }, at + T.cutStart);
  timeline.to(pose, {
    duration: (T.cutEnd - T.cutStart) / 2, torsoBend: 8,
    armRightShoulder: plan.rightMachineRest.shoulderRot, armRightElbow: plan.rightMachineRest.elbowRot,
    ease: "sine.inOut", onUpdate: applyPose,
  }, at + T.cutStart + (T.cutEnd - T.cutStart) / 2);

  // 7. Reveal under the dust burst, then the left hand carries the opened
  //    stone back across the table (the stone follows the binding).
  timeline.to(pose, {
    duration: (T.retrieveEnd - T.reveal) * 0.3, torsoBend: 7,
    armLeftShoulder: plan.leftMagDiveHold.shoulderRot, armLeftElbow: plan.leftMagDiveHold.elbowRot,
    ease: "power2.out", onUpdate: applyPose,
  }, at + T.reveal);
  timeline.to(pose, {
    duration: (T.retrieveEnd - T.reveal) * 0.35, torsoBend: 4,
    armLeftShoulder: plan.leftRetrieveMid.shoulderRot, armLeftElbow: plan.leftRetrieveMid.elbowRot,
    ease: "sine.inOut", onUpdate: applyPose,
  }, at + T.reveal + (T.retrieveEnd - T.reveal) * 0.3);
  timeline.to(pose, {
    duration: (T.retrieveEnd - T.reveal) * 0.35, torsoBend: 3,
    armLeftShoulder: plan.leftRetrieveEnd.shoulderRot, armLeftElbow: plan.leftRetrieveEnd.elbowRot,
    ease: "sine.inOut", onUpdate: applyPose,
  }, at + T.reveal + (T.retrieveEnd - T.reveal) * 0.65);

  // 8. Both arms heave the cutter back behind the stall (up, over, sink).
  timeline.to(pose, {
    duration: T.cutterClearBack - T.cutterStowStart, torsoBend: -5,
    armRightShoulder: plan.heaveHands.place.shoulderRot, armRightElbow: plan.heaveHands.place.elbowRot,
    armLeftShoulder: plan.leftHeave.shoulderRot, armLeftElbow: plan.leftHeave.elbowRot,
    ease: "power2.inOut", onUpdate: applyPose,
  }, at + T.cutterStowStart);

  // 9. Settle.
  timeline.to(pose, {
    duration: T.settleEnd - T.cutterSinkEnd, torsoBend: 0.6,
    armRightShoulder: 0, armRightElbow: 0,
    armLeftShoulder: 0, armLeftElbow: 0,
    ease: "power2.inOut", onUpdate: applyPose,
  }, at + T.cutterSinkEnd);

  // State machine (pure function of local time).
  let rawBoundHand: "left" | "right" | null = null;
  let openBound = false;
  const machine = (t: number) => {
    const T2 = CUTTING_TIMING;
    // Raw stone ownership: the push is two-handed (right → left relay); after
    // the reveal the raw stone is consumed (cut) and waits in the stash.
    const rawHand: "left" | "right" | null =
      (t >= T2.pushStart && t < T2.pushRelay) ? "right"
        : (t >= T2.pushRelay && t < T2.pushEnd) ? "left"
          : null;
    if (rawHand !== rawBoundHand) {
      if (rawBoundHand) context.attachments.unbind("raw_stone", "RESTING_ON_SURFACE");
      if (rawHand) {
        // Continuity bind: the stone stays exactly where it is and the hand
        // meets it there (no snap-to-hand).
        const handPoint = context.attachments.getScenePoint(
          rawHand === "left" ? "hand_left" : "hand_right",
        );
        const current = scene.getObjectTransform("raw_stone");
        const offset = handPoint
          ? { x: current.x - handPoint.x, y: current.y - handPoint.y }
          : { x: 0, y: stoneCarryOffset.y };
        context.attachments.bind("raw_stone", rawHand === "left" ? "hand_left" : "hand_right", offset);
      }
      rawBoundHand = rawHand;
    }

    // Raw stone world position: bound during the push; seated + fed after.
    if (!rawBoundHand) {
      if (t < T2.pushStart) {
        scene.setObjectTransform("raw_stone", { x: stoneRest.x, y: stoneRest.y, rotation: 0 });
        scene.setObjectLayer("raw_stone", "props");
        scene.setObjectVisible("raw_stone", true);
      } else if (t < T2.seatArrive) {
        const pos = pushedStonePositionAt(t, stoneRest);
        if (pos) scene.setObjectTransform("raw_stone", { x: pos.x, y: pos.y, rotation: 0 });
        scene.setObjectLayer("raw_stone", "props");
        scene.setObjectVisible("raw_stone", true);
      } else if (t < T2.reveal) {
        const pos = seatedStonePositionAt(t, plan);
        if (pos) scene.setObjectTransform("raw_stone", { x: pos.x, y: pos.y, rotation: 0 });
        scene.setObjectLayer("raw_stone", "props");
        scene.setObjectVisible("raw_stone", true);
      } else {
        // After the reveal the raw stone is gone (cut).
        scene.setObjectLayer("raw_stone", "stash");
        scene.setObjectTransform("raw_stone", {
          x: RAW_STONE_STOW.x, y: RAW_STONE_STOW.y, rotation: 0,
        });
        scene.setObjectVisible("raw_stone", false);
      }
    }

    // Opened stone: swap under the dust, glide behind the scale with the left
    // hand's retrieve, then rest tucked behind the scale (occluded by it).
    const holdingOpen = t >= T2.reveal && t < T2.retrieveEnd;
    if (holdingOpen && !openBound) {
      scene.setObjectVisible("raw_stone", false);
      scene.setObjectVisible("raw_stone_open_green", true);
      scene.setObjectTransform("raw_stone_open_green", { x: plan.openSwapPos.x, y: plan.openSwapPos.y, rotation: 0 });
      openBound = true;
    } else if (!holdingOpen && openBound) {
      context.attachments.unbind("raw_stone_open_green", "RESTING_ON_SURFACE");
      openBound = false;
    }
    if (openBound) {
      const k = Math.max(0, Math.min(1, (t - T2.reveal) / (T2.retrieveEnd - T2.reveal)));
      const ease = k * k * (3 - 2 * k);
      const gx = plan.openSwapPos.x + (OPEN_STONE_STOW.x - plan.openSwapPos.x) * ease;
      const gy = plan.openSwapPos.y + (OPEN_STONE_STOW.y - plan.openSwapPos.y) * ease;
      scene.setObjectTransform("raw_stone_open_green", { x: gx, y: gy, rotation: 0 });
      scene.setObjectLayer("raw_stone_open_green", "props");
    } else if (t >= T2.retrieveEnd) {
      scene.setObjectLayer("raw_stone_open_green", "props");
      scene.setObjectTransform("raw_stone_open_green", {
        x: OPEN_STONE_STOW.x, y: OPEN_STONE_STOW.y, rotation: 0,
      });
    }

    // Cutter: directly tweened (heavy, never bound), layer at the edge crossing.
    const pos = cutterPositionAt(t, plan);
    scene.setObjectLayer("stone_cutter", cutterInStash(t) ? "stash" : "props");
    scene.setObjectTransform("stone_cutter", { x: pos.x, y: pos.y, rotation: 0 });
    scene.setObjectVisible("stone_cutter", true);
    // While the stone is seated/fed it must read as IN FRONT of the machine.
    updateStoneOverCutter(scene, t >= T2.seatArrive && t < T2.retrieveEnd);

    // Machine fx: blade spin + vibration + dust.
    const fxActive = t >= T2.cutStart && t < T2.reveal;
    const spinT = Math.max(0, Math.min(t, T2.reveal) - T2.cutStart);
    updateBladeFx(scene, {
      hub: plan.bladeHub, radius: plan.bladeRadius,
      rotation: spinT * 540, visible: fxActive,
    });
    scene.setObjectVisible("fx_stone_dust", t >= T2.cutStart && t < T2.reveal + 0.5);
    if (t >= T2.cutStart) {
      const dustScale = t < T2.reveal ? 1 : 1 + 0.35 * Math.max(0, 1 - (t - T2.reveal) / 0.6);
      scene.setObjectTransform("fx_stone_dust", {
        x: plan.bladeHub.x + 0.5, y: plan.bladeHub.y + 3.2, scale: dustScale, rotation: 0,
      });
    }

    // Table shake after the landing.
    updateTableShake(scene, shakeSubjects, t - T2.land);

    // Arm dives: behind the table whenever that hand is below the edge.
    const rightDiving =
      (t >= T2.reachBack + 0.3 && t < T2.clearEdge - 0.1) ||
      (t >= T2.cutterStowStart + 0.4 && t < T2.cutterSinkEnd);
    const leftDiving =
      (t >= T2.reachBack + 0.3 && t < T2.clearEdge - 0.1) ||
      (t >= T2.cutterStowStart + 0.4 && t < T2.cutterSinkEnd);
    setArmBehindTable(scene, "right", rightDiving);
    setArmBehindTable(scene, "left", leftDiving);

    context.attachments.setPropState("raw_stone", resolveCuttingRawState(t));
  };
  return machine;
}
