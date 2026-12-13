import { clamp, distance, type Vec2 } from "../core/math";
import * as lib from "../motion/action-library";
import type { ActorContext } from "../motion/action-library";
import { ActionRunner, type Script } from "../motion/actions";

/** 大脑每步收到的感知。全部是世界坐标。 */
export interface Senses {
  /** 光标位置（可在窗口之外：后端全局光标流）。null 表示未知。 */
  cursor: Vec2 | null;
  /** 光标距上次移动的秒数。 */
  cursorIdle: number;
  /** 光标速度（世界单位/秒，已平滑）。 */
  cursorSpeed: number;
  /** 光标悬停在头上且没有按键（抚摸手势）。 */
  overHead: boolean;
}

interface IdleOption {
  name: string;
  weight: number;
  cooldown: number;
  make: () => Script;
}

/** 可从开发面板直接触发的动作。 */
export const PERFORMABLE = ["inspect", "magnifier", "whistle", "lookAround", "stretch", "doze", "wave", "stroll"] as const;
export type Performable = (typeof PERFORMABLE)[number];

const PRIORITY = { idle: 0, social: 2, poke: 5, landing: 6, manual: 9 } as const;

/**
 * 行为调度：把“感知 + 内部状态（无聊、困、被戳次数、被摸的舒服程度）”变成动作选择。
 *
 * 逐帧方案的状态机是“状态 → 固定动画”；这里是“动机 → 目标”，动作本身由运动层连续求解，
 * 所以任何时刻都可以被新的刺激打断并平滑过渡，不需要为每对状态画过渡帧。
 */
export class Brain {
  autonomy = true;
  readonly runner = new ActionRunner();

  private time = 0;
  private idleClock = 0;
  private nextIdle = 2.2;
  private sinceInteraction = 0;
  private readonly cooldowns = new Map<string, number>();
  private pokeLevel = 0;
  private pokeClock = 0;
  private rub = 0;
  private petting = false;
  /** 光标离开（远离或静止）的累计时间：再出现时打招呼。 */
  private farClock = 30;

  constructor(private readonly ctx: ActorContext) {}

  get state(): string {
    if (this.ctx.motor.mode !== "ground") return this.ctx.motor.mode;
    if (this.petting) return "petting";
    return this.runner.name ?? "idle";
  }

  private readonly idleOptions: IdleOption[] = [
    { name: "inspect", weight: 3, cooldown: 22, make: () => lib.inspectWithFlashlight(this.ctx) },
    { name: "magnifier", weight: 2.4, cooldown: 28, make: () => lib.examineWithMagnifier(this.ctx) },
    { name: "whistle", weight: 1.2, cooldown: 18, make: () => lib.whistle(this.ctx) },
    { name: "lookAround", weight: 1.4, cooldown: 14, make: () => lib.lookAround(this.ctx) },
    { name: "stretch", weight: 0.9, cooldown: 30, make: () => lib.stretch(this.ctx) },
    { name: "stroll", weight: 1.3, cooldown: 20, make: () => lib.stroll(this.ctx) },
  ];

  update(dt: number, senses: Senses): void {
    this.time += dt;
    this.sinceInteraction += dt;
    for (const [name, left] of this.cooldowns) this.cooldowns.set(name, left - dt);
    this.pokeClock += dt;
    if (this.pokeClock > 3.5) this.pokeLevel = 0;

    const { motor } = this.ctx;
    if (motor.mode === "held") {
      this.updateHeld();
      this.runner.step(dt);
      return;
    }
    if (motor.mode === "air") {
      this.runner.step(dt);
      return;
    }

    const head = motor.geometry.head.center;
    const cursor = senses.cursor;
    const cursorActive = cursor !== null && senses.cursorIdle < 2.4;
    const cursorNear = cursorActive && cursor !== null && distance(cursor, head) < 150;

    // 抚摸：光标在头上来回蹭，累积“舒服值”。
    if (senses.overHead && senses.cursorSpeed > 25 && senses.cursorIdle < 0.15) this.rub += senses.cursorSpeed * dt;
    this.rub *= Math.exp(-dt * 1.1);
    if (!this.petting && this.rub > 70 && (this.runner.current?.priority ?? 0) <= PRIORITY.social) this.startPetting();
    if (this.petting) {
      if (this.rub < 18) this.stopPetting();
      else if (cursor) {
        this.sinceInteraction = 0;
        motor.setBias("lean", clamp((cursor.x - head.x) / 220, -0.12, 0.12));
        motor.setBias("headTilt", Math.sin(this.time * 3.2) * 0.07);
      }
    }

    // 打瞌睡时光标靠近：惊醒。
    if (this.runner.name === "doze" && cursorNear) {
      this.cooldowns.set("doze", 40);
      this.sinceInteraction = 0;
      this.play("startled", lib.startled(this.ctx), PRIORITY.social);
    }

    // 注意力：空闲时看着光标；光标离开很久后再出现，打个招呼。
    if (cursor) this.lastCursor = cursor;
    if (!this.runner.busy && !this.petting) motor.lookAt(cursorActive ? cursor : null);
    if (cursorNear) {
      this.sinceInteraction = Math.min(this.sinceInteraction, 20);
      if (this.farClock > 12 && !this.runner.busy && !this.petting && this.ready("wave")) {
        this.play("wave", lib.wave(this.ctx, () => this.lastCursor ?? head), PRIORITY.social, 25);
      }
      this.farClock = 0;
    } else {
      this.farClock += dt;
    }

    // 空闲调度。
    if (this.autonomy && !this.runner.busy && !this.petting) {
      this.idleClock += dt;
      if (this.sinceInteraction > 55 && this.ready("doze")) {
        this.play("doze", lib.doze(this.ctx), PRIORITY.idle, 45);
      } else if (this.idleClock > this.nextIdle) {
        const option = this.ctx.rng.weighted(this.idleOptions, (o) => (this.ready(o.name) ? o.weight : 0));
        if (option) this.play(option.name, option.make(), PRIORITY.idle, option.cooldown);
        this.idleClock = 0;
        this.nextIdle = this.ctx.rng.range(2.5, 6.5);
      }
    }

    this.runner.step(dt);
  }

  private lastCursor: Vec2 | null = null;

  private ready(name: string): boolean {
    return (this.cooldowns.get(name) ?? 0) <= 0;
  }

  private play(name: string, script: Script, priority: number, cooldown = 0): boolean {
    const started = this.runner.play(name, script, priority);
    if (started) {
      this.cooldowns.set(name, cooldown);
      this.idleClock = 0;
    }
    return started;
  }

  private startPetting(): void {
    const { motor } = this.ctx;
    this.runner.cancel();
    this.petting = true;
    motor.setExpression("happy");
    motor.override("eyeOpen", 0);
    motor.override("eyeCurve", 1.3);
    motor.override("smile", 0.9);
    motor.setMark("blush", 1);
    motor.kick("squash", 1.6);
  }

  private stopPetting(): void {
    const { motor, effects } = this.ctx;
    this.petting = false;
    motor.clearOverrides();
    motor.setExpression("neutral");
    effects.say({ text: "♪" }, 1.1);
  }

  private updateHeld(): void {
    const { motor } = this.ctx;
    const held = motor.heldSeconds;
    if (held < 0.55) {
      motor.setExpression("shocked");
    } else if (motor.pivotSpeed > 420) {
      motor.setExpression("dizzy");
    } else {
      motor.setExpression("worried");
    }
  }

  // ------------------------------------------------------------------
  // 外部事件
  // ------------------------------------------------------------------

  poke(at: Vec2): void {
    this.sinceInteraction = 0;
    this.pokeLevel += 1;
    this.pokeClock = 0;
    if (this.petting) this.stopPetting();
    this.play("poked", lib.poked(this.ctx, this.pokeLevel, at), PRIORITY.poke);
  }

  grabbed(at: Vec2): void {
    this.sinceInteraction = 0;
    this.runner.cancel();
    if (this.petting) this.stopPetting();
    this.rub = 0;
    this.ctx.effects.hush();
    this.ctx.motor.grab(at);
    this.ctx.motor.setExpression("shocked");
  }

  released(): void {
    this.sinceInteraction = 0;
    this.ctx.motor.release();
  }

  landed(impact: number): void {
    this.play("landed", lib.landed(this.ctx, impact), PRIORITY.landing);
  }

  /** 开发面板：直接执行某个动作（最高优先级）。 */
  perform(name: Performable): void {
    const { ctx } = this;
    const head = ctx.motor.geometry.head.center;
    const scripts: Record<Performable, () => Script> = {
      inspect: () => lib.inspectWithFlashlight(ctx),
      magnifier: () => lib.examineWithMagnifier(ctx),
      whistle: () => lib.whistle(ctx),
      lookAround: () => lib.lookAround(ctx),
      stretch: () => lib.stretch(ctx),
      doze: () => lib.doze(ctx),
      wave: () => lib.wave(ctx, { x: head.x + 90, y: head.y - 30 }),
      stroll: () => lib.stroll(ctx),
    };
    if (this.petting) this.stopPetting();
    this.runner.cancel();
    this.play(name, scripts[name](), PRIORITY.manual);
  }
}
