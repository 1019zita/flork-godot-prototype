import { gsap } from "gsap";
import type { CharacterJointId, CharacterRig } from "./character-rig";

const CONTROLLED_JOINTS: CharacterJointId[] = [
  "animation",
  "body",
  "arm_left",
  "arm_right",
  "arm_left_upper",
  "arm_left_forearm",
  "arm_left_hand",
  "arm_right_upper",
  "arm_right_forearm",
  "arm_right_hand",
  "leg_left",
  "leg_right",
];

export class JointController {
  private readonly elements: SVGGElement[];

  constructor(private readonly rig: CharacterRig) {
    this.elements = CONTROLLED_JOINTS.map((id) => rig.getJointElement(id));
  }

  set(joint: CharacterJointId, vars: gsap.TweenVars): void {
    gsap.set(this.rig.getJointElement(joint), vars);
  }

  tween(
    timeline: gsap.core.Timeline,
    joint: CharacterJointId,
    vars: gsap.TweenVars,
    position?: gsap.Position,
  ): void {
    timeline.to(this.rig.getJointElement(joint), vars, position);
  }

  kill(): void {
    gsap.killTweensOf(this.elements);
  }

  reset(): void {
    this.kill();
    gsap.set(this.elements, { clearProps: "transform,transformOrigin" });
  }
}
