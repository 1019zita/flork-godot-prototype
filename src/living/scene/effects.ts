import { Dyn1, SPRING } from "../core/dynamics";
import type { Vec2 } from "../core/math";
import type { Rng } from "../core/random";
import type { SpriteKey } from "./assets";

export type BubbleSprite = Extract<SpriteKey, "bubbleGood" | "bubbleOops" | "bubbleWaiting">;

export interface Bubble {
  /** 贴图气泡或手写文字气泡。 */
  sprite: BubbleSprite | null;
  text: string | null;
  pop: Dyn1;
  age: number;
  life: number;
}

export interface Particle {
  sprite: SpriteKey;
  pos: Vec2;
  vel: Vec2;
  angle: number;
  spin: number;
  size: number;
  grow: number;
  age: number;
  life: number;
}

/**
 * 气泡与粒子：都只是“带寿命的弹簧/弹道”，不是预先画好的序列帧。
 */
export class Effects {
  bubble: Bubble | null = null;
  readonly particles: Particle[] = [];

  constructor(private readonly rng: Rng) {}

  say(content: { sprite?: BubbleSprite; text?: string }, seconds: number): void {
    const pop = new Dyn1(SPRING.pop, 0);
    this.bubble = { sprite: content.sprite ?? null, text: content.text ?? null, pop, age: 0, life: seconds };
  }

  hush(): void {
    if (this.bubble) this.bubble.life = Math.min(this.bubble.life, this.bubble.age);
  }

  /** 落地扬尘。 */
  puff(at: Vec2, strength: number): void {
    const count = Math.round(2 + Math.min(4, strength * 3));
    for (let i = 0; i < count; i += 1) {
      const dir = i % 2 === 0 ? -1 : 1;
      this.particles.push({
        sprite: "dust",
        pos: { x: at.x + dir * this.rng.range(4, 14), y: at.y - this.rng.range(0, 3) },
        vel: { x: dir * this.rng.range(14, 34) * (0.6 + strength), y: -this.rng.range(6, 18) },
        angle: this.rng.range(-0.4, 0.4),
        spin: this.rng.range(-1, 1),
        size: this.rng.range(7, 11),
        grow: 9,
        age: 0,
        life: this.rng.range(0.45, 0.75),
      });
    }
  }

  /** 绿色闪光（石头透出翠色）。 */
  sparkle(at: Vec2, count = 3): void {
    for (let i = 0; i < count; i += 1) {
      this.particles.push({
        sprite: "sparkle",
        pos: { x: at.x + this.rng.range(-12, 12), y: at.y + this.rng.range(-10, 6) },
        vel: { x: this.rng.range(-8, 8), y: -this.rng.range(10, 22) },
        angle: this.rng.range(-0.5, 0.5),
        spin: this.rng.range(-2, 2),
        size: this.rng.range(6, 10),
        grow: -2,
        age: -i * 0.12,
        life: 0.9,
      });
    }
  }

  update(dt: number): void {
    const bubble = this.bubble;
    if (bubble) {
      bubble.age += dt;
      bubble.pop.step(dt, bubble.age < bubble.life ? 1 : 0);
      if (bubble.age > bubble.life && bubble.pop.y < 0.03) this.bubble = null;
    }
    for (let i = this.particles.length - 1; i >= 0; i -= 1) {
      const p = this.particles[i];
      p.age += dt;
      if (p.age < 0) continue;
      p.vel.x *= 1 - 2.2 * dt;
      p.vel.y = p.vel.y * (1 - 2.2 * dt) + 4 * dt;
      p.pos.x += p.vel.x * dt;
      p.pos.y += p.vel.y * dt;
      p.angle += p.spin * dt;
      p.size = Math.max(1, p.size + p.grow * dt);
      if (p.age >= p.life) this.particles.splice(i, 1);
    }
  }
}
