import type { CurvePose } from "../character-rig";
import type { Vec2 } from "../../physics/shared/types";
import type { AnimationContext } from "../animation-registry";
import { WAIT_POSE, gripOffsetForRotation, solveArmForHandTarget, type ArmSolution } from "./chain-kit";
import { STOW_SPOTS, setArmBehindTable } from "./prop-storage";

/**
 * Phase 3.1 — first continuous action chain (v3, storage flow):
 * idle → draw flashlight from behind the stall → flip it in the fist →
 * inspect the stone → stow it back behind the stall → idle.
 *
 * Storage contract (user directive): the flashlight lives at its stow spot in
 * the STASH layer (in front of the boss, occluded by the tablecloth). Drawing
 * = the prop rises over the table's back edge in the stash layer, the hand
 * meets it at the emergence point, and the layer switches to held exactly
 * there (no overlap with the table → no visible pop). Stowing reverses the
 * same path: back to the emergence, layer switch to stash, sink behind.
 */

/** Prop-local flashlight grip point (scene units from the prop's center, rotation 0). */
export const FLASHLIGHT_GRIP_ANCHOR: Vec2 = { x: -2.67, y: 0.84 };

export { WAIT_POSE, solveArmForHandTarget, gripOffsetForRotation };
export type { ArmSolution } from "./chain-kit";

export const FLASHLIGHT_STOW = STOW_SPOTS.flashlight;
/** Where the prop clears the table's back edge and the hand meets it. */
export const FLASHLIGHT_EMERGENCE: Vec2 = { x: FLASHLIGHT_STOW.x, y: 55 };

/** Segment boundaries in seconds (one loop iteration). */
export const CHAIN_TIMING = {
  waitStart: 0,
  reachStart: 1.2,
  edgeArrive: 1.7,
  diveEnd: 2.05,
  riseEnd: 2.6,
  emergeStart: 1.55,
  grasp: 2.05,
  lift: 2.6,
  flip: 3.45,
  aim: 3.8,
  putdownStart: 5.6,
  stowSwitch: 6.3,
  sinkEnd: 6.95,
  settleEnd: 7.8,
} as const;

export type ChainPhase =
  | "waiting"
  | "reaching_back"
  | "emerging"
  | "held"
  | "stowing"
  | "settling";

export function resolveChainPhase(t: number): ChainPhase {
  const T = CHAIN_TIMING;
  if (t < T.reachStart) return "waiting";
  if (t < T.emergeStart) return "reaching_back";
  if (t < T.grasp) return "emerging";
  if (t < T.putdownStart) return "held";
  if (t < T.sinkEnd) return "stowing";
  return "settling";
}

export function resolveChainPropState(t: number): "RESTING_ON_SURFACE" | "CONTACTING" | "HELD" {
  const T = CHAIN_TIMING;
  if (t < T.grasp - 0.08) return "RESTING_ON_SURFACE";
  if (t < T.grasp) return "CONTACTING";
  if (t < T.stowSwitch) return "HELD";
  return "RESTING_ON_SURFACE";
}

export interface ChainPlan {
  edge: Vec2;
  gripBehind: Vec2;
  emergence: Vec2;
  edgePose: ArmSolution;
  divePose: ArmSolution;
  risePose: ArmSolution;
  reach: ArmSolution;
  lift: ArmSolution;
  aim: ArmSolution;
  flipRot: number;
  aimRot: number;
  headToStoneErrorDeg: number;
}

export function computeChainPlan(
  stoneRest: { x: number; y: number },
  emergence: Vec2 = FLASHLIGHT_EMERGENCE,
): ChainPlan {
  // The grip point of the stowed flashlight (its handle), just behind the
  // tablecloth — the hand dives to exactly this point.
  const stowCenter = { x: FLASHLIGHT_STOW.x, y: FLASHLIGHT_STOW.y };
  const gripBehind = { x: stowCenter.x + FLASHLIGHT_GRIP_ANCHOR.x, y: stowCenter.y + FLASHLIGHT_GRIP_ANCHOR.y };
  const edge = { x: emergence.x, y: 61 };
  const edgePose = solveArmForHandTarget(5, "right", edge, { minReach: 8, maxReach: 31 });
  const divePose = solveArmForHandTarget(4, "right", gripBehind, { minReach: 8, maxReach: 31 });
  const risePose = solveArmForHandTarget(5, "right", emergence, { minReach: 8, maxReach: 31 });
  const reach = risePose;
  const liftHand = { x: emergence.x + 4, y: emergence.y - 10 };
  const lift = solveArmForHandTarget(4, "right", liftHand);
  const aimHand = { x: stoneRest.x + 44.2, y: stoneRest.y - 9.35 };
  const aim = solveArmForHandTarget(6, "right", aimHand);
  const flipRot = -180;
  const aimRot =
    (Math.atan2(stoneRest.y - aim.handTip.y, stoneRest.x - aim.handTip.x) * 180) / Math.PI;
  const headRad = (aimRot * Math.PI) / 180;
  const headDir = { x: Math.cos(headRad), y: Math.sin(headRad) };
  const toStone = { x: stoneRest.x - aim.handTip.x, y: stoneRest.y - aim.handTip.y };
  const toStoneLen = Math.hypot(toStone.x, toStone.y) || 1;
  const headToStoneErrorDeg =
    (Math.acos(Math.max(-1, Math.min(1, (headDir.x * toStone.x + headDir.y * toStone.y) / toStoneLen))) *
      180) /
    Math.PI;
  return {
    edge, gripBehind, emergence, edgePose, divePose, risePose,
    reach, lift, aim, flipRot, aimRot, headToStoneErrorDeg,
  };
}

/**
 * Builds the full chain on one master timeline (repeat(-1), paused — the
 * director plays it). All prop/layer state is a pure function of time.
 */
export function buildInspectFlashlightChain(
  timeline: gsap.core.Timeline,
  context: AnimationContext,
): void {
  const { character, attachments, scene } = context;
  const stoneRest = scene.getRestTransform("raw_stone");
  const plan = computeChainPlan(stoneRest);
  const T = CHAIN_TIMING;
  const stow = FLASHLIGHT_STOW;
  const emergence = FLASHLIGHT_EMERGENCE;

  timeline.repeat(-1);

  const pose: CurvePose = { ...WAIT_POSE };
  const propRot = { value: stow.rotation };
  const stowProxy = { x: stow.x, y: stow.y, rot: stow.rotation };
  const applyPose = () => character.applyCurvePose(pose);

  timeline.addLabel("wait", T.waitStart);
  timeline.addLabel("reach", T.reachStart);
  timeline.addLabel("emerge", T.emergeStart);
  timeline.addLabel("grasp", T.grasp);
  timeline.addLabel("flip", T.flip);
  timeline.addLabel("aim", T.aim);
  timeline.addLabel("stow", T.stowSwitch);
  timeline.addLabel("release", T.sinkEnd);

  timeline.set(pose, { ...WAIT_POSE }, 0);
  timeline.set(propRot, { value: stow.rotation }, 0);
  timeline.set(stowProxy, { x: stow.x, y: stow.y, rot: stow.rotation }, 0);

  // 1. Waiting sway.
  timeline.to(pose, { duration: 0.6, torsoBend: 1.4, ease: "sine.inOut", onUpdate: applyPose }, T.waitStart);
  timeline.to(pose, { duration: 0.6, torsoBend: 0.6, ease: "sine.inOut", onUpdate: applyPose }, T.waitStart + 0.6);

  // 2. Reach behind: the hand travels to the table's back edge above the
  //    stow spot, then DIVES under the tablecloth (the whole arm z-orders
  //    behind the table while below the edge) and grips the flashlight's
  //    handle in the dark.
  timeline.to(pose, {
    duration: 0.25, torsoBend: -0.4, armRightShoulder: -2, armRightElbow: 4,
    ease: "sine.out", onUpdate: applyPose,
  }, T.reachStart);
  timeline.to(pose, {
    duration: 0.25, torsoBend: 3,
    armRightShoulder: plan.edgePose.shoulderRot, armRightElbow: plan.edgePose.elbowRot,
    ease: "power2.out", onUpdate: applyPose,
  }, T.reachStart + 0.25);
  timeline.to(pose, {
    duration: T.diveEnd - T.edgeArrive, torsoBend: 4,
    armRightShoulder: plan.divePose.shoulderRot, armRightElbow: plan.divePose.elbowRot,
    ease: "power2.in", onUpdate: applyPose,
  }, T.edgeArrive);

  // 3. Rise together: bound behind the cloth, the hand carries the flashlight
  //    up over the edge; when both are fully clear, the arm returns in front
  //    and the layer switches to held (no visible pop).
  timeline.to(pose, {
    duration: T.riseEnd - T.diveEnd, torsoBend: 5,
    armRightShoulder: plan.risePose.shoulderRot, armRightElbow: plan.risePose.elbowRot,
    ease: "power2.out", onUpdate: applyPose,
  }, T.diveEnd);

  // 4. Lift for the flip.
  timeline.to(pose, {
    duration: T.lift - T.riseEnd, torsoBend: 4,
    armRightShoulder: plan.lift.shoulderRot, armRightElbow: plan.lift.elbowRot,
    ease: "power2.inOut", onUpdate: applyPose,
  }, T.riseEnd);

  // 5. Wrist flip: half turn in the fist (playful overshoot).
  timeline.fromTo(propRot,
    { value: 0 },
    { value: plan.flipRot, duration: T.flip - T.lift, ease: "back.out(1.4)" },
    T.lift,
  );
  timeline.to(pose, {
    duration: (T.flip - T.lift) * 0.5, armRightShoulder: plan.lift.shoulderRot - 2.5,
    ease: "sine.out", yoyo: true, repeat: 1, onUpdate: applyPose,
  }, T.lift);

  // 6. Aim: fine-tune the head onto the stone.
  timeline.to(pose, {
    duration: T.aim - T.flip, torsoBend: 6,
    armRightShoulder: plan.aim.shoulderRot, armRightElbow: plan.aim.elbowRot,
    ease: "power2.inOut", onUpdate: applyPose,
  }, T.flip);
  timeline.to(propRot, {
    duration: T.aim - T.flip, value: plan.aimRot - 360, ease: "power2.inOut",
  }, T.flip);

  // 7. Checking: small observation drift.
  timeline.to(pose, {
    duration: 0.45, torsoBend: 7.2, armRightShoulder: plan.aim.shoulderRot + 1.6,
    ease: "sine.inOut", yoyo: true, repeat: 3, onUpdate: applyPose,
  }, T.aim);

  // 8. Carry back to the emergence point.
  timeline.to(pose, {
    duration: T.stowSwitch - T.putdownStart, torsoBend: 4,
    armRightShoulder: plan.reach.shoulderRot, armRightElbow: plan.reach.elbowRot,
    ease: "power2.inOut", onUpdate: applyPose,
  }, T.putdownStart);
  timeline.to(propRot, {
    duration: T.stowSwitch - T.putdownStart, value: -330, ease: "power2.inOut",
  }, T.putdownStart);

  // 9. Stow: release at the emergence (layer switch back to stash), the
  //    flashlight tilts back to its stow angle and sinks behind the table
  //    while the hand withdraws.
  timeline.fromTo(stowProxy,
    { x: emergence.x, y: emergence.y, rot: 30 },
    { x: stow.x, y: stow.y, rot: stow.rotation, duration: T.sinkEnd - T.stowSwitch, ease: "power2.in" },
    T.stowSwitch,
  );
  timeline.to(propRot, {
    duration: T.sinkEnd - T.stowSwitch, value: -390, ease: "power2.in",
  }, T.stowSwitch);
  timeline.to(pose, {
    duration: T.sinkEnd - T.stowSwitch, torsoBend: 2,
    ease: "power2.inOut", onUpdate: applyPose,
  }, T.stowSwitch);

  // 10. Settle back to waiting.
  timeline.to(pose, {
    duration: T.settleEnd - T.sinkEnd, torsoBend: 0.6,
    armRightShoulder: 0, armRightElbow: 0, ease: "power2.inOut", onUpdate: applyPose,
  }, T.sinkEnd);

  // Prop + layer + arm state machine — pure function of time, scrub/loop safe.
  let bound = false;
  const chainUpdate = () => {
    const t = timeline.time();
    // The right arm z-orders behind the table whenever the hand is below the
    // tablecloth's top edge (diving to grip, or sinking at stow time).
    const armBehind =
      (t >= T.edgeArrive + 0.15 && t < T.riseEnd - 0.08) ||
      (t >= T.sinkEnd - 0.28 && t < T.sinkEnd);
    setArmBehindTable(scene, "right", armBehind);

    const shouldHold = t >= T.grasp && t < T.stowSwitch;
    if (shouldHold && !bound) {
      // Grip in the dark: both hand and prop are behind the tablecloth here,
      // so the analytic-offset bind cannot pop visually.
      attachments.bind(
        "flashlight",
        "hand_right",
        gripOffsetForRotation(FLASHLIGHT_GRIP_ANCHOR, 0),
      );
      bound = true;
    } else if (!shouldHold && bound) {
      // Release at the emergence height — the sink tween takes over below.
      attachments.unbind("flashlight", "RESTING_ON_SURFACE");
      bound = false;
    }
    if (bound) {
      attachments.setBindingOffset(
        "flashlight",
        gripOffsetForRotation(FLASHLIGHT_GRIP_ANCHOR, propRot.value),
      );
      scene.setObjectTransform("flashlight", { rotation: propRot.value });
    } else if (t >= T.stowSwitch && t < T.sinkEnd) {
      scene.setObjectTransform("flashlight", {
        x: stowProxy.x, y: stowProxy.y, rotation: stowProxy.rot - 360,
      });
    } else {
      // Fully stowed (before the draw / after the sink / on loop wrap).
      scene.setObjectTransform("flashlight", {
        x: stow.x, y: stow.y, rotation: stow.rotation,
      });
    }
    // Layer: stash while stowed/emerging/sinking; held while in the fist.
    // (Set after bind/unbind — unbind itself drops the prop into "props".)
    scene.setObjectLayer("flashlight", shouldHold ? "held" : "stash");
    attachments.setPropState("flashlight", resolveChainPropState(t));
  };

  const directorUpdate = timeline.eventCallback("onUpdate") as (() => void) | undefined;
  timeline.eventCallback("onUpdate", () => {
    chainUpdate();
    if (directorUpdate) directorUpdate();
  });
}
