import type { Vec2 } from "../physics/shared/types";

const Y_BASE = 92.5;
const Y_TOP = 19.2;

/**
 * Normalized height where the spine stops accumulating curvature. Above this
 * line the head/shoulder block rotates rigidly with the neck, so the head
 * silhouette never curls, squashes or stretches with the pose: the body
 * bends, the head only follows. Body-mechanics contract: the head is the
 * identity anchor and must not take the pose's bend itself.
 */
export const NECK_WEIGHT_H = 0.6;
const NECK_SPINE_WEIGHT = Math.pow(NECK_WEIGHT_H, 1.3);

/**
 * How much of the torso bend the face tilt follows. Kept small on purpose:
 * the face may glance slightly toward the action, never deform with it.
 */
export const FACE_FOLLOW_FACTOR = 0.3;

// Original Flork body shape control points in absolute coordinates
// (exported so QA tests can sample the deformed silhouette, e.g. elbow-fold guards)
export const BODY_BASELINE = {
  p0: { x: 40.633664, y: 92.227724 },
  c1_1: { x: 40.633664, y: 92.227724 },
  c2_1: { x: 40.408425, y: 53.222156 },
  p1: { x: 47.316833, y: 36.356436 },

  c1_2: { x: 50.255573, y: 29.181993 },
  c2_2: { x: 57.205193, y: 22.521999 },
  p2: { x: 64.693072, y: 19.514852 },

  c1_3: { x: 73.293207, y: 16.06102 },
  c2_3: { x: 83.865205, y: 15.868617 },
  p3: { x: 92.495052, y: 19.247525 },

  c1_4: { x: 96.486509, y: 20.81033 },
  c2_4: { x: 99.296626, y: 24.318183 },
  p4: { x: 100.78218, y: 28.069308 },

  c1_5: { x: 101.96336, y: 31.051853 },
  c2_5: { x: 100.78218, y: 37.693069 },
  p5: { x: 100.78218, y: 37.693069 },

  p6: { x: 94.900993, y: 37.425745 },
  p7: { x: 97.574259, y: 93.029705 },
};

export interface BezierArmSolveResult {
  path: string;
  shoulder: Vec2;
  elbow: Vec2;
  wrist: Vec2;
  handTip: Vec2;
  controls: [Vec2, Vec2, Vec2, Vec2];
}

export interface BezierCurveDebugInfo {
  shoulder: Vec2;
  elbow: Vec2;
  wrist: Vec2;
  handTip: Vec2;
  controls: [Vec2, Vec2, Vec2, Vec2];
}

/**
 * Continuous quadratic spine deformation for Flork's body contour.
 * When bendDeg is 0, outputs the exact original hand-drawn path.
 * Curvature accumulates up to the neck (NECK_WEIGHT_H); the head block above
 * follows the neck rigidly, keeping the head outline shape-stable.
 */
export function deformTorsoPoint(pt: Vec2, bendDeg: number): Vec2 {
  if (Math.abs(bendDeg) < 1e-6) return { x: pt.x, y: pt.y };

  const h = Math.max(0.0, Math.min(1.0, (Y_BASE - pt.y) / (Y_BASE - Y_TOP)));
  const spine = h <= NECK_WEIGHT_H ? Math.pow(h, 1.3) : NECK_SPINE_WEIGHT;
  const angleRad = (bendDeg * Math.PI) / 180 * spine;

  const dyFromBase = Y_BASE - pt.y;
  const dx = Math.sin(angleRad) * dyFromBase;
  const dy = -(1.0 - Math.cos(angleRad)) * dyFromBase;

  return { x: pt.x + dx, y: pt.y + dy };
}

/**
 * Deforms the entire closed SVG body path of Flork with continuous curvature.
 */
export function deformTorsoPath(bendDeg: number): string {
  const d = (p: Vec2) => deformTorsoPoint(p, bendDeg);

  const p0 = d(BODY_BASELINE.p0);
  const c1_1 = d(BODY_BASELINE.c1_1);
  const c2_1 = d(BODY_BASELINE.c2_1);
  const p1 = d(BODY_BASELINE.p1);

  const c1_2 = d(BODY_BASELINE.c1_2);
  const c2_2 = d(BODY_BASELINE.c2_2);
  const p2 = d(BODY_BASELINE.p2);

  const c1_3 = d(BODY_BASELINE.c1_3);
  const c2_3 = d(BODY_BASELINE.c2_3);
  const p3 = d(BODY_BASELINE.p3);

  const c1_4 = d(BODY_BASELINE.c1_4);
  const c2_4 = d(BODY_BASELINE.c2_4);
  const p4 = d(BODY_BASELINE.p4);

  const c1_5 = d(BODY_BASELINE.c1_5);
  const c2_5 = d(BODY_BASELINE.c2_5);
  const p5 = d(BODY_BASELINE.p5);

  const p6 = d(BODY_BASELINE.p6);
  const p7 = d(BODY_BASELINE.p7);

  const f = (n: number) => n.toFixed(4);

  return (
    `M ${f(p0.x)} ${f(p0.y)} ` +
    `C ${f(c1_1.x)} ${f(c1_1.y)}, ${f(c2_1.x)} ${f(c2_1.y)}, ${f(p1.x)} ${f(p1.y)} ` +
    `C ${f(c1_2.x)} ${f(c1_2.y)}, ${f(c2_2.x)} ${f(c2_2.y)}, ${f(p2.x)} ${f(p2.y)} ` +
    `C ${f(c1_3.x)} ${f(c1_3.y)}, ${f(c2_3.x)} ${f(c2_3.y)}, ${f(p3.x)} ${f(p3.y)} ` +
    `C ${f(c1_4.x)} ${f(c1_4.y)}, ${f(c2_4.x)} ${f(c2_4.y)}, ${f(p4.x)} ${f(p4.y)} ` +
    `C ${f(c1_5.x)} ${f(c1_5.y)}, ${f(c2_5.x)} ${f(c2_5.y)}, ${f(p5.x)} ${f(p5.y)} ` +
    `L ${f(p6.x)} ${f(p6.y)} ` +
    `L ${f(p7.x)} ${f(p7.y)} Z`
  );
}

/**
 * Computes face displacement and tilt when torso bends. The face rides the
 * rigid head block for position but tilts only by FACE_FOLLOW_FACTOR so the
 * head reads as stable while the body carries the motion.
 */
export function deformFaceTransform(bendDeg: number): { x: number; y: number; rotation: number } {
  const restCenter: Vec2 = { x: 80.4, y: 34.3 };
  const deformed = deformTorsoPoint(restCenter, bendDeg);
  return {
    x: deformed.x - restCenter.x,
    y: deformed.y - restCenter.y,
    rotation: bendDeg * FACE_FOLLOW_FACTOR,
  };
}

/**
 * Solves a continuous C1-smooth composite cubic Bézier arm path.
 * In rest pose (rotations = 0), returns the exact straight arm from the original drawing.
 * When articulated, preserves smooth tangent continuity at the elbow with zero kinks.
 */
export function solveBezierArm(
  shoulderRest: Vec2,
  shoulderRotDeg: number,
  elbowRotDeg: number,
  side: "left" | "right",
  torsoBendDeg = 0,
): BezierArmSolveResult {
  // 1. Deform shoulder origin with torso curvature
  const S = deformTorsoPoint(shoulderRest, torsoBendDeg);

  // Arm geometry in rest pose
  const isRight = side === "right";
  const restAngle = isRight
    ? Math.atan2(72.178219 - 45.712873, 110.67327 - 96.237626) // ~61.4 deg
    : Math.atan2(76.188119 - 44.643565, 28.336635 - 43.841586); // ~116.2 deg

  const L1 = isRight ? 15.073 : 17.575;
  const L2 = isRight ? 15.073 : 17.575;

  // 2. Compute upper arm orientation and elbow position
  const theta1 = restAngle + (shoulderRotDeg * Math.PI) / 180;
  const u1: Vec2 = { x: Math.cos(theta1), y: Math.sin(theta1) };
  const E: Vec2 = { x: S.x + u1.x * L1, y: S.y + u1.y * L1 };

  // 3. Compute forearm orientation and wrist position
  const theta2 = theta1 + (elbowRotDeg * Math.PI) / 180;
  const u2: Vec2 = { x: Math.cos(theta2), y: Math.sin(theta2) };
  const W: Vec2 = { x: E.x + u2.x * L2, y: E.y + u2.y * L2 };

  // 4. Compute C1 tangent at elbow (normalized average of u1 and u2)
  const tERaw: Vec2 = { x: u1.x + u2.x, y: u1.y + u2.y };
  const tELen = Math.hypot(tERaw.x, tERaw.y);
  const tE: Vec2 = tELen > 1e-6 ? { x: tERaw.x / tELen, y: tERaw.y / tELen } : { ...u1 };

  // 5. Control points for C1 continuity
  const CS: Vec2 = { x: S.x + u1.x * (L1 / 3.0), y: S.y + u1.y * (L1 / 3.0) };
  const CE1: Vec2 = { x: E.x - tE.x * (L1 / 3.0), y: E.y - tE.y * (L1 / 3.0) };
  const CE2: Vec2 = { x: E.x + tE.x * (L2 / 3.0), y: E.y + tE.y * (L2 / 3.0) };
  const CW: Vec2 = { x: W.x - u2.x * (L2 / 3.0), y: W.y - u2.y * (L2 / 3.0) };

  // 6. Fingers and hand tip
  const handVector: Vec2 = isRight
    ? { x: 2.13861, y: 4.0099 }
    : { x: -0.53465, y: 6.41584 };
  const handAngle = theta2 - restAngle;
  const cosH = Math.cos(handAngle);
  const sinH = Math.sin(handAngle);
  const rotatedHandTip: Vec2 = {
    x: handVector.x * cosH - handVector.y * sinH,
    y: handVector.x * sinH + handVector.y * cosH,
  };
  const handTip: Vec2 = { x: W.x + rotatedHandTip.x, y: W.y + rotatedHandTip.y };
  const rotDelta = (dx: number, dy: number) => {
    const rx = dx * cosH - dy * sinH;
    const ry = dx * sinH + dy * cosH;
    return `${rx.toFixed(3)},${ry.toFixed(3)}`;
  };

  const fingerPath = isRight
    ? `${rotDelta(-1.06931, 5.613863)} ${rotDelta(0.53466, -5.079209)} ${rotDelta(2.67326, 3.475246)} ${rotDelta(-2.94059, -3.742573)} ${rotDelta(5.34653, 0.534654)} ${rotDelta(-4.54455, -1.069308)}`
    : `${rotDelta(2.138614, 6.148518)} ${rotDelta(-2.673268, -6.148518)} ${rotDelta(0, 6.415842)} ${rotDelta(0, -5.346533)} ${rotDelta(-3.475248, 2.138614)} ${rotDelta(3.475248, -2.138614)}`;
  const f = (n: number) => n.toFixed(3);
  const path =
    `M ${f(S.x)} ${f(S.y)} ` +
    `C ${f(CS.x)} ${f(CS.y)}, ${f(CE1.x)} ${f(CE1.y)}, ${f(E.x)} ${f(E.y)} ` +
    `C ${f(CE2.x)} ${f(CE2.y)}, ${f(CW.x)} ${f(CW.y)}, ${f(W.x)} ${f(W.y)} ` +
    `l ${fingerPath}`;

  return {
    path,
    shoulder: S,
    elbow: E,
    wrist: W,
    handTip,
    controls: [CS, CE1, CE2, CW],
  };
}
