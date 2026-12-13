import { describe, expect, it } from "vitest";
import {
  BODY_BASELINE,
  deformFaceTransform,
  deformTorsoPath,
  deformTorsoPoint,
  NECK_WEIGHT_H,
  solveBezierArm,
} from "../../src/animation/curve-deformation";
import { BOSS_STATES } from "../../src/animation/boss-states/boss-states";
import { REST_CURVE_POSE } from "../../src/animation/character-rig";

describe("Curve Deformation & Continuous Bezier Solver", () => {
  it("preserves exact rest pose path when torso bend is 0", () => {
    const baselineD = deformTorsoPath(0);
    expect(baselineD).toContain("M 40.6337 92.2277");
    expect(baselineD).toContain("C 40.6337 92.2277, 40.4084 53.2222, 47.3168 36.3564");
    expect(baselineD).toContain("Z");
  });

  it("anchors torso base at hips while the head follows the spine only rigidly", () => {
    const hipPoint = { x: 40.633664, y: 92.227724 };
    const headTop = { x: 92.495052, y: 19.247525 };

    // At +10 deg body lean:
    const deformedHip = deformTorsoPoint(hipPoint, 10);
    const deformedHead = deformTorsoPoint(headTop, 10);

    // Hips remain grounded (displacement < 0.01)
    expect(Math.abs(deformedHip.x - hipPoint.x)).toBeLessThan(0.01);
    expect(Math.abs(deformedHip.y - hipPoint.y)).toBeLessThan(0.01);

    // Head still travels with the body (rigid neck carry), but the head block
    // itself no longer curls: travel stays modest (<= 8 units at 10 deg).
    const headTravel = deformedHead.x - headTop.x;
    expect(headTravel).toBeGreaterThan(4.0);
    expect(headTravel).toBeLessThan(8.0);
  });

  it("keeps the head outline shape-stable while the spine bends", () => {
    // Two landmark pairs spanning the head block (above the neck weight line).
    const crown = { x: 92.495052, y: 19.247525 };
    const jawLeft = { x: 47.316833, y: 36.356436 };
    const midHead = { x: 83.865205, y: 15.868617 };

    for (const bend of [4, 8, 12]) {
      const restSpan = Math.hypot(crown.x - jawLeft.x, crown.y - jawLeft.y);
      const bentSpan = (() => {
        const a = deformTorsoPoint(crown, bend);
        const b = deformTorsoPoint(jawLeft, bend);
        return Math.hypot(a.x - b.x, a.y - b.y);
      })();

      // Head block is carried at ONE spine angle (no differential curl inside
      // the head). The shared shear model leaves a small residual span drift;
      // it must stay imperceptible (< 4% even at the strongest pose bend).
      expect(Math.abs(bentSpan - restSpan) / restSpan).toBeLessThan(0.04);

      // The crown-to-midhead contour stays similarly undistorted.
      const restTop = Math.hypot(crown.x - midHead.x, crown.y - midHead.y);
      const a = deformTorsoPoint(crown, bend);
      const b = deformTorsoPoint(midHead, bend);
      expect(Math.abs(Math.hypot(a.x - b.x, a.y - b.y) - restTop) / restTop).toBeLessThan(0.04);
    }

    // Everything above the neck line shares one spine weight (rigid block).
    expect(NECK_WEIGHT_H).toBeGreaterThan(0.5);
    expect(NECK_WEIGHT_H).toBeLessThan(0.75);
  });

  it("counter-leans upper body during backward lean while base remains grounded", () => {
    const hipPoint = { x: 40.633664, y: 92.227724 };
    const headTop = { x: 92.495052, y: 19.247525 };

    const deformedHip = deformTorsoPoint(hipPoint, -5);
    const deformedHead = deformTorsoPoint(headTop, -5);

    expect(Math.abs(deformedHip.x - hipPoint.x)).toBeLessThan(0.01);
    // Rigid neck carry: noticeable but bounded counter-shift.
    expect(deformedHead.x - headTop.x).toBeLessThan(-2.5);
    expect(deformedHead.x - headTop.x).toBeGreaterThan(-5.0);
  });

  it("ensures C1 tangent continuity at the elbow joint during arm articulation", () => {
    const shoulder = { x: 96.24, y: 45.71 };

    // Articulated pose: shoulder -7 deg, elbow +108 deg
    const result = solveBezierArm(shoulder, -7, 108, "right", 4.2);

    const [, CE1, CE2] = result.controls;
    const E = result.elbow;

    // Vector entering E: E - CE1
    const vIn = { x: E.x - CE1.x, y: E.y - CE1.y };
    const lenIn = Math.hypot(vIn.x, vIn.y);
    const uIn = { x: vIn.x / lenIn, y: vIn.y / lenIn };

    // Vector leaving E: CE2 - E
    const vOut = { x: CE2.x - E.x, y: CE2.y - E.y };
    const lenOut = Math.hypot(vOut.x, vOut.y);
    const uOut = { x: vOut.x / lenOut, y: vOut.y / lenOut };

    // Dot product must be 1.0 (exact collinearity / zero angle difference)
    const dotProduct = uIn.x * uOut.x + uIn.y * uOut.y;
    expect(dotProduct).toBeCloseTo(1.0, 4);

    // Path must be continuous with no NaN/Infinity
    expect(result.path).not.toContain("NaN");
    expect(result.path).not.toContain("Infinity");
  });

  it("maintains collinearity at rest pose (0 deg) for arms", () => {
    const shoulder = { x: 96.24, y: 45.71 };
    const result = solveBezierArm(shoulder, 0, 0, "right", 0);

    const [CS, CE1, CE2, CW] = result.controls;
    const { shoulder: S, wrist: W } = result;

    // Overall slope from S to W
    const slope = (W.y - S.y) / (W.x - S.x);

    // Control points must all share the same slope within tolerance
    expect((CS.y - S.y) / (CS.x - S.x)).toBeCloseTo(slope, 3);
    expect((CE1.y - S.y) / (CE1.x - S.x)).toBeCloseTo(slope, 3);
    expect((CE2.y - S.y) / (CE2.x - S.x)).toBeCloseTo(slope, 3);
    expect((CW.y - S.y) / (CW.x - S.x)).toBeCloseTo(slope, 3);
  });

  it("deforms face position and rotation alongside torso bend", () => {
    const restFace = deformFaceTransform(0);
    expect(restFace.x).toBeCloseTo(0, 4);
    expect(restFace.y).toBeCloseTo(0, 4);
    expect(restFace.rotation).toBeCloseTo(0, 4);

    const bentFace = deformFaceTransform(6);
    expect(bentFace.x).toBeGreaterThan(0);
    // Face only lightly follows the body bend (FACE_FOLLOW_FACTOR = 0.3).
    expect(bentFace.rotation).toBeCloseTo(1.8, 1);
  });
});

describe("Boss State Elbow Ergonomics Guard", () => {
  // Sample the hand-drawn body contour (left: hip→head, right: head→hip),
  // deformed with the same bend, to test whether an elbow sits outside it.
  const sampleCubic = (
    p0: { x: number; y: number }, c1: { x: number; y: number },
    c2: { x: number; y: number }, p1: { x: number; y: number }, bend: number,
  ): Array<{ x: number; y: number }> => {
    const pts = [];
    for (let i = 0; i <= 24; i++) {
      const t = i / 24;
      const mt = 1 - t;
      const raw = {
        x: mt ** 3 * p0.x + 3 * mt ** 2 * t * c1.x + 3 * mt * t ** 2 * c2.x + t ** 3 * p1.x,
        y: mt ** 3 * p0.y + 3 * mt ** 2 * t * c1.y + 3 * mt * t ** 2 * c2.y + t ** 3 * p1.y,
      };
      pts.push(deformTorsoPoint(raw, bend));
    }
    return pts;
  };

  const contourEdgeXAt = (y: number, bend: number, side: "left" | "right"): number => {
    const B = BODY_BASELINE;
    const samples = [
      ...sampleCubic(B.p0, B.c1_1, B.c2_1, B.p1, bend),
      ...sampleCubic(B.p1, B.c1_2, B.c2_2, B.p2, bend),
      ...(side === "right" ? [
        ...sampleCubic(B.p3, B.c1_4, B.c2_4, B.p4, bend),
        ...sampleCubic(B.p4, B.c1_5, B.c2_5, B.p5, bend),
        ...sampleCubic(B.p6, B.p6, B.p7, B.p7, bend),
      ] : []),
    ].filter((p) => Math.abs(p.y - y) <= 4);
    if (samples.length === 0) return side === "left" ? -Infinity : Infinity;
    return side === "left"
      ? Math.min(...samples.map((p) => p.x))
      : Math.max(...samples.map((p) => p.x));
  };

  const SHOULDER = {
    right: { x: 96.237626, y: 45.712873 },
    left: { x: 43.841586, y: 44.643565 },
  } as const;

  for (const state of BOSS_STATES) {
    it(`${state.id}: elbows fold on the natural side or hang outside the silhouette`, () => {
      const bend = state.pose.torsoBend;
      for (const side of ["left", "right"] as const) {
        const shoulderRot = side === "left" ? state.pose.armLeftShoulder : state.pose.armRightShoulder;
        const elbowRot = side === "left" ? state.pose.armLeftElbow : state.pose.armRightElbow;

        const solved = solveBezierArm(SHOULDER[side], shoulderRot, elbowRot, side, bend);
        const interiorAngle = Math.abs(elbowRot);
        const naturalSign = side === "right" ? elbowRot >= 0 : elbowRot <= 0;

        // A fold is ergonomic when it bends toward the body (natural side)
        // with a believable range, OR when the arm is raised so the elbow
        // apex hangs outside the body silhouette (celebration/chin-rest).
        const outsideSilhouette = side === "left"
          ? solved.elbow.x < contourEdgeXAt(solved.elbow.y, bend, "left") - 0.5
          : solved.elbow.x > contourEdgeXAt(solved.elbow.y, bend, "right") + 0.5;

        expect(naturalSign || outsideSilhouette).toBe(true);
        expect(interiorAngle).toBeLessThanOrEqual(150);
      }
    });
  }

  it("rest pose keeps both arms straight on the natural side", () => {
    expect(REST_CURVE_POSE.armLeftElbow).toBe(0);
    expect(REST_CURVE_POSE.armRightElbow).toBe(0);
  });
});
