import { clampMagnitude, isFiniteVec, length } from "../shared/vector";
import type {
  BodyDeformationPose,
  PhysicsParameters,
  TorsoLimits,
  Vec2,
} from "../shared/types";

const ZERO: Vec2 = { x: 0, y: 0 };

export class BodySpringSolver {
  private displacement: Vec2 = { ...ZERO };
  private velocity: Vec2 = { ...ZERO };
  private target: Vec2 = { ...ZERO };
  private sleeping = false;
  private quietSeconds = 0;

  constructor(
    private parameters: PhysicsParameters,
    private readonly limits: TorsoLimits,
  ) {}

  setBodyVelocity(bodyVelocity: Vec2): void {
    if (!isFiniteVec(bodyVelocity)) {
      console.warn("[physics] Reset non-finite torso input");
      this.reset();
      return;
    }

    const flex = this.parameters.torsoFlex;
    this.target = {
      x: Math.max(-6, Math.min(6, -bodyVelocity.x * 0.016 * flex)),
      y: Math.max(-4.5, Math.min(4.5, -bodyVelocity.y * 0.012 * flex)),
    };
    if (length(bodyVelocity) > 0.1 || length(this.target) > this.limits.sleep.positionError) {
      this.wake();
    }
  }

  release(): void {
    this.target = { ...ZERO };
    this.wake();
  }

  setParameters(parameters: PhysicsParameters): void {
    this.parameters = { ...parameters };
    this.wake();
  }

  step(dt: number): void {
    if (this.sleeping || !Number.isFinite(dt) || dt <= 0) return;

    const omega = Math.PI * 2 * this.parameters.torsoSpringHz;
    const spring = omega * omega;
    const damping = 2 * this.parameters.torsoDampingRatio * omega;
    const acceleration = {
      x: spring * (this.target.x - this.displacement.x) - damping * this.velocity.x,
      y: spring * (this.target.y - this.displacement.y) - damping * this.velocity.y,
    };

    this.velocity = clampMagnitude(
      {
        x: this.velocity.x + acceleration.x * dt,
        y: this.velocity.y + acceleration.y * dt,
      },
      this.limits.maxStateSpeed,
    );
    this.displacement = {
      x: this.displacement.x + this.velocity.x * dt,
      y: this.displacement.y + this.velocity.y * dt,
    };

    if (!isFiniteVec(this.displacement) || !isFiniteVec(this.velocity)) {
      console.warn("[physics] Reset non-finite torso deformation");
      this.reset();
      return;
    }

    const quiet =
      length(this.velocity) < this.limits.sleep.speed &&
      length(this.target) < this.limits.sleep.positionError &&
      length(this.displacement) < this.limits.sleep.positionError;
    this.quietSeconds = quiet ? this.quietSeconds + dt : 0;
    if (this.quietSeconds >= this.limits.sleep.delaySeconds) {
      this.displacement = { ...ZERO };
      this.velocity = { ...ZERO };
      this.sleeping = true;
    }
  }

  pose(): BodyDeformationPose {
    const bendDegrees = Math.max(
      -this.limits.maxBendDegrees,
      Math.min(this.limits.maxBendDegrees, this.displacement.x * 1.4),
    );
    const stretchStrength = this.parameters.torsoStretch;
    const lagStretch =
      Math.min(1, length(this.displacement) / 6) * 0.105 * stretchStrength;
    const directionalStretch = this.displacement.y * 0.015 * stretchStrength;
    const vertical = Math.max(
      -this.limits.maxCompression,
      Math.min(this.limits.maxStretch, lagStretch + directionalStretch),
    );
    return {
      bendDegrees,
      scaleX: 1 - vertical * 0.3,
      scaleY: 1 + vertical,
    };
  }

  reset(): void {
    this.displacement = { ...ZERO };
    this.velocity = { ...ZERO };
    this.target = { ...ZERO };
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
}

export function deformBodyPoint(
  point: Vec2,
  pose: BodyDeformationPose,
  pivot: Vec2,
): Vec2 {
  const radians = (pose.bendDegrees * Math.PI) / 180;
  const cosine = Math.cos(radians);
  const sine = Math.sin(radians);
  const localX = point.x - pivot.x;
  const localY = point.y - pivot.y;
  return {
    x: pivot.x + (localX * cosine - localY * sine) * pose.scaleX,
    y: pivot.y + (localX * sine + localY * cosine) * pose.scaleY,
  };
}

export function deformRestVector(
  vector: Vec2,
  pose: BodyDeformationPose,
): Vec2 {
  const radians = (pose.bendDegrees * Math.PI) / 180;
  const cosine = Math.cos(radians);
  const sine = Math.sin(radians);
  return {
    x: vector.x * cosine - vector.y * sine,
    y: vector.x * sine + vector.y * cosine,
  };
}
