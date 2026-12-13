import { describe, expect, it } from "vitest";
import { CharacterRig, REST_CURVE_POSE, type CurvePose } from "../../src/animation/character-rig";

describe("CharacterRig curve pose serialization", () => {
  it("copies only pose scalars from a GSAP target with a cyclic cache", () => {
    const setAttribute = () => undefined;
    const rig = Object.assign(Object.create(CharacterRig.prototype), {
      currentPose: { ...REST_CURVE_POSE },
      elements: {
        bodyShapePath: null,
        faceGroup: null,
        armRightCurvePath: null,
        armLeftCurvePath: null,
        rightHandAttachment: { setAttribute },
        leftHandAttachment: { setAttribute },
        bezierHandlesOverlay: null,
      },
    }) as CharacterRig;

    const target = { ...REST_CURVE_POSE, armRightElbow: 42 } as CurvePose & { _gsap?: { target: unknown } };
    target._gsap = { target };

    rig.applyCurvePose(target);

    expect(rig.getCurvePose()).toEqual({ ...REST_CURVE_POSE, armRightElbow: 42 });
    expect(JSON.stringify(rig.getCurvePose())).toContain('"armRightElbow":42');
  });
});
