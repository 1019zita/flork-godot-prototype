import type { Vec2 } from "../../physics/shared/types";
import type { AnimationContext } from "../animation-registry";
import {
  WAIT_POSE,
  rotateOffset,
  gripOffsetForRotation,
  solveArmForHandTarget,
  type ArmSolution,
} from "./chain-kit";
import { updateMarkLine } from "./chain-fx";

/**
 * Phase 3.1B action A — marking_stone chain:
 * idle → reach_marker → pickup_marker → approach_stone → draw_cut_line
 * → retract_hand → putdown_marker → idle.
 *
 * The cut-line mark appears progressively (SVG stroke dash reveal) as the pen
 * nib traces the stone's top surface; the nib stays on the path because the
 * hand targets are derived from the same path samples.
 */

/** Prop-local marker grip point (mid-barrel), scene units from prop center. */
export const MARKER_GRIP_ANCHOR: Vec2 = { x: -0.68, y: -1.88 };
/** Prop-local nib position relative to the grip anchor (rotation 0). */
export const MARKER_NIB_FROM_ANCHOR: Vec2 = { x: -9.2, y: 5.68 };
/** Pen tilt while drawing: the pen axis aims into the stone's center region,
 *  held at roughly 45 degrees down-left (user-tuned +15 from vertical). */
export const MARKER_DRAW_ROT = -19;

export const MARKING_TIMING = {
  waitStart: 0,
  reachStart: 1.4,
  contact: 2.1,
  grasp: 2.2,
  approach: 2.6,
  drawStart: 3.4,
  drawEnd: 5.0,
  liftPen: 5.0,
  returnPen: 5.45,
  contact2: 6.15,
  release: 6.3,
  settleEnd: 7.2,
} as const;

export type MarkingPhase =
  | "waiting"
  | "reaching"
  | "contacting"
  | "carrying_pen"
  | "drawing"
  | "returning_pen"
  | "putting_down"
  | "releasing";

export function resolveMarkingPhase(t: number): MarkingPhase {
  const T = MARKING_TIMING;
  if (t < T.reachStart) return "waiting";
  if (t < T.contact) return "reaching";
  if (t < T.grasp) return "contacting";
  if (t < T.approach) return "carrying_pen";
  if (t < T.drawEnd) return "drawing";
  if (t < T.returnPen) return "returning_pen";
  if (t < T.release) return "putting_down";
  return "releasing";
}

export function resolveMarkingPropState(
  t: number,
): "RESTING_ON_SURFACE" | "CONTACTING" | "HELD" {
  const T = MARKING_TIMING;
  if (t < T.contact) return "RESTING_ON_SURFACE";
  if (t < T.grasp) return "CONTACTING";
  if (t < T.contact2) return "HELD";
  if (t < T.release) return "CONTACTING";
  return "RESTING_ON_SURFACE";
}

/**
 * Mark path down the stone's RIGHT side edge in STONE-LOCAL coordinates
 * (the stone's center is the origin). The mark path element lives inside the
 * stone's object group, so it rides every push/slide/carry automatically.
 */
export const MARK_PATH_LOCAL = {
  p0: { x: 5.7, y: -7.85 },
  ctrl: { x: 10.0, y: -2.55 },
  p1: { x: 8.7, y: 3.15 },
  minY: -7.85,
  maxY: 3.15,
} as const;

export function markPathPoint(u: number): Vec2 {
  const { p0, ctrl, p1 } = MARK_PATH_LOCAL;
  const mt = 1 - u;
  return {
    x: mt * mt * p0.x + 2 * mt * u * ctrl.x + u * u * p1.x,
    y: mt * mt * p0.y + 2 * mt * u * ctrl.y + u * u * p1.y,
  };
}

export function markPathD(): string {
  const p0 = markPathPoint(0);
  const ctrl = MARK_PATH_LOCAL.ctrl;
  const p1 = markPathPoint(1);
  const f = (n: number) => n.toFixed(2);
  return `M ${f(p0.x)} ${f(p0.y)} Q ${f(ctrl.x)} ${f(ctrl.y)}, ${f(p1.x)} ${f(p1.y)}`;
}

export interface MarkingPlan {
  gripTarget: Vec2;
  carry: ArmSolution;
  drawHands: [ArmSolution, ArmSolution, ArmSolution, ArmSolution];
  drawRot: number;
}

/**
 * Pure plan from the LIVE rest transforms. The nib lands on the mark path
 * (hand = nibPoint − R(drawRot)·(nib − anchor)) so the pen tip and the
 * appearing line occupy the same world points. The pen holds a steady
 * down-left tilt aimed into the stone's center region.
 */
export function computeMarkingPlan(
  markerRest: { x: number; y: number; rotation: number },
  stoneRest: Vec2,
): MarkingPlan {
  const anchorWorld = rotateOffset(MARKER_GRIP_ANCHOR, markerRest.rotation);
  const gripTarget = { x: markerRest.x + anchorWorld.x, y: markerRest.y + anchorWorld.y };
  const carry = solveArmForHandTarget(5, "right", gripTarget);
  const drawRot = MARKER_DRAW_ROT;
  const nibFromAnchor = MARKER_NIB_FROM_ANCHOR;
  const drawHands = [0, 1 / 3, 2 / 3, 1].map((u) => {
    const nibLocal = markPathPoint(u);
    const nib = { x: stoneRest.x + nibLocal.x, y: stoneRest.y + nibLocal.y };
    const nibWorld = rotateOffset(nibFromAnchor, drawRot);
    const hand = { x: nib.x - nibWorld.x, y: nib.y - nibWorld.y };
    return solveArmForHandTarget(6, "right", hand);
  }) as MarkingPlan["drawHands"];
  return { gripTarget, carry, drawHands, drawRot };
}

/**
 * Adds the marking segments at absolute time `at` (labels prefixed `prefix`).
 * Returns the segment end time. Pose tweens start/end exactly on WAIT_POSE.
 */
export function buildMarkingSegments(
  timeline: gsap.core.Timeline,
  context: AnimationContext,
  at: number,
  prefix: string,
): (t: number) => void {
  const { character, scene } = context;
  const markerRest = scene.getRestTransform("marker");
  const stoneRest = scene.getRestTransform("raw_stone");
  const plan = computeMarkingPlan(markerRest, stoneRest);
  const T = MARKING_TIMING;
  const pathD = markPathD();

  const pose: typeof WAIT_POSE = { ...WAIT_POSE };
  const penRot = { value: markerRest.rotation };
  const applyPose = () => character.applyCurvePose(pose);

  timeline.addLabel(`${prefix}wait`, at + T.waitStart);
  timeline.addLabel(`${prefix}reach`, at + T.reachStart);
  timeline.addLabel(`${prefix}contact`, at + T.contact);
  timeline.addLabel(`${prefix}grasp`, at + T.grasp);
  timeline.addLabel(`${prefix}draw`, at + T.drawStart);
  timeline.addLabel(`${prefix}putdown`, at + T.contact2);
  timeline.addLabel(`${prefix}release`, at + T.release);

  timeline.set(pose, { ...WAIT_POSE }, at);
  timeline.set(penRot, { value: markerRest.rotation }, at);

  // 1. Waiting sway.
  timeline.to(pose, { duration: 0.7, torsoBend: 1.4, ease: "sine.inOut", onUpdate: applyPose }, at + T.waitStart);
  timeline.to(pose, { duration: 0.7, torsoBend: 0.6, ease: "sine.inOut", onUpdate: applyPose }, at + T.waitStart + 0.7);

  // 2. Reach the pen where it lies.
  timeline.to(pose, {
    duration: 0.25, torsoBend: -0.4, armRightShoulder: -2, armRightElbow: 4,
    ease: "sine.out", onUpdate: applyPose,
  }, at + T.reachStart);
  timeline.to(pose, {
    duration: 0.4, torsoBend: 3.5,
    armRightShoulder: plan.carry.shoulderRot, armRightElbow: plan.carry.elbowRot,
    ease: "power2.out", onUpdate: applyPose,
  }, at + T.reachStart + 0.25);

  // 3. Lift the pen and tilt it for drawing.
  timeline.to(pose, {
    duration: T.approach - T.grasp, torsoBend: 5,
    armRightShoulder: plan.drawHands[0].shoulderRot + 4,
    armRightElbow: plan.drawHands[0].elbowRot + 14,
    ease: "power2.inOut", onUpdate: applyPose,
  }, at + T.grasp);
  timeline.to(penRot, { duration: T.approach - T.grasp, value: plan.drawRot, ease: "power2.inOut" }, at + T.grasp);

  // 4. Approach: descend so the nib meets the path start.
  timeline.to(pose, {
    duration: T.drawStart - T.approach, torsoBend: 6,
    armRightShoulder: plan.drawHands[0].shoulderRot,
    armRightElbow: plan.drawHands[0].elbowRot,
    ease: "sine.inOut", onUpdate: applyPose,
  }, at + T.approach);

  // 5. Draw: trace the path (3 eased hops), mark reveals in sync.
  for (let i = 1; i < plan.drawHands.length; i++) {
    const t0 = T.drawStart + ((T.drawEnd - T.drawStart) * (i - 1)) / (plan.drawHands.length - 1);
    const t1 = T.drawStart + ((T.drawEnd - T.drawStart) * i) / (plan.drawHands.length - 1);
    timeline.to(pose, {
      duration: t1 - t0, ease: "sine.inOut",
      armRightShoulder: plan.drawHands[i].shoulderRot,
      armRightElbow: plan.drawHands[i].elbowRot,
      onUpdate: applyPose,
    }, at + t0);
  }

  // 6. Lift the pen off the stone and restore its resting tilt.
  timeline.to(pose, {
    duration: T.returnPen - T.liftPen, torsoBend: 4.5,
    armRightShoulder: plan.carry.shoulderRot, armRightElbow: plan.carry.elbowRot,
    ease: "power2.inOut", onUpdate: applyPose,
  }, at + T.liftPen);
  timeline.to(penRot, { duration: T.returnPen - T.liftPen, value: markerRest.rotation, ease: "power2.inOut" }, at + T.liftPen);

  // 7. Return the pen to its rest grip point and let go after table contact.
  timeline.to(pose, {
    duration: T.release - T.returnPen, torsoBend: 3.5,
    armRightShoulder: plan.carry.shoulderRot, armRightElbow: plan.carry.elbowRot,
    ease: "power2.inOut", onUpdate: applyPose,
  }, at + T.returnPen);

  // 8. Settle back to waiting.
  timeline.to(pose, {
    duration: T.settleEnd - T.release, torsoBend: 0.6,
    armRightShoulder: 0, armRightElbow: 0, ease: "power2.inOut", onUpdate: applyPose,
  }, at + T.release);

  // Prop state machine (pure function of local time).
  let bound = false;
  const machine = (t: number) => {
    const shouldHold = t >= T.grasp && t < T.release;
    if (shouldHold && !bound) {
      context.attachments.bind("marker", "hand_right", gripOffsetForRotation(MARKER_GRIP_ANCHOR, penRot.value));
      bound = true;
    } else if (!shouldHold && bound) {
      context.attachments.unbind("marker", "RESTING_ON_SURFACE");
      scene.setObjectTransform("marker", {
        x: markerRest.x, y: markerRest.y, rotation: markerRest.rotation,
      });
      bound = false;
    }
    if (bound) {
      context.attachments.setBindingOffset("marker", gripOffsetForRotation(MARKER_GRIP_ANCHOR, penRot.value));
      scene.setObjectTransform("marker", { rotation: penRot.value });
    }
    context.attachments.setPropState("marker", resolveMarkingPropState(t));
    // Progressive cut-line mark: hidden before drawing, stays after.
    const markVisible = t >= T.drawStart;
    const progress = Math.max(0, Math.min(1, (t - T.drawStart) / (T.drawEnd - T.drawStart)));
    updateMarkLine(scene, pathD, progress, markVisible, { minY: MARK_PATH_LOCAL.minY, maxY: MARK_PATH_LOCAL.maxY });
  };
  return machine;
}

/** Convenience wrapper used by the standalone chain registration. */
export function machineForTimeline(
  timeline: gsap.core.Timeline,
  machine: (t: number) => void,
): void {
  const directorUpdate = timeline.eventCallback("onUpdate") as (() => void) | undefined;
  timeline.eventCallback("onUpdate", () => {
    machine(timeline.time());
    if (directorUpdate) directorUpdate();
  });
}
