import { isTauri } from "@tauri-apps/api/core";
import { Brain } from "../behavior/brain";
import { clamp, distance, distanceToPolyline, pointInPolygon, type Vec2 } from "../core/math";
import { Rng } from "../core/random";
import { DevPanel } from "../devtools/dev-panel";
import type { ActorContext } from "../motion/action-library";
import { CharacterMotor } from "../motion/motor";
import { Compositor, type View } from "../render/compositor";
import { SpriteStore, spriteHit } from "../render/images";
import { GROUND_OFFSET, SIDES } from "../rig/flork-model";
import { LIVING_SPRITES } from "../scene/assets";
import { Effects } from "../scene/effects";
import { LAYOUT, StallScene, WORLD } from "../scene/stall-scene";
import { BrowserWindowShell } from "../../shell/window/browser-window-shell";
import { PassthroughController } from "../../shell/window/passthrough-controller";
import { TauriWindowShell } from "../../shell/window/tauri-window-shell";
import type { WindowShell } from "../../shell/window/window-shell";

/** 固定步长：120 Hz。渲染频率与模拟解耦，慢放/掉帧都不改变运动结果。 */
const STEP = 1 / 120;
const CLICK_SLOP_PX = 5;

type PointerTarget = "flork" | "table" | "none";

interface PointerState {
  id: number;
  target: PointerTarget;
  startClient: Vec2;
  startWorld: Vec2;
  dragging: boolean;
}

/**
 * Living Rig 桌宠应用：固定步长模拟 + 画布渲染 + 复用 Phase 1 已验收的窗口外壳（整窗穿透、光标流、托盘）。
 */
export class LivingApp {
  private canvas!: HTMLCanvasElement;
  private view: View = { scale: 2.6, ox: 0, oy: 0, dpr: 1, width: 0, height: 0 };
  private readonly sprites = new SpriteStore();
  private scene!: StallScene;
  private motor!: CharacterMotor;
  private effects!: Effects;
  private brain!: Brain;
  private compositor!: Compositor;
  private shell!: WindowShell;
  private passthrough: PassthroughController | null = null;
  private panel: DevPanel | null = null;

  private time = 0;
  private acc = 0;
  private last = 0;
  private slowmo = 1;
  private debug = false;
  private zoom = 1;

  private cursor: Vec2 | null = null;
  private cursorMovedAt = Number.NEGATIVE_INFINITY;
  private cursorSampleAt = 0;
  private cursorSpeed = 0;
  private pointer: PointerState | null = null;
  private fps = 0;

  constructor(private readonly host: HTMLElement) {}

  async start(): Promise<void> {
    const params = new URLSearchParams(location.search);
    const tauri = isTauri();
    if (!tauri) document.body.classList.add("browser-preview");
    this.zoom = Number(params.get("zoom") ?? "1") || 1;
    this.debug = params.has("debug");

    this.canvas = document.createElement("canvas");
    this.canvas.className = "stage";
    this.host.appendChild(this.canvas);
    this.resize();
    window.addEventListener("resize", () => this.resize());

    await this.sprites.loadAll(LIVING_SPRITES);

    const seed = Number(params.get("seed") ?? "20261213") || 20261213;
    const rng = new Rng(seed);
    this.scene = new StallScene();
    this.scene.attachSprites(this.sprites);
    this.motor = new CharacterMotor(
      this.scene.environment(),
      { x: LAYOUT.homeX, y: LAYOUT.floorY - GROUND_OFFSET },
      { facing: 1, seed },
    );
    this.effects = new Effects(rng);
    const ctx: ActorContext = { motor: this.motor, scene: this.scene, effects: this.effects, rng };
    this.brain = new Brain(ctx);
    this.brain.autonomy = !params.has("still");
    this.motor.events.landed = (impact, at) => {
      this.effects.puff({ x: at.x, y: LAYOUT.floorY }, Math.min(1.5, impact / 600));
      this.brain.landed(impact);
    };
    this.compositor = new Compositor(this.canvas, this.sprites);
    if (params.get("style") === "pixel") this.compositor.style = "pixel";

    this.bindPointer();

    this.shell = tauri ? new TauriWindowShell() : new BrowserWindowShell();
    await this.shell.onCursorMoved((p) => this.onCursor(p.x, p.y));
    if (tauri) {
      this.passthrough = new PassthroughController({
        shell: this.shell,
        isInteractive: (x, y, pad) => this.isInteractive(x, y, pad),
      });
      await this.passthrough.start();
    }

    const devRoot = document.querySelector<HTMLElement>("#living-dev");
    if (devRoot && (import.meta.env.DEV || params.has("dev")) && !params.has("nodev")) {
      this.panel = new DevPanel(devRoot, {
        onExpression: (id) => {
          this.brain.runner.cancel();
          this.motor.clearOverrides();
          this.motor.setExpression(id);
        },
        onAction: (name) => this.brain.perform(name),
        toggles: [
          { label: "自主行为", get: () => this.brain.autonomy, set: (v) => (this.brain.autonomy = v) },
          { label: "调试叠加", get: () => this.debug, set: (v) => (this.debug = v) },
          {
            label: "像素风",
            get: () => this.compositor.style === "pixel",
            set: (v) => (this.compositor.style = v ? "pixel" : "ink"),
          },
          {
            label: "线条沸腾",
            get: () => this.compositor.painter.style.boil > 0,
            set: (v) => (this.compositor.painter.style.boil = v ? 0.16 : 0),
          },
          { label: "慢放 ¼", get: () => this.slowmo < 1, set: (v) => (this.slowmo = v ? 0.25 : 1) },
        ],
        readout: () => this.readout(),
      });
    }

    if (import.meta.env.DEV) (window as unknown as { __living: LivingApp }).__living = this;

    this.last = performance.now();
    requestAnimationFrame(this.frame);
  }

  // ------------------------------------------------------------------
  // 主循环
  // ------------------------------------------------------------------

  private readonly frame = (now: number): void => {
    const real = Math.min(0.1, Math.max(0, (now - this.last) / 1000));
    this.last = now;
    if (real > 0) this.fps += (1 / real - this.fps) * 0.05;
    this.acc += real * this.slowmo;
    while (this.acc >= STEP) {
      this.step(STEP);
      this.acc -= STEP;
    }
    this.compositor.render(this.view, {
      motor: this.motor,
      scene: this.scene,
      effects: this.effects,
      time: this.time,
      debug: this.debug,
    });
    this.panel?.update(now);
    requestAnimationFrame(this.frame);
  };

  /** 推进一个固定步长（也供测试/调试直接调用）。 */
  step(dt: number): void {
    this.time += dt;
    const cursorIdle = this.time - this.cursorMovedAt;
    if (cursorIdle > 0.08) this.cursorSpeed *= Math.exp(-dt * 10);
    const head = this.motor.geometry.head;
    const overHead =
      this.pointer === null &&
      this.cursor !== null &&
      distance(this.cursor, head.center) < 22 &&
      this.cursor.y < head.center.y + 10;
    this.brain.update(dt, { cursor: this.cursor, cursorIdle, cursorSpeed: this.cursorSpeed, overHead });
    this.motor.step(dt);
    this.scene.update(dt, this.motor);
    this.effects.update(dt);
  }

  // ------------------------------------------------------------------
  // 视图与坐标
  // ------------------------------------------------------------------

  private resize(): void {
    const width = window.innerWidth;
    const height = window.innerHeight;
    const dpr = window.devicePixelRatio || 1;
    this.canvas.width = Math.round(width * dpr);
    this.canvas.height = Math.round(height * dpr);
    const scale = Math.min(width / WORLD.width, height / WORLD.height) * this.zoom;
    this.view = {
      scale,
      ox: (width - WORLD.width * scale) / 2,
      oy: height - WORLD.height * scale - Math.max(0, (height - WORLD.height * scale) * 0.25),
      dpr,
      width,
      height,
    };
  }

  private toWorld(clientX: number, clientY: number): Vec2 {
    return { x: (clientX - this.view.ox) / this.view.scale, y: (clientY - this.view.oy) / this.view.scale };
  }

  // ------------------------------------------------------------------
  // 命中测试（鼠标穿透只在角色/桌子/道具的真实轮廓上关闭）
  // ------------------------------------------------------------------

  private hitFlork(p: Vec2, pad: number): boolean {
    const geo = this.motor.geometry;
    if (pointInPolygon(p, geo.contour)) return true;
    if (pad > 0 && distanceToPolyline(p, geo.contour, true) < pad) return true;
    const limbPad = geo.lineWidth * 0.5 + pad + 2;
    for (const side of SIDES) {
      if (distanceToPolyline(p, geo.arms[side].points) < limbPad) return true;
      if (distanceToPolyline(p, geo.legs[side].points) < limbPad) return true;
    }
    for (const prop of Object.values(this.scene.props)) {
      if (!prop.holder || !prop.sprite) continue;
      const local = prop.toImage(p);
      if (spriteHit(prop.sprite, local.x, local.y, pad / prop.spec.scale)) return true;
    }
    return false;
  }

  /** 按深度从前往后判定点中了什么。 */
  private pick(p: Vec2, pad: number): PointerTarget {
    const geo = this.motor.geometry;
    const limbPad = geo.lineWidth * 0.5 + pad + 2;
    for (const side of SIDES) {
      if (this.scene.handOver[side] && distanceToPolyline(p, geo.arms[side].points) < limbPad) return "flork";
    }
    if (this.scene.hitProp(p, pad) || this.scene.hitTable(p, pad) || this.scene.hitSign(p, pad)) return "table";
    if (this.hitFlork(p, pad)) return "flork";
    return "none";
  }

  private isInteractive(clientX: number, clientY: number, padPx: number): boolean {
    const rect = this.panel?.rect();
    if (rect && clientX >= rect.left - padPx && clientX <= rect.right + padPx && clientY >= rect.top - padPx && clientY <= rect.bottom + padPx) {
      return true;
    }
    if (!this.motor) return false;
    return this.pick(this.toWorld(clientX, clientY), padPx / this.view.scale) !== "none";
  }

  // ------------------------------------------------------------------
  // 输入
  // ------------------------------------------------------------------

  private onCursor(clientX: number, clientY: number): void {
    const world = this.toWorld(clientX, clientY);
    const now = this.time;
    if (this.cursor) {
      const moved = distance(world, this.cursor);
      const dt = Math.max(1 / 240, now - this.cursorSampleAt);
      if (moved > 0.15) {
        this.cursorSpeed += (moved / dt - this.cursorSpeed) * 0.35;
        this.cursorMovedAt = now;
      }
    } else {
      this.cursorMovedAt = now;
    }
    this.cursorSampleAt = now;
    this.cursor = world;
  }

  private bindPointer(): void {
    const canvas = this.canvas;
    canvas.addEventListener("pointerdown", (event) => {
      if (event.button !== 0) return;
      const world = this.toWorld(event.clientX, event.clientY);
      const target = this.pick(world, 0);
      if (target === "table") {
        if (isTauri()) {
          void import("@tauri-apps/api/window").then(({ getCurrentWindow }) => getCurrentWindow().startDragging());
        }
        return;
      }
      if (target !== "flork") return;
      canvas.setPointerCapture(event.pointerId);
      this.pointer = {
        id: event.pointerId,
        target,
        startClient: { x: event.clientX, y: event.clientY },
        startWorld: world,
        dragging: false,
      };
      this.passthrough?.setDragging(true);
    });

    canvas.addEventListener("pointermove", (event) => {
      this.onCursor(event.clientX, event.clientY);
      const pointer = this.pointer;
      if (!pointer || pointer.id !== event.pointerId) return;
      const world = this.toWorld(event.clientX, event.clientY);
      if (!pointer.dragging) {
        const moved = Math.hypot(event.clientX - pointer.startClient.x, event.clientY - pointer.startClient.y);
        if (moved < CLICK_SLOP_PX) return;
        pointer.dragging = true;
        this.brain.grabbed(pointer.startWorld);
      }
      // 指针捕获后坐标可以越出窗口；抓点限制在可见世界内，角色不会被拖出视野。
      this.motor.dragTo({
        x: clamp(world.x, 2, WORLD.width - 2),
        y: clamp(world.y, 2, WORLD.height - 2),
      });
    });

    const finish = (event: PointerEvent, cancelled: boolean): void => {
      const pointer = this.pointer;
      if (!pointer || pointer.id !== event.pointerId) return;
      this.pointer = null;
      this.passthrough?.setDragging(false);
      if (pointer.dragging) this.brain.released();
      else if (!cancelled) this.brain.poke(this.toWorld(event.clientX, event.clientY));
    };
    canvas.addEventListener("pointerup", (event) => finish(event, false));
    canvas.addEventListener("pointercancel", (event) => finish(event, true));
  }

  private readout(): string {
    const m = this.motor;
    const r = m.handError("R");
    const l = m.handError("L");
    return [
      `fps ${this.fps.toFixed(0)}  step 120Hz  ×${this.slowmo}`,
      `state ${this.brain.state}  mode ${m.mode}`,
      `expr ${m.expression.id}  facing ${m.channel("facing").toFixed(2)}`,
      `root ${m.root.x.toFixed(1)}, ${m.root.y.toFixed(1)}  rot ${m.rot.toFixed(2)}`,
      `hand L ${l.distance.toFixed(1)}${this.scene.handOver.L ? " ▲桌前" : ""}  R ${r.distance.toFixed(1)}${this.scene.handOver.R ? " ▲桌前" : ""}`,
      `cursor ${this.cursor ? `${this.cursor.x.toFixed(0)}, ${this.cursor.y.toFixed(0)}` : "—"}  v ${this.cursorSpeed.toFixed(0)}`,
    ].join("\n");
  }
}
