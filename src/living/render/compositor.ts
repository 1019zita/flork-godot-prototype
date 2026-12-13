import type { Vec2 } from "../core/math";
import type { CharacterMotor } from "../motion/motor";
import { SIDES, type Side } from "../rig/flork-model";
import type { Effects } from "../scene/effects";
import type { Prop } from "../scene/props";
import { LAYOUT, TABLE, type StallScene } from "../scene/stall-scene";
import { CharacterPainter } from "./character-painter";
import type { Sprite, SpriteStore } from "./images";
import { MarksPainter } from "./marks-painter";

/** 世界 → CSS 像素：css = world * scale + offset；设备像素再乘 dpr。 */
export interface View {
  scale: number;
  ox: number;
  oy: number;
  dpr: number;
  /** 画布 CSS 尺寸。 */
  width: number;
  height: number;
}

export type RenderStyle = "ink" | "pixel";

export interface Frame {
  motor: CharacterMotor;
  scene: StallScene;
  effects: Effects;
  time: number;
  debug: boolean;
}

const LENS_ZOOM = 1.75;
const BUBBLE_FONT = '"Segoe Print", "Comic Sans MS", "Bradley Hand", cursive';

function drawSprite(
  ctx: CanvasRenderingContext2D,
  sprite: Sprite | null,
  at: Vec2,
  anchor: Vec2,
  scale: number,
  angle = 0,
  fx = 1,
  alpha = 1,
): void {
  if (!sprite) return;
  ctx.save();
  ctx.translate(at.x, at.y);
  if (angle) ctx.rotate(angle);
  ctx.scale(scale * fx, scale);
  if (alpha < 1) ctx.globalAlpha *= alpha;
  ctx.drawImage(sprite.image, -anchor.x, -anchor.y);
  ctx.restore();
}

/**
 * 场景合成：角色各层与桌子、道具、光束、镜片按深度穿插。
 *
 * 层序（后 → 前）：影子 → 腿 → 身后手臂 → 身体 → 身前手臂 → 桌子/招牌 → 桌上道具 → 光束
 *                  → 伸到桌面上的手臂与手持道具 → 放大镜镜片 → 粒子/漫画标记/气泡 → 调试。
 * 手臂是否“在桌子前”由场景的层级状态决定（手抬过桌沿才切换），所以不会出现手穿过桌面的错误。
 */
export class Compositor {
  readonly painter = new CharacterPainter();
  readonly marks = new MarksPainter();
  style: RenderStyle = "ink";
  pixelSize = 3;

  private readonly lensCanvas = document.createElement("canvas");
  private readonly glowCanvas = document.createElement("canvas");
  private pixelCanvas: HTMLCanvasElement | null = null;

  constructor(
    private readonly canvas: HTMLCanvasElement,
    private readonly sprites: SpriteStore,
  ) {}

  render(view: View, frame: Frame): void {
    const ctx = this.canvas.getContext("2d");
    if (!ctx) return;
    if (this.style === "pixel") {
      const px = this.pixelSize;
      const w = Math.max(1, Math.ceil(view.width / px));
      const h = Math.max(1, Math.ceil(view.height / px));
      if (!this.pixelCanvas) this.pixelCanvas = document.createElement("canvas");
      const buffer = this.pixelCanvas;
      if (buffer.width !== w || buffer.height !== h) {
        buffer.width = w;
        buffer.height = h;
      }
      const bctx = buffer.getContext("2d");
      if (!bctx) return;
      // 像素风：线条抖动关掉（低分辨率下抖动只会变成噪点）。
      const boil = this.painter.style.boil;
      this.painter.style.boil = 0;
      this.draw(bctx, { scale: view.scale / px, ox: view.ox / px, oy: view.oy / px, dpr: 1, width: w, height: h }, frame);
      this.painter.style.boil = boil;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(buffer, 0, 0, w * px * view.dpr, h * px * view.dpr);
      ctx.imageSmoothingEnabled = true;
      return;
    }
    this.draw(ctx, view, frame);
  }

  private draw(ctx: CanvasRenderingContext2D, view: View, frame: Frame): void {
    const { motor, scene, effects, time } = frame;
    const geo = motor.geometry;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, ctx.canvas.width, ctx.canvas.height);
    ctx.setTransform(view.dpr * view.scale, 0, 0, view.dpr * view.scale, view.dpr * view.ox, view.dpr * view.oy);

    const held: Record<Side, Prop | null> = { L: null, R: null };
    for (const prop of Object.values(scene.props)) if (prop.holder) held[prop.holder] = prop;
    const magnifierHand = scene.props.magnifier.holder;

    const drawArm = (side: Side): void => {
      const prop = held[side];
      if (prop) this.drawProp(ctx, prop);
      this.painter.arm(ctx, geo, side, time);
    };

    // 影子：离地越高越小越淡。
    const lift = Math.max(0, LAYOUT.floorY - (motor.root.y + 26.3 * motor.scale));
    const shadowK = Math.max(0, 1 - lift / 160);
    ctx.save();
    ctx.globalAlpha = 0.13 * shadowK;
    ctx.fillStyle = "#1a1a1a";
    ctx.beginPath();
    ctx.ellipse(motor.root.x, LAYOUT.floorY + 1, 24 * (0.5 + 0.5 * shadowK), 3.2 * (0.5 + 0.5 * shadowK), 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // 桌子后面的角色。
    this.painter.legs(ctx, geo, time);
    for (const side of SIDES) if (!scene.handOver[side] && !geo.arms[side].front && side !== magnifierHand) drawArm(side);
    this.painter.body(ctx, geo, time);
    for (const side of SIDES) if (!scene.handOver[side] && geo.arms[side].front && side !== magnifierHand) drawArm(side);

    // 桌子与招牌。
    drawSprite(ctx, this.sprites.get(TABLE.sprite), TABLE.origin, { x: 0, y: 0 }, TABLE.scale);
    drawSprite(ctx, this.sprites.get("sign"), LAYOUT.sign.at, LAYOUT.sign.base, LAYOUT.sign.scale);

    // 桌上的道具。
    for (const prop of Object.values(scene.props)) if (!prop.holder) this.drawProp(ctx, prop);

    // 手电光束。
    const beam = scene.beam();
    if (beam) {
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      const grad = ctx.createRadialGradient(beam.origin.x, beam.origin.y, 1, beam.origin.x, beam.origin.y, beam.length);
      grad.addColorStop(0, "rgba(255, 246, 196, 0.55)");
      grad.addColorStop(1, "rgba(255, 246, 196, 0)");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.moveTo(beam.origin.x, beam.origin.y);
      ctx.arc(beam.origin.x, beam.origin.y, beam.length, beam.angle - beam.halfAngle, beam.angle + beam.halfAngle);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    // 伸到桌面上的手臂（以及手里的道具）。
    for (const side of SIDES) if (scene.handOver[side] && side !== magnifierHand) drawArm(side);

    // 放大镜：先截取镜片后面的画面，再画镜子，再把放大的画面嵌进镜片，最后画握着它的手。
    if (magnifierHand) {
      const magnifier = scene.props.magnifier;
      const lens = magnifier.point("lens");
      const radius = (magnifier.spec.lensRadius ?? 60) * magnifier.spec.scale;
      const snapshot = this.captureLens(ctx, view, lens, radius / LENS_ZOOM);
      this.drawProp(ctx, magnifier);
      if (snapshot) {
        ctx.save();
        ctx.beginPath();
        ctx.arc(lens.x, lens.y, radius * 0.86, 0, Math.PI * 2);
        ctx.clip();
        ctx.fillStyle = "#fbfdf8";
        ctx.fill();
        ctx.drawImage(snapshot, lens.x - radius, lens.y - radius, radius * 2, radius * 2);
        // 玻璃高光。
        ctx.globalAlpha = 0.55;
        ctx.strokeStyle = "#ffffff";
        ctx.lineCap = "round";
        ctx.lineWidth = radius * 0.12;
        ctx.beginPath();
        ctx.arc(lens.x, lens.y, radius * 0.62, Math.PI * 1.08, Math.PI * 1.38);
        ctx.stroke();
        ctx.restore();
      }
      this.painter.arm(ctx, geo, magnifierHand, time);
    }

    // 粒子、漫画标记、气泡。
    for (const p of effects.particles) {
      if (p.age < 0) continue;
      const sprite = this.sprites.get(p.sprite);
      if (!sprite) continue;
      const fade = 1 - p.age / p.life;
      drawSprite(ctx, sprite, p.pos, { x: sprite.width / 2, y: sprite.height / 2 }, p.size / sprite.width, p.angle, 1, fade);
    }
    this.marks.paint(ctx, geo, motor.markValues(), time);
    this.drawBubble(ctx, frame);

    if (frame.debug) this.drawDebug(ctx, frame);
  }

  private drawProp(ctx: CanvasRenderingContext2D, prop: Prop): void {
    const sprite = prop.sprite;
    if (!sprite) return;
    drawSprite(ctx, sprite, prop.pos, prop.spec.grip, prop.spec.scale, prop.angle, prop.fx);
    const glow = prop.glow.y;
    if (glow > 0.02) {
      // 光透进石头：用石头自身的 alpha 做遮罩，叠一层翠绿的径向光。
      const c = this.glowCanvas;
      const w = Math.ceil(sprite.width / 2);
      const h = Math.ceil(sprite.height / 2);
      if (c.width !== w || c.height !== h) {
        c.width = w;
        c.height = h;
      }
      const g = c.getContext("2d");
      if (!g) return;
      g.globalCompositeOperation = "source-over";
      g.clearRect(0, 0, w, h);
      g.drawImage(sprite.image, 0, 0, w, h);
      g.globalCompositeOperation = "source-in";
      const center = prop.spec.points.center ?? prop.spec.grip;
      const grad = g.createRadialGradient(center.x / 2, center.y / 2, 2, center.x / 2, center.y / 2, w * 0.55);
      grad.addColorStop(0, "rgba(120, 255, 170, 0.95)");
      grad.addColorStop(0.55, "rgba(60, 200, 120, 0.55)");
      grad.addColorStop(1, "rgba(40, 150, 90, 0)");
      g.fillStyle = grad;
      g.fillRect(0, 0, w, h);
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      ctx.globalAlpha = Math.min(1, glow) * 0.8;
      ctx.translate(prop.pos.x, prop.pos.y);
      ctx.rotate(prop.angle);
      ctx.scale(prop.spec.scale * prop.fx * 2, prop.spec.scale * 2);
      ctx.drawImage(c, -prop.spec.grip.x / 2, -prop.spec.grip.y / 2);
      ctx.restore();
    }
  }

  /** 从当前画布截取以 `center` 为圆心、半径 `radius`（世界单位）的区域。 */
  private captureLens(ctx: CanvasRenderingContext2D, view: View, center: Vec2, radius: number): HTMLCanvasElement | null {
    const k = view.scale * view.dpr;
    const sx = (center.x * view.scale + view.ox) * view.dpr - radius * k;
    const sy = (center.y * view.scale + view.oy) * view.dpr - radius * k;
    const size = Math.max(2, Math.round(radius * 2 * k));
    const c = this.lensCanvas;
    if (c.width !== size || c.height !== size) {
      c.width = size;
      c.height = size;
    }
    const g = c.getContext("2d");
    if (!g) return null;
    g.clearRect(0, 0, size, size);
    g.drawImage(ctx.canvas, sx, sy, size, size, 0, 0, size, size);
    return c;
  }

  private drawBubble(ctx: CanvasRenderingContext2D, frame: Frame): void {
    const bubble = frame.effects.bubble;
    if (!bubble) return;
    const pop = Math.max(0, bubble.pop.y);
    if (pop < 0.02) return;
    const head = frame.motor.geometry.head.top;
    const tip = { x: head.x + 12, y: head.y - 4 };
    if (bubble.sprite) {
      const sprite = this.sprites.get(bubble.sprite);
      if (!sprite) return;
      // 贴图气泡的尾巴在左下角：把尾尖对准头顶右上方，从尾尖处弹出。
      const anchor = { x: sprite.width * 0.22, y: sprite.height * 0.92 };
      drawSprite(ctx, sprite, tip, anchor, 0.12 * pop);
      return;
    }
    if (!bubble.text) return;
    ctx.save();
    ctx.translate(tip.x, tip.y);
    ctx.scale(pop, pop);
    ctx.font = `9px ${BUBBLE_FONT}`;
    const w = Math.max(18, ctx.measureText(bubble.text).width + 10);
    const h = 15;
    ctx.lineWidth = 1.2;
    ctx.strokeStyle = "#17171a";
    ctx.fillStyle = "#fffdf6";
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(4, -6);
    ctx.lineTo(10, -6);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    ctx.roundRect(-2, -6 - h, w, h, 7);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#fffdf6";
    ctx.fillRect(3, -7.4, 7.5, 2.2);
    ctx.fillStyle = "#17171a";
    ctx.textBaseline = "middle";
    ctx.fillText(bubble.text, 3, -6 - h / 2 + 0.5);
    ctx.restore();
  }

  private drawDebug(ctx: CanvasRenderingContext2D, frame: Frame): void {
    const { motor, scene } = frame;
    const geo = motor.geometry;
    ctx.save();
    ctx.lineWidth = 0.5;
    ctx.strokeStyle = "rgba(220, 40, 60, 0.8)";
    ctx.beginPath();
    geo.contour.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y)));
    ctx.closePath();
    ctx.stroke();
    ctx.strokeStyle = "rgba(40, 120, 220, 0.8)";
    ctx.beginPath();
    LAYOUT.tabletop.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y)));
    ctx.closePath();
    ctx.stroke();
    ctx.setLineDash([2, 2]);
    ctx.beginPath();
    ctx.moveTo(0, LAYOUT.backEdgeY);
    ctx.lineTo(400, LAYOUT.backEdgeY);
    ctx.moveTo(0, LAYOUT.floorY);
    ctx.lineTo(400, LAYOUT.floorY);
    ctx.stroke();
    ctx.setLineDash([]);
    for (const side of SIDES) {
      const goal = motor.handTarget(side);
      const track = motor.handTrackPoint(side);
      ctx.strokeStyle = scene.handOver[side] ? "rgba(20, 160, 80, 0.9)" : "rgba(160, 80, 20, 0.9)";
      ctx.beginPath();
      ctx.moveTo(goal.x - 2, goal.y - 2);
      ctx.lineTo(goal.x + 2, goal.y + 2);
      ctx.moveTo(goal.x + 2, goal.y - 2);
      ctx.lineTo(goal.x - 2, goal.y + 2);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(track.x, track.y, 1.4, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.fillStyle = "rgba(220, 40, 60, 0.9)";
    for (const prop of Object.values(scene.props)) {
      ctx.beginPath();
      ctx.arc(prop.pos.x, prop.pos.y, 1.1, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }
}
