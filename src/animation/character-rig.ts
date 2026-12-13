import {
  deformFaceTransform,
  deformTorsoPath,
  solveBezierArm,
  type BezierArmSolveResult,
} from "./curve-deformation";

const REQUIRED_IDS = {
  svg: "flork__rig",
  animation: "flork__animation",
  body: "flork__body__animation",
  armLeft: "flork__arm_left__animation",
  armRight: "flork__arm_right__animation",
  armLeftUpper: "flork__arm_left__upper",
  armLeftForearm: "flork__arm_left__forearm",
  armLeftHand: "flork__arm_left__hand",
  armRightUpper: "flork__arm_right__upper",
  armRightForearm: "flork__arm_right__forearm",
  armRightHand: "flork__arm_right__hand",
  legLeft: "flork__leg_left__animation",
  legRight: "flork__leg_right__animation",
  rightHandAttachment: "flork__hand_attachment_right",
  leftHandAttachment: "flork__hand_attachment_left",
} as const;

export type CharacterJointId =
  | "animation"
  | "body"
  | "arm_left"
  | "arm_right"
  | "arm_left_upper"
  | "arm_left_forearm"
  | "arm_left_hand"
  | "arm_right_upper"
  | "arm_right_forearm"
  | "arm_right_hand"
  | "leg_left"
  | "leg_right";

export type HandAttachmentId = "hand_left" | "hand_right";

export interface CurvePose {
  torsoBend: number;
  armRightShoulder: number;
  armRightElbow: number;
  armLeftShoulder: number;
  armLeftElbow: number;
}

export const REST_CURVE_POSE: CurvePose = {
  torsoBend: 0,
  armRightShoulder: 0,
  armRightElbow: 0,
  armLeftShoulder: 0,
  armLeftElbow: 0,
};

export interface CharacterRigElements {
  svg: SVGSVGElement;
  animation: SVGGElement;
  body: SVGGElement;
  armLeft: SVGGElement;
  armRight: SVGGElement;
  armLeftUpper: SVGGElement;
  armLeftForearm: SVGGElement;
  armLeftHand: SVGGElement;
  armRightUpper: SVGGElement;
  armRightForearm: SVGGElement;
  armRightHand: SVGGElement;
  legLeft: SVGGElement;
  legRight: SVGGElement;
  rightHandAttachment: SVGGraphicsElement;
  leftHandAttachment: SVGGraphicsElement;
  bodyShapePath: SVGPathElement | null;
  faceGroup: SVGGElement | null;
  armRightCurvePath: SVGPathElement | null;
  armLeftCurvePath: SVGPathElement | null;
  bezierHandlesOverlay: SVGGElement | null;
}

export class CharacterRig {
  readonly elements: CharacterRigElements;
  private currentPose: CurvePose = { ...REST_CURVE_POSE };

  constructor(host: HTMLElement) {
    this.elements = {
      svg: this.require<SVGSVGElement>(host, REQUIRED_IDS.svg),
      animation: this.require<SVGGElement>(host, REQUIRED_IDS.animation),
      body: this.require<SVGGElement>(host, REQUIRED_IDS.body),
      armLeft: this.require<SVGGElement>(host, REQUIRED_IDS.armLeft),
      armRight: this.require<SVGGElement>(host, REQUIRED_IDS.armRight),
      armLeftUpper: this.require<SVGGElement>(host, REQUIRED_IDS.armLeftUpper),
      armLeftForearm: this.require<SVGGElement>(host, REQUIRED_IDS.armLeftForearm),
      armLeftHand: this.require<SVGGElement>(host, REQUIRED_IDS.armLeftHand),
      armRightUpper: this.require<SVGGElement>(host, REQUIRED_IDS.armRightUpper),
      armRightForearm: this.require<SVGGElement>(host, REQUIRED_IDS.armRightForearm),
      armRightHand: this.require<SVGGElement>(host, REQUIRED_IDS.armRightHand),
      legLeft: this.require<SVGGElement>(host, REQUIRED_IDS.legLeft),
      legRight: this.require<SVGGElement>(host, REQUIRED_IDS.legRight),
      rightHandAttachment: this.require<SVGGraphicsElement>(
        host,
        REQUIRED_IDS.rightHandAttachment,
      ),
      leftHandAttachment: this.require<SVGGraphicsElement>(host, REQUIRED_IDS.leftHandAttachment),
      bodyShapePath: host.querySelector<SVGPathElement>("#flork__body_shape"),
      faceGroup: host.querySelector<SVGGElement>("#flork__face"),
      armRightCurvePath: host.querySelector<SVGPathElement>("#flork__arm_right__curve_path"),
      armLeftCurvePath: host.querySelector<SVGPathElement>("#flork__arm_left__curve_path"),
      bezierHandlesOverlay: host.querySelector<SVGGElement>("#flork__bezier_handles_overlay"),
    };
  }

  getSvgElement(): SVGSVGElement {
    return this.elements.svg;
  }

  getJointElement(id: CharacterJointId): SVGGElement {
    switch (id) {
      case "animation":
        return this.elements.animation;
      case "body":
        return this.elements.body;
      case "arm_left":
        return this.elements.armLeft;
      case "arm_right":
        return this.elements.armRight;
      case "arm_left_upper":
        return this.elements.armLeftUpper;
      case "arm_left_forearm":
        return this.elements.armLeftForearm;
      case "arm_left_hand":
        return this.elements.armLeftHand;
      case "arm_right_upper":
        return this.elements.armRightUpper;
      case "arm_right_forearm":
        return this.elements.armRightForearm;
      case "arm_right_hand":
        return this.elements.armRightHand;
      case "leg_left":
        return this.elements.legLeft;
      case "leg_right":
        return this.elements.legRight;
    }
  }

  getAttachmentElement(id: HandAttachmentId): SVGGraphicsElement {
    return id === "hand_right"
      ? this.elements.rightHandAttachment
      : this.elements.leftHandAttachment;
  }

  getCurvePose(): CurvePose {
    const pose = this.currentPose;
    return {
      torsoBend: pose.torsoBend,
      armRightShoulder: pose.armRightShoulder,
      armRightElbow: pose.armRightElbow,
      armLeftShoulder: pose.armLeftShoulder,
      armLeftElbow: pose.armLeftElbow,
    };
  }

  applyCurvePose(pose: Partial<CurvePose>): void {
    this.currentPose.torsoBend = pose.torsoBend ?? this.currentPose.torsoBend;
    this.currentPose.armRightShoulder = pose.armRightShoulder ?? this.currentPose.armRightShoulder;
    this.currentPose.armRightElbow = pose.armRightElbow ?? this.currentPose.armRightElbow;
    this.currentPose.armLeftShoulder = pose.armLeftShoulder ?? this.currentPose.armLeftShoulder;
    this.currentPose.armLeftElbow = pose.armLeftElbow ?? this.currentPose.armLeftElbow;


    // 1. Deform torso closed path
    if (this.elements.bodyShapePath) {
      const pathD = deformTorsoPath(this.currentPose.torsoBend);
      this.elements.bodyShapePath.setAttribute("d", pathD);
    }

    // 2. Deform face position & tilt
    if (this.elements.faceGroup) {
      const face = deformFaceTransform(this.currentPose.torsoBend);
      this.elements.faceGroup.setAttribute(
        "transform",
        `translate(${face.x.toFixed(3)} ${face.y.toFixed(3)}) rotate(${face.rotation.toFixed(2)} 80.4 34.3)`,
      );
    }

    // 3. Solve and apply right arm curve
    const shoulderRight = { x: 96.237626, y: 45.712873 };
    const rightArm = solveBezierArm(
      shoulderRight,
      this.currentPose.armRightShoulder,
      this.currentPose.armRightElbow,
      "right",
      this.currentPose.torsoBend,
    );

    if (this.elements.armRightCurvePath) {
      this.elements.armRightCurvePath.setAttribute("d", rightArm.path);
    }
    this.elements.rightHandAttachment.setAttribute(
      "transform",
      `translate(${rightArm.handTip.x.toFixed(3)} ${rightArm.handTip.y.toFixed(3)})`,
    );

    // 4. Solve and apply left arm curve
    const shoulderLeft = { x: 43.841586, y: 44.643565 };
    const leftArm = solveBezierArm(
      shoulderLeft,
      this.currentPose.armLeftShoulder,
      this.currentPose.armLeftElbow,
      "left",
      this.currentPose.torsoBend,
    );

    if (this.elements.armLeftCurvePath) {
      this.elements.armLeftCurvePath.setAttribute("d", leftArm.path);
    }
    this.elements.leftHandAttachment.setAttribute(
      "transform",
      `translate(${leftArm.handTip.x.toFixed(3)} ${leftArm.handTip.y.toFixed(3)})`,
    );

    // 5. Update debug handles overlay if visible
    this.updateBezierHandlesOverlay(rightArm, leftArm);
  }

  resetCurvePose(): void {
    this.applyCurvePose(REST_CURVE_POSE);
  }

  private updateBezierHandlesOverlay(
    rightArm: BezierArmSolveResult,
    leftArm: BezierArmSolveResult,
  ): void {
    const overlay = this.elements.bezierHandlesOverlay;
    if (!overlay) return;

    overlay.replaceChildren();

    // Render Bezier control handles for right arm
    const createHandle = (p1: { x: number; y: number }, p2: { x: number; y: number }) => {
      const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
      line.setAttribute("class", "bezier-handle-line");
      line.setAttribute("x1", String(p1.x));
      line.setAttribute("y1", String(p1.y));
      line.setAttribute("x2", String(p2.x));
      line.setAttribute("y2", String(p2.y));

      const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      circle.setAttribute("class", "bezier-control-point");
      circle.setAttribute("cx", String(p2.x));
      circle.setAttribute("cy", String(p2.y));
      circle.setAttribute("r", "1.2");

      overlay.append(line, circle);
    };

    createHandle(rightArm.shoulder, rightArm.controls[0]);
    createHandle(rightArm.elbow, rightArm.controls[1]);
    createHandle(rightArm.elbow, rightArm.controls[2]);
    createHandle(rightArm.wrist, rightArm.controls[3]);

    createHandle(leftArm.shoulder, leftArm.controls[0]);
    createHandle(leftArm.elbow, leftArm.controls[1]);
    createHandle(leftArm.elbow, leftArm.controls[2]);
    createHandle(leftArm.wrist, leftArm.controls[3]);
  }

  private require<T extends Element>(host: HTMLElement, id: string): T {
    const element = host.querySelector(`#${id}`);
    if (!element) throw new Error(`Character rig is missing #${id}`);
    return element as T;
  }
}
