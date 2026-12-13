import { Dyn1, Dyn2, SPRING, type SpringSpec } from "../core/dynamics";
import { add, approach, clamp, cross, mix, rotate, smoothstep, sub, type Vec2 } from "../core/math";
import { noise1, Rng } from "../core/random";
import { BodyDeformer } from "../rig/body";
import { ARMS, GROUND_OFFSET, LEGS, SIDES, type Side } from "../rig/flork-model";
import { chooseBend } from "../rig/limbs";
import { restPose, type Pose } from "../rig/pose";
import { solveCharacter, type CharacterGeometry } from "../rig/solve";
import { EXPRESSIONS, GESTURES, MARK_IDS, type Expression, type ExpressionId, type MarkId } from "./expressions";

/** 由弹簧驱动的标量通道。 */
export type Channel =
  | "squash"
  | "lean"
  | "headTilt"
  | "lookX"
  | "lookY"
  | "eyeOpen"
  | "eyeCurve"
  | "eyeSlant"
  | "eyeSize"
  | "lid"
  | "lidSlant"
  | "mouthOpen"
  | "mouthWide"
  | "smile"
  | "facing"
  | "gripL"
  | "gripR"
  | "spreadL"
  | "spreadR"
  | "crouch";

const CHANNEL_SPRING: Record<Channel, SpringSpec> = {
  squash: SPRING.squash,
  lean: SPRING.body,
  headTilt: { f: 2.2, z: 0.5, r: 0 },
  lookX: SPRING.eyes,
  lookY: SPRING.eyes,
  eyeOpen: SPRING.blink,
  eyeCurve: SPRING.face,
  eyeSlant: SPRING.face,
  eyeSize: SPRING.face,
  lid: SPRING.face,
  lidSlant: SPRING.face,
  mouthOpen: SPRING.mouth,
  mouthWide: SPRING.face,
  smile: SPRING.face,
  facing: SPRING.turn,
  gripL: SPRING.face,
  gripR: SPRING.face,
  spreadL: SPRING.face,
  spreadR: SPRING.face,
  crouch: { f: 2.4, z: 0.5, r: 0 },
};

/** 手的目标：自动（表情手势或休息位）、世界点（可随时间变化）、或相对身体的局部点。 */
export type HandGoal =
  | { kind: "auto" }
  | { kind: "world"; at: () => Vec2 }
  | { kind: "local"; at: Vec2 };

export type MotorMode = "ground" | "held" | "air";

export interface MotorEnvironment {
  /** 脚底所在的地面高度（世界 y）。 */
  floorY: number;
  /** 天花板（世界 y）：头顶碰到就弹回。缺省 0。 */
  ceilingY?: number;
  minX: number;
  maxX: number;
  /** 休息时手放在哪里（例如摊位桌面）；返回 null 则自然下垂。 */
  restHand?: (side: Side, motor: CharacterMotor) => Vec2 | null;
  /**
   * 手部路径规划：给出最终目标，返回本帧实际追踪的点（例如先抬过桌沿再落到桌面）。
   * 到达判定始终针对最终目标，路径点只影响轨迹。
   */
  routeHand?: (side: Side, goal: Vec2, motor: CharacterMotor) => Vec2;
}

export interface MotorEvents {
  landed?: (impact: number, at: Vec2) => void;
  step?: (side: Side, at: Vec2) => void;
}

interface FootState {
  planted: Vec2;
  stepping: boolean;
  from: Vec2;
  to: Vec2;
  t: number;
  duration: number;
  air: Dyn2;
}

export const GRAVITY = 620;
const WALK_SPEED = 44;
const WALK_ACCEL = 240;
const GROUND_FRICTION = 260;
/** 抛出速度上限：桌宠窗口有限，扔得再猛也不能飞出视野。 */
const MAX_THROW = 460;
/** 身体质心（局部）。 */
const COM_LOCAL: Vec2 = { x: 2, y: -36 };

export class CharacterMotor {
  readonly pose: Pose;
  geometry: CharacterGeometry;
  mode: MotorMode = "ground";
  expression: Expression = EXPRESSIONS.neutral;
  readonly rng: Rng;
  readonly events: MotorEvents = {};
  time = 0;

  root: Vec2;
  vel: Vec2 = { x: 0, y: 0 };
  rot = 0;
  rotVel = 0;
  readonly scale: number;

  private readonly deformer = new BodyDeformer();
  private readonly ch: Record<Channel, Dyn1>;
  private readonly overrides: Partial<Record<Channel, number>> = {};
  private readonly bias: Partial<Record<Channel, number>> = {};
  private readonly marks: Record<MarkId, Dyn1>;
  private readonly markOverrides: Partial<Record<MarkId, number>> = {};
  private readonly hands: Record<Side, Dyn2>;
  private readonly handGoals: Record<Side, HandGoal> = { L: { kind: "auto" }, R: { kind: "auto" } };
  /** 本帧追踪点（可能是路径点）。 */
  private readonly handTargets: Record<Side, Vec2>;
  /** 最终目标点（到达判定用）。 */
  private readonly handGoalPoints: Record<Side, Vec2>;
  /** 够不着时身体向目标弯曲的积分量（弧度，世界方向）。 */
  private reachLean = 0;
  private readonly feet: Record<Side, FootState>;

  private desiredFacing: number;
  private facingLock: number | null = null;
  private walkTarget: number | null = null;
  private lookTarget: Vec2 | null = null;
  private lookAway = 0;
  private wander: Vec2 = { x: 0, y: 0 };
  private nextSaccade = 0;
  private microSaccade: Vec2 = { x: 0, y: 0 };
  private nextBlink = 1.5;
  private blinkClock = -1;
  private talkAmount = 0;

  private grabLocal: Vec2 = { x: 0, y: -60 };
  private pivot: Vec2 = { x: 0, y: 0 };
  private pivotVel: Vec2 = { x: 0, y: 0 };
  private pivotAcc: Vec2 = { x: 0, y: 0 };
  private pivotTarget: Vec2 = { x: 0, y: 0 };
  private heldClock = 0;

  constructor(
    readonly env: MotorEnvironment,
    root: Vec2,
    options: { facing?: number; scale?: number; seed?: number } = {},
  ) {
    const facing = options.facing ?? 1;
    this.scale = options.scale ?? 1;
    this.rng = new Rng(options.seed ?? 20261213);
    this.root = { ...root };
    this.desiredFacing = facing;
    this.pose = restPose(root, facing, this.scale);
    this.ch = Object.fromEntries(
      (Object.keys(CHANNEL_SPRING) as Channel[]).map((c) => [c, new Dyn1(CHANNEL_SPRING[c], this.restValue(c, facing))]),
    ) as Record<Channel, Dyn1>;
    this.marks = Object.fromEntries(MARK_IDS.map((m) => [m, new Dyn1(SPRING.pop, 0)])) as Record<MarkId, Dyn1>;
    this.hands = {
      L: new Dyn2(SPRING.hold, this.pose.hands.L),
      R: new Dyn2(SPRING.hold, this.pose.hands.R),
    };
    this.handTargets = { L: { ...this.pose.hands.L }, R: { ...this.pose.hands.R } };
    this.handGoalPoints = { L: { ...this.pose.hands.L }, R: { ...this.pose.hands.R } };
    this.feet = {
      L: this.makeFoot(this.pose.feet.L),
      R: this.makeFoot(this.pose.feet.R),
    };
    this.geometry = solveCharacter(this.pose, this.deformer);
  }

  private makeFoot(p: Vec2): FootState {
    return { planted: { ...p }, stepping: false, from: { ...p }, to: { ...p }, t: 0, duration: 0.2, air: new Dyn2(SPRING.dangle, p) };
  }

  private restValue(c: Channel, facing: number): number {
    if (c === "facing") return facing;
    if (c === "eyeOpen" || c === "eyeSize") return 1;
    return 0;
  }

  // ------------------------------------------------------------------
  // 控制接口（大脑与动作脚本只通过这些方法“下目标”，从不直接写姿态）
  // ------------------------------------------------------------------

  get facing(): number {
    return this.desiredFacing;
  }

  get mirror(): number {
    return this.ch.facing.y >= 0 ? 1 : -1;
  }

  setExpression(id: ExpressionId): void {
    this.expression = EXPRESSIONS[id];
  }

  /** 覆盖某个通道的目标（null 取消）。 */
  override(channel: Channel, value: number | null): void {
    if (value === null) delete this.overrides[channel];
    else this.overrides[channel] = value;
  }

  /** 给某个通道叠加偏置（null 取消）。 */
  setBias(channel: Channel, value: number | null): void {
    if (value === null) delete this.bias[channel];
    else this.bias[channel] = value;
  }

  setMark(mark: MarkId, value: number | null): void {
    if (value === null) delete this.markOverrides[mark];
    else this.markOverrides[mark] = value;
  }

  clearOverrides(): void {
    for (const key of Object.keys(this.overrides) as Channel[]) delete this.overrides[key];
    for (const key of Object.keys(this.bias) as Channel[]) delete this.bias[key];
    for (const key of Object.keys(this.markOverrides) as MarkId[]) delete this.markOverrides[key];
  }

  /** 冲量：落地、被戳、惊吓都只是给弹簧一个速度，回稳交给动力学。 */
  kick(channel: Channel, dv: number): void {
    this.ch[channel].kick(dv);
  }

  channel(channel: Channel): number {
    return this.ch[channel].y;
  }

  markValue(mark: MarkId): number {
    return this.marks[mark].y;
  }

  /** 视线目标（世界坐标）；null 表示自由漫视。 */
  lookAt(target: Vec2 | null): void {
    this.lookTarget = target ? { ...target } : null;
  }

  /** 锁定面朝（动作需要时）；null 解锁。 */
  lockFacing(facing: number | null): void {
    this.facingLock = facing;
    if (facing !== null) this.desiredFacing = facing;
  }

  face(facing: number): void {
    if (this.facingLock === null) this.desiredFacing = facing >= 0 ? 1 : -1;
  }

  /** 说话：嘴随噪声开合，0 停止。 */
  talk(amount: number): void {
    this.talkAmount = amount;
  }

  setHandGoal(side: Side, goal: HandGoal, spring: SpringSpec = SPRING.reach): void {
    this.handGoals[side] = goal;
    this.hands[side].set(spring);
  }

  releaseHand(side: Side): void {
    this.setHandGoal(side, { kind: "auto" }, SPRING.hold);
  }

  handGoal(side: Side): HandGoal {
    return this.handGoals[side];
  }

  /** 手的最终目标（未经路径规划）。 */
  handTarget(side: Side): Vec2 {
    return { ...this.handGoalPoints[side] };
  }

  /** 手本帧实际追踪的点（可能是绕过桌沿的路径点）。 */
  handTrackPoint(side: Side): Vec2 {
    return { ...this.handTargets[side] };
  }

  /** 手的实际末端（几何求解后）。道具附着点永远读这里。 */
  handEnd(side: Side): Vec2 {
    return { ...this.geometry.arms[side].end };
  }

  handAngle(side: Side): number {
    return this.geometry.arms[side].endAngle;
  }

  /** 手到当前目标的距离与速度：动作用它判断“到了没有”，而不是靠写死的时间点。 */
  handError(side: Side): { distance: number; speed: number; reachable: boolean } {
    const v = this.hands[side].velocity;
    const end = this.geometry.arms[side].end;
    const target = this.handGoalPoints[side];
    return {
      distance: Math.hypot(end.x - target.x, end.y - target.y),
      speed: Math.hypot(v.x, v.y),
      reachable: this.geometry.arms[side].reached,
    };
  }

  /** 局部点（面朝 +x、相对身体底边）→ 世界。 */
  localToWorld(local: Vec2): Vec2 {
    const p = rotate({ x: local.x * this.mirror * this.scale, y: local.y * this.scale }, this.rot);
    return add(this.root, p);
  }

  walkTo(x: number): void {
    this.walkTarget = clamp(x, this.env.minX, this.env.maxX);
  }

  stopWalking(): void {
    this.walkTarget = null;
  }

  get walking(): boolean {
    return this.walkTarget !== null;
  }

  // ------------------------------------------------------------------
  // 拎起 / 抛出
  // ------------------------------------------------------------------

  /** 在世界点 `at` 抓住角色（通常是头）。 */
  grab(at: Vec2): void {
    this.mode = "held";
    this.walkTarget = null;
    this.grabLocal = rotate(sub(at, this.root), -this.rot);
    this.pivot = { ...at };
    this.pivotTarget = { ...at };
    this.pivotVel = { x: 0, y: 0 };
    this.pivotAcc = { x: 0, y: 0 };
    this.heldClock = 0;
    this.ch.squash.kick(-2.4);
    for (const side of SIDES) this.feet[side].air.reset(this.geometry.legs[side].end);
  }

  /** 拖拽中更新抓点。 */
  dragTo(at: Vec2): void {
    this.pivotTarget = { ...at };
  }

  /** 松手：以抓点速度抛出。 */
  release(): void {
    if (this.mode !== "held") return;
    this.mode = "air";
    const v = this.pivotVel;
    // 抓点速度 + 绕抓点转动带来的质心切向速度，再整体限速。
    const r = rotate(sub(this.comLocal(), this.grabLocal), this.rot);
    const vx = v.x - this.rotVel * r.y;
    const vy = v.y + this.rotVel * r.x;
    const throwSpeed = Math.hypot(vx, vy);
    const k = throwSpeed > MAX_THROW ? MAX_THROW / throwSpeed : 1;
    this.vel = { x: vx * k, y: vy * k };
    this.rotVel = clamp(this.rotVel, -8, 8);
  }

  get heldSeconds(): number {
    return this.mode === "held" ? this.heldClock : 0;
  }

  get pivotSpeed(): number {
    return Math.hypot(this.pivotVel.x, this.pivotVel.y);
  }

  private comLocal(): Vec2 {
    return { x: COM_LOCAL.x * this.mirror * this.scale, y: COM_LOCAL.y * this.scale };
  }

  // ------------------------------------------------------------------
  // 主循环
  // ------------------------------------------------------------------

  step(dt: number): void {
    this.time += dt;
    const mirror = this.mirror;
    const e = this.expression;
    const target = {} as Record<Channel, number>;

    // 1) 表情给出基础目标。
    target.eyeOpen = e.face.eyeOpen;
    target.eyeCurve = e.face.eyeCurve;
    target.eyeSlant = e.face.eyeSlant;
    target.eyeSize = e.face.eyeSize;
    target.lid = e.face.lid;
    target.lidSlant = e.face.lidSlant;
    target.mouthOpen = e.face.mouthOpen;
    target.mouthWide = e.face.mouthWide;
    target.smile = e.face.smile;
    target.squash = e.posture?.squash ?? 0;
    target.lean = (e.posture?.lean ?? 0) * mirror;
    target.headTilt = (e.posture?.headTilt ?? 0) * mirror;
    target.facing = this.facingLock ?? this.desiredFacing;
    // 行走时屈膝降低重心：棍状腿才有足够的水平跨度。
    target.crouch = this.walkTarget !== null ? 2.4 * this.scale : 0;
    target.gripL = 0;
    target.gripR = 0;
    target.spreadL = e.spread ?? 0;
    target.spreadR = e.spread ?? 0;

    // 2) 视线、头随视线、身体轻微朝向注意力目标。
    this.updateLook(dt, target, mirror);

    // 3) 眨眼（随机间隔，偶尔连眨）。
    this.updateBlink(dt, target);

    // 4) 说话时嘴随噪声开合。
    const talk = Math.max(this.talkAmount, e.talk ?? 0);
    if (talk > 0) {
      const flap = 0.5 + 0.5 * Math.sin(this.time * 15.5 + noise1(this.time * 2.3, 7) * 3);
      target.mouthOpen = Math.max(0, target.mouthOpen + (flap - 0.35) * talk * 1.4);
    }

    // 5) 模式相关姿态。
    if (this.mode === "held") {
      target.squash -= 0.1;
    } else if (this.mode === "ground" && this.walkTarget !== null) {
      target.lean += 0.07 * clamp(this.vel.x / WALK_SPEED, -1, 1);
    }

    // 6) 够不着就弯腰：积分控制，直到目标进入臂展；手回到自动目标后慢慢回正。
    this.updateReachLean(dt);
    target.lean += this.reachLean;

    // 7) 动作覆盖与偏置。
    for (const [c, v] of Object.entries(this.overrides) as Array<[Channel, number]>) target[c] = v;
    for (const [c, v] of Object.entries(this.bias) as Array<[Channel, number]>) target[c] += v;

    // 8) 推进所有弹簧。
    for (const c of Object.keys(this.ch) as Channel[]) this.ch[c].step(dt, target[c]);
    for (const m of MARK_IDS) {
      const goal = this.markOverrides[m] ?? e.marks?.[m] ?? 0;
      this.marks[m].step(dt, goal);
    }

    // 9) 根运动。
    if (this.mode === "ground") this.stepGround(dt);
    else if (this.mode === "held") this.stepHeld(dt);
    else this.stepAir(dt);

    // 10) 手和脚。
    this.stepHands(dt);
    this.stepFeet(dt);

    // 11) 合成姿态 → 几何。
    this.compose();
  }

  private updateLook(dt: number, target: Record<Channel, number>, mirror: number): void {
    const head = this.geometry.head.center;
    if (this.time >= this.nextSaccade) {
      this.nextSaccade = this.time + this.rng.range(0.5, 2.6);
      this.wander = { x: this.rng.range(-55, 70) * mirror, y: this.rng.range(-25, 30) };
      this.microSaccade = { x: this.rng.range(-0.12, 0.12), y: this.rng.range(-0.1, 0.1) };
    }
    const goal = this.lookTarget ?? add(head, this.wander);
    const d = sub(goal, head);
    const gaze = this.expression.gaze;
    target.lookX = clamp(d.x / 38, -1, 1) + this.microSaccade.x + (gaze ? gaze.x * mirror : 0);
    target.lookY = clamp(d.y / 34, -1, 1) + this.microSaccade.y + (gaze ? gaze.y : 0);
    if (this.lookTarget) {
      // 头和身体跟随视线：低头看桌上、侧身看光标。
      target.headTilt += clamp(d.y / 320, -0.14, 0.16) * mirror;
      target.lean += clamp(d.x / 700, -0.05, 0.05);
      // 目标在身后持续一会儿就转身。
      if (this.mode === "ground" && this.facingLock === null && d.x * this.desiredFacing < -30) {
        this.lookAway += dt;
        if (this.lookAway > 0.4) {
          this.desiredFacing = -this.desiredFacing;
          this.lookAway = 0;
          this.ch.squash.kick(1.2);
        }
      } else {
        this.lookAway = 0;
      }
    }
    // 呼吸之外的轻微摇摆，避免完全静止。
    target.lean += noise1(this.time * 0.31, 3) * 0.018;
    target.headTilt += noise1(this.time * 0.43, 5) * 0.025;
  }

  private updateBlink(dt: number, target: Record<Channel, number>): void {
    if (this.time >= this.nextBlink) {
      this.blinkClock = 0;
      const double = this.rng.chance(0.16);
      this.nextBlink = this.time + (double ? 0.24 : this.rng.range(1.6, 5.2));
    }
    if (this.blinkClock >= 0) {
      this.blinkClock += dt;
      if (this.blinkClock < 0.075) target.eyeOpen = Math.min(target.eyeOpen, 0);
      else this.blinkClock = -1;
    }
  }

  private stepGround(dt: number): void {
    if (this.walkTarget !== null) {
      const dx = this.walkTarget - this.root.x;
      if (Math.abs(dx) < 0.6 && Math.abs(this.vel.x) < 6) {
        this.walkTarget = null;
      } else {
        const want = Math.sign(dx) * Math.min(WALK_SPEED, Math.abs(dx) * 3.2);
        this.vel.x = approach(this.vel.x, want, WALK_ACCEL * dt);
        if (Math.abs(dx) > 2) this.face(Math.sign(dx));
      }
    } else {
      this.vel.x = approach(this.vel.x, 0, GROUND_FRICTION * dt);
    }
    this.vel.y = 0;
    this.root.x = clamp(this.root.x + this.vel.x * dt, this.env.minX, this.env.maxX);
    // 身体起伏跟随迈步相位：摆动脚离地时身体略升，双脚着地时最低。
    let walkBob = 0;
    for (const side of SIDES) {
      const foot = this.feet[side];
      if (foot.stepping) walkBob = -Math.sin(Math.PI * foot.t) * 1.2 * this.scale;
    }
    this.root.y = this.env.floorY - GROUND_OFFSET * this.scale + this.ch.crouch.y + walkBob;
    // 空中残留的旋转在地面回正。
    this.rotVel += (-this.rot * 90 - this.rotVel * 16) * dt;
    this.rot += this.rotVel * dt;
  }

  private stepHeld(dt: number): void {
    this.heldClock += dt;
    // 抓点平滑跟随光标并估计速度/加速度。
    const prevVel = this.pivotVel;
    const next = mix(this.pivot, this.pivotTarget, 1 - Math.exp(-dt * 40));
    const vel = { x: (next.x - this.pivot.x) / dt, y: (next.y - this.pivot.y) / dt };
    const acc = { x: (vel.x - prevVel.x) / dt, y: (vel.y - prevVel.y) / dt };
    this.pivotAcc = mix(this.pivotAcc, acc, 0.3);
    this.pivotVel = vel;
    this.pivot = next;

    // 刚体单摆：重力 + 抓点加速度产生的惯性力矩 + 阻尼。
    const arm = rotate(sub(this.comLocal(), this.grabLocal), this.rot);
    const len2 = arm.x * arm.x + arm.y * arm.y + 40;
    const gravity = cross(arm, { x: 0, y: GRAVITY }) / len2;
    const inertia = cross(arm, { x: -this.pivotAcc.x, y: -this.pivotAcc.y }) / len2;
    const alpha = gravity + inertia - this.rotVel * 2.2;
    this.rotVel += alpha * dt;
    this.rot += this.rotVel * dt;
    this.root = sub(this.pivot, rotate(this.grabLocal, this.rot));
    // 拎着往下按时脚不能穿过地面：整体上移（抓点也跟着，相当于被地面顶住）。
    const feetY = this.root.y + GROUND_OFFSET * this.scale * Math.cos(this.rot);
    if (feetY > this.env.floorY) {
      const push = feetY - this.env.floorY;
      this.root.y -= push;
      this.pivot.y -= push;
      this.pivotVel.y = Math.min(0, this.pivotVel.y);
    }
    // 竖直加速度拉伸身体。
    this.ch.squash.kick(clamp(this.pivotAcc.y * 0.00045, -0.6, 0.6));
  }

  private stepAir(dt: number): void {
    // 头顶相对根点的偏移取自上一帧几何（含拉伸与旋转），比按身高估算准确。
    const headTopOffset = this.geometry.head.top.y - this.root.y;
    this.vel.y += GRAVITY * dt;
    this.vel.x *= 1 - 0.18 * dt;
    this.root = add(this.root, { x: this.vel.x * dt, y: this.vel.y * dt });
    this.rotVel += (-this.rot * 14 - this.rotVel * 1.6) * dt;
    this.rot += this.rotVel * dt;
    const ceiling = (this.env.ceilingY ?? 0) + 4;
    const headY = this.root.y + headTopOffset;
    if (headY < ceiling && this.vel.y < 0) {
      this.root.y += ceiling - headY;
      this.vel.y = Math.abs(this.vel.y) * 0.35;
      this.ch.squash.kick(2.5);
    }
    if (this.root.x < this.env.minX) {
      this.root.x = this.env.minX;
      this.vel.x = Math.abs(this.vel.x) * 0.45;
    } else if (this.root.x > this.env.maxX) {
      this.root.x = this.env.maxX;
      this.vel.x = -Math.abs(this.vel.x) * 0.45;
    }
    const feetY = this.root.y + GROUND_OFFSET * this.scale * Math.cos(this.rot);
    if (feetY >= this.env.floorY && this.vel.y > 0) this.land();
  }

  private land(): void {
    const impact = this.vel.y;
    this.mode = "ground";
    this.root.y = this.env.floorY - GROUND_OFFSET * this.scale;
    this.vel = { x: this.vel.x * 0.35, y: 0 };
    this.ch.squash.kick(clamp(impact * 0.011, 0.5, 7));
    this.ch.crouch.kick(clamp(impact * 0.06, 2, 40));
    for (const side of SIDES) {
      const foot = this.feet[side];
      const end = this.geometry.legs[side].end;
      foot.planted = { x: end.x, y: this.env.floorY };
      foot.stepping = false;
    }
    this.events.landed?.(impact, { ...this.root });
  }

  private autoHandTarget(side: Side): Vec2 {
    if (this.mode === "held") {
      // 被拎着：手臂受重力自然下垂，摆动交给 dangle 弹簧（拖得越快甩得越开）。
      const shoulder = this.geometry.shoulders[side];
      const out = (side === "L" ? -1 : 1) * this.mirror;
      return { x: shoulder.x + out * 9 * this.scale, y: shoulder.y + ARMS[side].length * 0.92 * this.scale };
    }
    if (this.mode === "air") {
      // 空中：手臂向上外张并乱挥。
      const flail = noise1(this.time * 3.1 + (side === "L" ? 0 : 9), 13);
      const local = side === "L" ? { x: -40 + flail * 8, y: -66 + flail * 10 } : { x: 42 - flail * 8, y: -64 - flail * 10 };
      return this.localToWorld(local);
    }
    const gesture = GESTURES[this.expression.gesture ?? "rest"][side];
    if (gesture) return this.localToWorld(gesture);
    const rest = this.env.restHand?.(side, this);
    if (rest) return rest;
    const r = ARMS[side].restHand;
    // 自然下垂，带一点随呼吸的摆动。
    const sway = noise1(this.time * 0.5 + (side === "L" ? 3 : 17), 29) * 1.6;
    return this.localToWorld({ x: r.x + sway, y: r.y });
  }

  private stepHands(dt: number): void {
    const mirror = this.mirror;
    for (const side of SIDES) {
      const goal = this.handGoals[side];
      let target: Vec2;
      if (goal.kind === "world") target = goal.at();
      else if (goal.kind === "local") target = this.localToWorld(goal.at);
      else {
        target = this.autoHandTarget(side);
        this.hands[side].set(this.mode === "ground" ? SPRING.hold : SPRING.dangle);
      }
      this.handGoalPoints[side] = target;
      const track = this.mode === "ground" && this.env.routeHand ? this.env.routeHand(side, target, this) : target;
      this.handTargets[side] = track;
      this.hands[side].step(dt, track);
      const shoulder = this.geometry.shoulders[side];
      // 软管偏好“肘部朝下、略向身体”：与母版静止姿态一致，举手时肘部自然垂向外下方。
      const inward = (side === "L" ? 1 : -1) * mirror;
      const preferred = rotate({ x: inward * 0.5, y: 1 }, this.rot);
      this.pose.armBend[side] = chooseBend(this.pose.armBend[side], shoulder, this.hands[side].value, preferred);
    }
  }

  private updateReachLean(dt: number): void {
    let need = 0;
    let active = false;
    if (this.mode === "ground") {
      for (const side of SIDES) {
        if (this.handGoals[side].kind === "auto") continue;
        active = true;
        const goal = this.handGoalPoints[side];
        const shoulder = this.geometry.shoulders[side];
        const dx = goal.x - shoulder.x;
        const excess = Math.hypot(dx, goal.y - shoulder.y) - ARMS[side].length * this.scale * 0.94;
        if (excess > 0) need += Math.sign(dx) * excess;
        else if (excess < -7) need -= this.reachLean * 6;
      }
    }
    if (active) this.reachLean = clamp(this.reachLean + clamp(need * 0.05, -0.5, 0.5) * dt, -0.42, 0.42);
    else this.reachLean = approach(this.reachLean, 0, 0.35 * dt);
  }

  private stepFeet(dt: number): void {
    const mirror = this.mirror;
    if (this.mode !== "ground") {
      for (const side of SIDES) {
        const foot = this.feet[side];
        const hip = this.geometry.hips[side];
        const swing = noise1(this.time * 2.3 + (side === "L" ? 0 : 5), 31) * 4;
        const hang = { x: hip.x + LEGS[side].restFoot.x * 0.25 * mirror + swing, y: hip.y + LEGS[side].length * this.scale * 0.96 };
        this.pose.feet[side] = foot.air.step(dt, hang);
        this.pose.footAngle[side] = mirror > 0 ? 0.9 : Math.PI - 0.9;
        this.pose.legBend[side] = mirror;
      }
      return;
    }
    const walking = this.walkTarget !== null || Math.abs(this.vel.x) > 4;
    const anyStepping = SIDES.some((s) => this.feet[s].stepping);
    // 离理想落脚点最远的那只脚先迈：行走时自然左右交替。
    const order = [...SIDES].sort((a, b) => this.footOffset(b) - this.footOffset(a));
    for (const side of order) {
      const foot = this.feet[side];
      if (!foot.stepping && !anyStepping) {
        const desired = this.desiredFoot(side);
        const threshold = walking ? 4 : 7;
        if (Math.abs(foot.planted.x - desired.x) > threshold) {
          foot.stepping = true;
          foot.from = { ...foot.planted };
          const lead = clamp(this.vel.x * 0.13, -6, 6);
          foot.to = { x: desired.x + lead, y: this.env.floorY };
          foot.t = 0;
          foot.duration = walking ? 0.17 : 0.2;
          break;
        }
      }
    }
    for (const side of SIDES) {
      const foot = this.feet[side];
      if (foot.stepping) {
        foot.t = Math.min(1, foot.t + dt / foot.duration);
        const e = smoothstep(0, 1, foot.t);
        const lift = Math.sin(Math.PI * foot.t) * (walking ? 5 : 3.5) * this.scale;
        this.pose.feet[side] = { x: foot.from.x + (foot.to.x - foot.from.x) * e, y: foot.from.y + (foot.to.y - foot.from.y) * e - lift };
        if (foot.t >= 1) {
          foot.stepping = false;
          foot.planted = { ...foot.to };
          this.events.step?.(side, foot.planted);
        }
      } else {
        foot.planted.y = this.env.floorY;
        this.pose.feet[side] = { ...foot.planted };
      }
      foot.air.reset(this.pose.feet[side]);
      this.pose.footAngle[side] = mirror > 0 ? 0 : Math.PI;
      this.pose.legBend[side] = mirror;
    }
  }

  private desiredFoot(side: Side): Vec2 {
    return { x: this.root.x + LEGS[side].restFoot.x * this.mirror * this.scale, y: this.env.floorY };
  }

  private footOffset(side: Side): number {
    return Math.abs(this.feet[side].planted.x - this.desiredFoot(side).x);
  }

  private compose(): void {
    const p = this.pose;
    const c = this.ch;
    const breath = Math.sin((this.time / 3.4) * Math.PI * 2) * 0.013;
    p.root = { ...this.root };
    p.rot = this.rot;
    p.facing = c.facing.y;
    p.squash = c.squash.y + breath;
    p.lean = c.lean.y;
    p.headTilt = c.headTilt.y;
    p.lookX = c.lookX.y;
    p.lookY = c.lookY.y;
    p.eyeOpen = c.eyeOpen.y;
    p.eyeCurve = c.eyeCurve.y;
    p.eyeSlant = c.eyeSlant.y;
    p.eyeSize = c.eyeSize.y;
    p.lid = c.lid.y;
    p.lidSlant = c.lidSlant.y;
    p.mouthOpen = Math.max(0, c.mouthOpen.y);
    p.mouthWide = c.mouthWide.y;
    p.smile = c.smile.y;
    p.grip = { L: c.gripL.y, R: c.gripR.y };
    p.spread = { L: c.spreadL.y, R: c.spreadR.y };
    p.hands = { L: this.hands.L.value, R: this.hands.R.value };
    this.geometry = solveCharacter(p, this.deformer);
  }

  /** 当前所有标记强度（供渲染）。 */
  markValues(): Record<MarkId, number> {
    return Object.fromEntries(MARK_IDS.map((m) => [m, Math.max(0, this.marks[m].y)])) as Record<MarkId, number>;
  }
}
