import {
  add,
  clampMagnitude,
  dot,
  isFiniteVec,
  length,
  projectLength,
  scale,
  subtract,
} from "./physics-guards";
import type {
  BodyDeformationPose,
  LimbConfig,
  LimbId,
  LimbSnapshot,
  PhysicsParameters,
  RigManifest,
  Vec2,
} from "./types";
import { deformBodyPoint, deformRestVector } from "./body-deformation";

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
const SLEEP_SPEED = 0.28;
const SLEEP_ERROR = 0.22;
const SLEEP_DELAY_SECONDS = 0.65;

export class LimbPhysicsSystem {
  private limbs: Record<LimbId, LimbState>;
  private bodyOffset: Vec2 = { ...ZERO };
  private bodyVelocity: Vec2 = { ...ZERO };
  private dragging = false;
  private sleeping = false;
  private quietSeconds = 0;
  private bodyPose: BodyDeformationPose = { ...NEUTRAL_BODY_POSE };

  constructor(
    private manifest: RigManifest,
    private parameters: PhysicsParameters,
  ) {
    this.limbs = this.createStates(manifest);
  }

  private createStates(manifest: RigManifest): Record<LimbId, LimbState> {
    return Object.fromEntries(
      Object.values(manifest.limbs).map((config) => [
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
    if (dragging || length(velocity) > 0.1) {
      this.wake();
    }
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
    const values = [pose.bendDegrees, pose.scaleX, pose.scaleY];
    if (!values.every(Number.isFinite)) {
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

  setManifest(manifest: RigManifest): void {
    this.manifest = structuredClone(manifest);
    this.limbs = this.createStates(manifest);
    this.wake();
  }

  reset(bodyOffset: Vec2 = { x: 0, y: 0 }): void {
    this.bodyOffset = { ...bodyOffset };
    this.bodyVelocity = { ...ZERO };
    this.dragging = false;
    this.limbs = this.createStates(this.manifest);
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
    if (this.sleeping || !Number.isFinite(dt) || dt <= 0) {
      return;
    }

    const omega = Math.PI * 2 * this.parameters.springHz;
    const spring = omega * omega;
    const damping = 2 * this.parameters.dampingRatio * omega;
    let allQuiet = !this.dragging && length(this.bodyVelocity) < SLEEP_SPEED;

    for (const state of Object.values(this.limbs)) {
      const anchor = add(
        deformBodyPoint(state.config.anchor, this.bodyPose),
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
        y:
          spring * displacement.y -
          damping * relativeVelocity.y +
          this.parameters.gravity,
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
        length(state.velocity) < SLEEP_SPEED &&
        length(subtract(state.tip, equilibrium)) < SLEEP_ERROR;
    }

    if (allQuiet) {
      this.quietSeconds += dt;
      if (this.quietSeconds >= SLEEP_DELAY_SECONDS) {
        this.sleeping = true;
        for (const state of Object.values(this.limbs)) {
          state.velocity = { ...ZERO };
        }
      }
    } else {
      this.quietSeconds = 0;
    }
  }

  private resetLimb(state: LimbState): void {
    state.tip = add(state.config.restTip, this.bodyOffset);
    state.velocity = { ...ZERO };
  }

  snapshots(): Record<LimbId, LimbSnapshot> {
    return Object.fromEntries(
      Object.values(this.limbs).map((state) => {
        const anchor = add(
          deformBodyPoint(state.config.anchor, this.bodyPose),
          this.bodyOffset,
        );
        const restVector = deformRestVector(
          subtract(state.config.restTip, state.config.anchor),
          this.bodyPose,
        );
        const current = subtract(state.tip, anchor);
        return [
          state.config.id,
          {
            id: state.config.id,
            anchor,
            tip: { ...state.tip },
            velocity: { ...state.velocity },
            restVector,
            restLength: length(restVector),
            currentLength: length(current),
          },
        ];
      }),
    ) as Record<LimbId, LimbSnapshot>;
  }
}
