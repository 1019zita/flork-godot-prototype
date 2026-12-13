import { Dyn1, Dyn2, SPRING } from "../core/dynamics";
import { add, rotate, sub, wrapAngle, type Vec2 } from "../core/math";
import type { Side } from "../rig/flork-model";
import type { Sprite } from "../render/images";
import type { SpriteKey } from "./assets";

export type PropId = "stone" | "flashlight" | "magnifier";

/** 道具的“可抓取定义”：贴图上的握点与朝向，接触由此保证，而不是由每帧手调坐标保证。 */
export interface PropSpec {
  id: PropId;
  sprite: SpriteKey;
  /** 世界单位 / 图像像素。 */
  scale: number;
  /** 握点（图像像素）。被拿着时它永远等于手的末端。 */
  grip: Vec2;
  /** 道具“前方”在图像中的角度：手电筒的光轴、放大镜手柄→镜片方向。 */
  axis: number;
  /** 静止在桌上时握点的世界位置与图像转角。 */
  home: Vec2;
  homeAngle: number;
  /** 被拿着且没有指定瞄准方向时，前方的默认局部角度（面朝 +x）。 */
  holdAim: number;
  /** 特征点（图像像素）：光源、镜片中心、石头中心等。 */
  points: Partial<Record<"lens" | "center" | "top", Vec2>>;
  /** 镜片半径（图像像素）。 */
  lensRadius?: number;
}

/**
 * 场景道具。三种状态：放在桌上、被某只手拿着、被松开后飞回原位。
 *
 * 拿着时位置不经任何插值，直接取手的几何末端：手和道具在构造上就不可能分离，
 * 旧方案里“道具与手错位”的问题从数据结构层面消失。
 */
export class Prop {
  readonly spec: PropSpec;
  sprite: Sprite | null = null;
  /** 握点的世界坐标。 */
  pos: Vec2;
  /** 图像转角（世界）。 */
  angle: number;
  /** 水平缩放（随持有者转身连续翻面）。 */
  fx = 1;
  holder: Side | null = null;
  /** 拿着时前方的目标世界角度；null 用默认持握角。 */
  aim: number | null = null;
  /** 拿着时让前方始终指向某个世界点（优先于 `aim`）。 */
  aimAt: (() => Vec2) | null = null;
  /** 手电筒是否打开。 */
  on = false;
  /** 石头被照亮时的透光程度（0–1）。 */
  readonly glow = new Dyn1(SPRING.face, 0);
  glowTarget = 0;

  private readonly posDyn: Dyn2;
  private readonly angleDyn: Dyn1;
  /** 连续展开的目标角（避免跨越 ±π 时目标跳变 2π 造成弹簧冲击）。 */
  private angleGoal: number;

  constructor(spec: PropSpec) {
    this.spec = spec;
    this.pos = { ...spec.home };
    this.angle = spec.homeAngle;
    this.posDyn = new Dyn2(SPRING.hold, spec.home);
    this.angleDyn = new Dyn1(SPRING.propTurn, spec.homeAngle);
    this.angleGoal = spec.homeAngle;
  }

  get held(): boolean {
    return this.holder !== null;
  }

  /** 是否已静止在原位（可以再次被抓取）。 */
  get resting(): boolean {
    const v = this.posDyn.velocity;
    return this.holder === null && Math.hypot(this.pos.x - this.spec.home.x, this.pos.y - this.spec.home.y) < 0.8 && Math.hypot(v.x, v.y) < 4;
  }

  attach(side: Side): void {
    this.holder = side;
  }

  /** 松手：道具从当前位置自然回到桌上的原位。 */
  detach(): void {
    if (this.holder === null) return;
    this.holder = null;
    this.aim = null;
    this.aimAt = null;
    this.posDyn.reset(this.pos);
  }

  /** 图像像素 → 世界。 */
  toWorld(p: Vec2): Vec2 {
    const s = this.spec.scale;
    const local = { x: (p.x - this.spec.grip.x) * s * this.fx, y: (p.y - this.spec.grip.y) * s };
    return add(this.pos, rotate(local, this.angle));
  }

  /** 世界 → 图像像素。 */
  toImage(w: Vec2): Vec2 {
    const s = this.spec.scale;
    const local = rotate(sub(w, this.pos), -this.angle);
    const fx = Math.abs(this.fx) < 0.05 ? 0.05 * Math.sign(this.fx || 1) : this.fx;
    return { x: local.x / (s * fx) + this.spec.grip.x, y: local.y / s + this.spec.grip.y };
  }

  /** 放回桌上时前方轴的世界角度（`fxSign` 为放下时的朝向）。 */
  restForward(fxSign: number): number {
    const restAngle = fxSign >= 0 ? this.spec.homeAngle : -this.spec.homeAngle;
    return restAngle + Math.atan2(Math.sin(this.spec.axis), Math.sign(fxSign || 1) * Math.cos(this.spec.axis));
  }

  /** 前方轴的世界角度。 */
  forwardAngle(): number {
    return this.angle + Math.atan2(Math.sin(this.spec.axis), Math.sign(this.fx || 1) * Math.cos(this.spec.axis));
  }

  point(name: keyof PropSpec["points"]): Vec2 {
    const p = this.spec.points[name] ?? this.spec.grip;
    return this.toWorld(p);
  }

  /**
   * 每步更新。`hand` 为持有者手的末端；`facing` 为持有者当前的连续面朝值。
   */
  update(dt: number, hand: Vec2 | null, facing: number): void {
    if (this.holder !== null && hand) {
      this.pos = { ...hand };
      this.fx = Math.abs(facing) < 0.06 ? 0.06 * Math.sign(facing || 1) : Math.max(-1, Math.min(1, facing));
      const mirror = Math.sign(this.fx);
      const target = this.aimAt?.() ?? null;
      const aim = target
        ? Math.atan2(target.y - this.pos.y, target.x - this.pos.x)
        : (this.aim ?? (mirror > 0 ? this.spec.holdAim : Math.PI - this.spec.holdAim));
      const axisWorld = Math.atan2(Math.sin(this.spec.axis), mirror * Math.cos(this.spec.axis));
      this.angleGoal += wrapAngle(aim - axisWorld - this.angleGoal);
      this.angle = this.angleDyn.step(dt, this.angleGoal);
      this.posDyn.reset(this.pos);
    } else {
      const home = this.spec.home;
      this.pos = this.posDyn.step(dt, home);
      const restAngle = this.fx >= 0 ? this.spec.homeAngle : -this.spec.homeAngle;
      this.angleGoal += wrapAngle(restAngle - this.angleGoal);
      this.angle = this.angleDyn.step(dt, this.angleGoal);
    }
    this.glow.step(dt, this.glowTarget);
  }
}
