import { deformBodyPoint, deformRestVector } from "../body/body-spring-solver";
import {
  add,
  clampMagnitude,
  dot,
  isFiniteVec,
  length,
  projectLength,
  scale,
  subtract,
} from "../shared/vector";
import type {
  BodyDeformationPose,
  LimbConfig,
  LimbId,
  LimbRig,
  LimbSleepConfig,
  LimbSnapshot,
  LimbSnapshots,
  PhysicsParameters,
  Vec2,
} from "../shared/types";

interface LimbState {
  config: LimbConfig;
  tip: Vec2;
  velocity: Vec2;
}

const ZERO: Vec2 = { x: 0, y: 0 };
const NEUTRAL_BODY_POSE: BodyDeformationPose = {
  bendDegrees: 0,
  scaleX: 1,
  scaleY: 1,
};

export class DampedSpringLimbSolver {
  private limbs: Record<LimbId, LimbState>;
  private bodyOffset: Vec2 = { ...ZERO };
  private bodyVelocity: Vec2 = { ...ZERO };
  private dragging = false;
  private sleeping = false;
  private quietSeconds = 0;
  private bodyPose: BodyDeformationPose = { ...NEUTRAL_BODY_POSE };

  constructor(
    private rig: LimbRig,
    private parameters: PhysicsParameters,
    private readonly sleepConfig: LimbSleepConfig,
    private readonly torsoPivot: Vec2,
  ) {
    this.limbs = this.createStates(rig);
  }

  private createStates(rig: LimbRig): Record<LimbId, LimbState> {
    return Object.fromEntries(
      Object.values(rig).map((config) => [
        config.id,
        {
          config: structuredClone(config),
          tip: add(config.restTip, this.bodyOffset),
          velocity: { ...ZERO },
        },
      ]),
    ) as Record<LimbId, LimbState>;
  }

  setBodyMotion(offset: Vec2, velocity: Vec2, dragging: boolean): void {
    if (!isFiniteVec(offset) || !isFiniteVec(velocity)) {
      console.warn("[physics] Ignored non-finite body motion");
      this.bodyVelocity = { ...ZERO };
      this.dragging = false;
      return;
    }
    this.bodyOffset = { ...offset };
    this.bodyVelocity = dragging ? { ...velocity } : { ...ZERO };
    this.dragging = dragging;
    if (dragging || length(velocity) > 0.1) this.wake();
  }

  releaseBody(offset: Vec2): void {
    if (!isFiniteVec(offset)) {
      console.warn("[physics] Ignored non-finite body release");
      this.bodyVelocity = { ...ZERO };
      this.dragging = false;
      return;
    }
    this.bodyOffset = { ...offset };
    this.bodyVelocity = { ...ZERO };
    this.dragging = false;
    this.wake();
  }

  setParameters(parameters: PhysicsParameters): void {
    this.parameters = { ...parameters };
    this.wake();
  }

  setBodyDeformation(pose: BodyDeformationPose): void {
    if (![pose.bendDegrees, pose.scaleX, pose.scaleY].every(Number.isFinite)) {
      console.warn("[physics] Ignored non-finite body deformation pose");
      this.bodyPose = { ...NEUTRAL_BODY_POSE };
      return;
    }
    this.bodyPose = { ...pose };
    if (
      Math.abs(pose.bendDegrees) > 0.01 ||
      Math.abs(pose.scaleX - 1) > 0.001 ||
      Math.abs(pose.scaleY - 1) > 0.001
    ) {
      this.wake();
    }
  }

  setRig(rig: LimbRig): void {
    this.rig = structuredClone(rig);
    this.limbs = this.createStates(this.rig);
    this.wake();
  }

  reset(bodyOffset: Vec2 = ZERO): void {
    this.bodyOffset = { ...bodyOffset };
    this.bodyVelocity = { ...ZERO };
    this.dragging = false;
    this.bodyPose = { ...NEUTRAL_BODY_POSE };
    this.limbs = this.createStates(this.rig);
    this.quietSeconds = 0;
    this.sleeping = false;
  }

  wake(): void {
    this.sleeping = false;
    this.quietSeconds = 0;
  }

  isSleeping(): boolean {
    return this.sleeping;
  }

  step(dt: number): void {
    if (this.sleeping || !Number.isFinite(dt) || dt <= 0) return;

    const omega = Math.PI * 2 * this.parameters.springHz;
    const spring = omega * omega;
    const damping = 2 * this.parameters.dampingRatio * omega;
    let allQuiet = !this.dragging && length(this.bodyVelocity) < this.sleepConfig.speed;

    for (const state of Object.values(this.limbs)) {
      const anchor = add(
        deformBodyPoint(state.config.anchor, this.bodyPose, this.torsoPivot),
        this.bodyOffset,
      );
      const restVector = deformRestVector(
        subtract(state.config.restTip, state.config.anchor),
        this.bodyPose,
      );
      const restTarget = add(anchor, restVector);
      const displacement = subtract(restTarget, state.tip);
      const relativeVelocity = subtract(state.velocity, this.bodyVelocity);
      const acceleration = {
        x: spring * displacement.x - damping * relativeVelocity.x,
        y: spring * displacement.y - damping * relativeVelocity.y + this.parameters.gravity,
      };

      state.velocity = clampMagnitude(
        add(state.velocity, scale(acceleration, dt)),
        this.parameters.maxSpeed,
      );
      state.tip = add(state.tip, scale(state.velocity, dt));

      const restLength = length(restVector);
      const minLength = restLength * state.config.minLengthRatio;
      const maxLength = restLength * this.parameters.maxStretch;
      const beforeProjection = subtract(state.tip, anchor);
      const projected = projectLength(beforeProjection, minLength, maxLength);

      if (length(subtract(projected, beforeProjection)) > 1e-5) {
        const radial = scale(projected, 1 / Math.max(length(projected), 1e-6));
        const radialSpeed = dot(state.velocity, radial);
        const atMax = length(beforeProjection) > maxLength && radialSpeed > 0;
        const atMin = length(beforeProjection) < minLength && radialSpeed < 0;
        if (atMax || atMin) {
          state.velocity = subtract(state.velocity, scale(radial, radialSpeed));
        }
        state.tip = add(anchor, projected);
      }

      if (!isFiniteVec(state.tip) || !isFiniteVec(state.velocity)) {
        console.warn(`[physics] Reset non-finite limb: ${state.config.id}`);
        this.resetLimb(state);
      }

      const equilibrium = {
        x: restTarget.x,
        y: restTarget.y + this.parameters.gravity / Math.max(spring, 1e-6),
      };
      allQuiet =
        allQuiet &&
        length(state.velocity) < this.sleepConfig.speed &&
        length(subtract(state.tip, equilibrium)) < this.sleepConfig.positionError;
    }

    if (allQuiet) {
      this.quietSeconds += dt;
      if (this.quietSeconds >= this.sleepConfig.delaySeconds) {
        this.sleeping = true;
        for (const state of Object.values(this.limbs)) state.velocity = { ...ZERO };
      }
    } else {
      this.quietSeconds = 0;
    }
  }

  private resetLimb(state: LimbState): void {
    state.tip = add(state.config.restTip, this.bodyOffset);
    state.velocity = { ...ZERO };
  }

  snapshots(): LimbSnapshots {
    return Object.fromEntries(
      Object.values(this.limbs).map((state): [LimbId, LimbSnapshot] => {
        const anchor = add(
          deformBodyPoint(state.config.anchor, this.bodyPose, this.torsoPivot),
          this.bodyOffset,
        );
        const restVector = deformRestVector(
          subtract(state.config.restTip, state.config.anchor),
          this.bodyPose,
        );
        return [
          state.config.id,
          {
            id: state.config.id,
            anchor,
            tip: { ...state.tip },
            velocity: { ...state.velocity },
            restVector,
            restLength: length(restVector),
            currentLength: length(subtract(state.tip, anchor)),
          },
        ];
      }),
    ) as LimbSnapshots;
  }
}
