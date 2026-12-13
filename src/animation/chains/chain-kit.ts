import { solveBezierArm } from "../curve-deformation";
import type { CurvePose } from "../character-rig";
import type { Vec2 } from "../../physics/shared/types";

/**
 * Shared kit for all continuous action chains (Phase 3.1/3.1B).
 * Reach / pickup / hold / moveHeldProp / putdown are composed from these
 * primitives plus the per-chain pure phase functions — see
 * docs/animation/CHAIN_INTERFACE.md for the contract.
 */

/** Waiting pose — matches the confirmed waiting_idle static state. */
export const WAIT_POSE: CurvePose = {
  torsoBend: 0.6,
  armRightShoulder: 0,
  armRightElbow: 0,
  armLeftShoulder: -16,
  armLeftElbow: -100,
};

export const SHOULDER_REST = {
  right: { x: 96.237626, y: 45.712873 },
  left: { x: 43.841586, y: 44.643565 },
} as const;

/** Arm segment constants mirroring curve-deformation.solveBezierArm. */
const ARM_GEO = {
  right: {
    restAngle: Math.atan2(72.178219 - 45.712873, 110.67327 - 96.237626),
    length: 15.073,
    hand: { x: 2.13861, y: 4.0099 },
  },
  left: {
    restAngle: Math.atan2(76.188119 - 44.643565, 28.336635 - 43.841586),
    length: 17.575,
    hand: { x: -0.53465, y: 6.41584 },
  },
} as const;

export function deformShoulder(side: "left" | "right", bendDeg: number): Vec2 {
  const s = SHOULDER_REST[side];
  if (Math.abs(bendDeg) < 1e-6) return { ...s };
  const spine = Math.pow(0.6, 1.3); // NECK_WEIGHT_H rigid carry for shoulder height
  const rad = (bendDeg * Math.PI) / 180;
  const dyFromBase = 92.5 - s.y;
  return {
    x: s.x + Math.sin(rad * spine) * dyFromBase,
    y: s.y - (1 - Math.cos(rad * spine)) * dyFromBase,
  };
}

/**
 * Fast forward-kinematics hand-tip lookup (no path string building) used by
 * the inverse-FK grid search. Mirrors solveBezierArm exactly — the final
 * chosen pose is re-solved through solveBezierArm so both paths agree.
 */
export function fkHandTip(
  bendDeg: number,
  side: "left" | "right",
  shoulderRotDeg: number,
  elbowRotDeg: number,
): Vec2 {
  const geo = ARM_GEO[side];
  const s = deformShoulder(side, bendDeg);
  const rad = Math.PI / 180;
  const theta1 = geo.restAngle + shoulderRotDeg * rad;
  const theta2 = theta1 + elbowRotDeg * rad;
  const ex = s.x + geo.length * Math.cos(theta1);
  const ey = s.y + geo.length * Math.sin(theta1);
  const wx = ex + geo.length * Math.cos(theta2);
  const wy = ey + geo.length * Math.sin(theta2);
  const handAngle = theta2 - geo.restAngle;
  const cos = Math.cos(handAngle);
  const sin = Math.sin(handAngle);
  return {
    x: wx + geo.hand.x * cos - geo.hand.y * sin,
    y: wy + geo.hand.x * sin + geo.hand.y * cos,
  };
}

export interface ArmSolution {
  shoulderRot: number;
  elbowRot: number;
  shoulder: Vec2;
  elbow: Vec2;
  wrist: Vec2;
  handTip: Vec2;
}

/**
 * Inverse-FK helper: find the natural (shoulder, elbow) pair whose rendered
 * hand tip lands on `target`. The grid search runs on fkHandTip (fast, no
 * string building); the final pose is re-solved through solveBezierArm so the
 * planner and the renderer share one math path for the delivered solution.
 * The elbow fold sign is constrained to the arm's natural side by the search
 * range (no reverse hinge is expressible), and smaller folds are preferred so
 * reaches stay near-straight when possible. Reach is clamped to a comfortable
 * working envelope.
 */
export function solveArmForHandTarget(
  bendDeg: number,
  side: "left" | "right",
  target: Vec2,
  opts?: { minReach?: number; maxReach?: number },
): ArmSolution {
  const minReach = opts?.minReach ?? 12;
  const maxReach = opts?.maxReach ?? 31;
  const shoulder = deformShoulder(side, bendDeg);
  const dx = target.x - shoulder.x;
  const dy = target.y - shoulder.y;
  const dist = Math.hypot(dx, dy);
  const clamped = Math.max(minReach, Math.min(maxReach, dist));
  const goal: Vec2 =
    dist > 1e-6
      ? { x: shoulder.x + (dx / dist) * clamped, y: shoulder.y + (dy / dist) * clamped }
      : { x: shoulder.x + clamped, y: shoulder.y };

  const [shMin, shMax] = side === "right" ? [-130, 60] : [-60, 130];
  const elbowSign = side === "right" ? 1 : -1;
  let bestSh = 0;
  let bestElAbs = 0;
  let bestScore = Infinity;

  const consider = (sh: number, elAbs: number) => {
    const tip = fkHandTip(bendDeg, side, sh, elbowSign * elAbs);
    const d = Math.hypot(tip.x - goal.x, tip.y - goal.y);
    // Distance dominates; the tiny fold term only breaks near-ties.
    const score = d + 0.002 * elAbs;
    if (score < bestScore) {
      bestScore = score;
      bestSh = sh;
      bestElAbs = elAbs;
    }
  };

  for (let sh = shMin; sh <= shMax; sh += 0.5) {
    for (let el = 0; el <= 150; el += 1) consider(sh, el);
  }

  // Local refinement around the coarse best for sub-pixel hand placement.
  for (let sh = bestSh - 1; sh <= bestSh + 1; sh += 0.1) {
    for (let elAbs = Math.max(0, bestElAbs - 2); elAbs <= bestElAbs + 2; elAbs += 0.25) {
      consider(sh, elAbs);
    }
  }

  const solved = solveBezierArm(SHOULDER_REST[side], bestSh, elbowSign * bestElAbs, side, bendDeg);
  return {
    shoulderRot: bestSh,
    elbowRot: elbowSign * bestElAbs,
    shoulder: solved.shoulder,
    elbow: solved.elbow,
    wrist: solved.wrist,
    handTip: solved.handTip,
  };
}

/**
 * Offset that keeps a prop's grip anchor exactly in the hand while the prop
 * is rotated by `rotDeg` in the fist (prop center = hand − R(θ)·anchor).
 */
export function gripOffsetForRotation(anchor: Vec2, rotDeg: number): Vec2 {
  const rad = (rotDeg * Math.PI) / 180;
  const cos = Math.cos(rad);
  const sin = Math.sin(rad);
  return {
    x: -(anchor.x * cos - anchor.y * sin),
    y: -(anchor.x * sin + anchor.y * cos),
  };
}

/** Convenience: world offset of a prop-local point after the prop rotates. */
export function rotateOffset(offset: Vec2, rotDeg: number): Vec2 {
  const rad = (rotDeg * Math.PI) / 180;
  const cos = Math.cos(rad);
  const sin = Math.sin(rad);
  return {
    x: offset.x * cos - offset.y * sin,
    y: offset.x * sin + offset.y * cos,
  };
}
