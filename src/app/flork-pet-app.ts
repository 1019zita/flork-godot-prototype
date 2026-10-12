import {
  applyRigCalibration,
  createRigCalibration,
  loadRigManifest,
  toLimbRig,
} from "../assets/rig-manifest";
import { createPhysicsPresets } from "../devtools/physics-tuning/physics-presets";
import { PhysicsTuningPanel } from "../devtools/physics-tuning/physics-tuning-panel";
import { DragPointerController } from "../input/gesture/drag-pointer-controller";
import { BodySpringSolver } from "../physics/body/body-spring-solver";
import { DampedSpringLimbSolver } from "../physics/limbs/damped-spring-limb-solver";
import { FixedStepRunner, type FrameInfo } from "../physics/shared/fixed-step-runner";
import { scale } from "../physics/shared/vector";
import type { PhysicsParameters, Vec2 } from "../physics/shared/types";
import { FlorkRig } from "../render/rig/flork-rig";
import { TauriWindowShell } from "../shell/window/tauri-window-shell";
import type { WindowShell } from "../shell/window/window-shell";

const ZERO: Vec2 = { x: 0, y: 0 };

export class FlorkPetApp {
  private rig!: FlorkRig;
  private limbs!: DampedSpringLimbSolver;
  private bodySpring!: BodySpringSolver;
  private panel: PhysicsTuningPanel | null = null;
  private parameters!: PhysicsParameters;
  private bodyOffset: Vec2 = { ...ZERO };
  private bodyVelocity: Vec2 = { ...ZERO };
  private pointerVelocity: Vec2 = { ...ZERO };
  private dragging = false;
  private lastPointerMoveAt = 0;
  private lastMetricUpdate = 0;
  /** 当前穿透状态（true = 鼠标穿透，false = 可交互）*/
  private isPassthrough = false;


  constructor(private readonly shell: WindowShell = new TauriWindowShell()) {}

  async start(): Promise<void> {
    let manifest = await loadRigManifest("/assets/manifests/flork.rig.json");
    try {
      manifest = applyRigCalibration(manifest, await this.shell.loadRigCalibration());
    } catch (error) {
      console.warn("[rig] Could not load saved anchor calibration", error);
    }

    this.parameters = { ...manifest.physics.parameters };
    this.rig = new FlorkRig(this.requireElement("rig-host"), manifest);
    await this.rig.load();
    this.limbs = new DampedSpringLimbSolver(
      toLimbRig(manifest),
      this.parameters,
      manifest.physics.limbSleep,
      manifest.physics.torso.pivot,
    );
    this.bodySpring = new BodySpringSolver(this.parameters, manifest.physics.torso);

    if (import.meta.env.DEV) {
      document.body.classList.add("dev-mode");
      this.panel = new PhysicsTuningPanel(
        this.requireElement("dev-panel"),
        this.parameters,
        createPhysicsPresets(this.parameters),
        {
          onParameters: (parameters) => this.updateParameters(parameters),
          onReset: (parameters) => this.resetPhysics(parameters),
          onCalibration: (enabled) => this.rig.setCalibrationEnabled(enabled),
          onSaveAnchors: () => this.shell.saveRigCalibration(createRigCalibration(this.rig.getManifest())),
        },
      );
    }

    new DragPointerController(
      this.requireElement("pet-surface"),
      this.rig,
      manifest.physics.pointerSampling,
      {
        getBodyOffset: () => ({ ...this.bodyOffset }),
        onDragStart: (bodyOffset) => {
          this.dragging = true;
          this.applyPassthrough(false); // 拖拽期间确保可交互
          this.bodyOffset = bodyOffset;

          this.bodyVelocity = { ...ZERO };
          this.pointerVelocity = { ...ZERO };
          this.limbs.setBodyMotion(this.bodyOffset, this.bodyVelocity, true);
          this.bodySpring.setBodyVelocity(this.bodyVelocity);
          this.panel?.setStatus("Dragging body");
        },
        onDragMove: (bodyOffset, velocity) => {
          this.bodyOffset = bodyOffset;
          this.bodyVelocity = velocity;
          this.pointerVelocity = velocity;
          this.lastPointerMoveAt = performance.now();
          this.limbs.setBodyMotion(this.bodyOffset, velocity, true);
          this.bodySpring.setBodyVelocity(velocity);
        },
        onDragEnd: (bodyOffset, releaseVelocity) => {
          this.dragging = false;
          this.bodyOffset = bodyOffset;
          this.pointerVelocity = releaseVelocity;
          this.bodyVelocity = { ...ZERO };
          this.limbs.releaseBody(this.bodyOffset);
          this.bodySpring.release();
          // 松手后根据当前位置决定是否恢复穿透
          // （此时指针还在 body 上，通常不穿透）
          this.applyPassthrough(false);
          this.panel?.setStatus(
            `Released at ${Math.hypot(releaseVelocity.x, releaseVelocity.y).toFixed(0)} u/s`,
          );
        },

        onAnchorMove: (anchorId, worldPoint) => {
          this.rig.moveAnchor(anchorId, worldPoint, this.bodyOffset);
          this.limbs.setRig(toLimbRig(this.rig.getManifest()));
          this.limbs.setBodyMotion(this.bodyOffset, ZERO, false);
        },
        onAnchorMoveEnd: () => this.panel?.setStatus("Anchor moved; save when ready"),
      },
    );

    this.requireElement<HTMLButtonElement>("close-window").addEventListener(
      "click",
      () => void this.shell.close(),
    );

    new FixedStepRunner(
      manifest.physics.fixedStep,
      () => this.parameters.timeScale,
      () => !this.limbs.isSleeping() || !this.bodySpring.isSleeping(),
      (dt) => {
        this.bodySpring.step(dt);
        this.limbs.setBodyDeformation(this.bodySpring.pose());
        this.limbs.step(dt);
      },
      (frame) => this.render(frame),
    ).start();

    // ── hit region 穿透切换 ──────────────────────────────────────────
    // 全局监听，对整个 window 生效（包括透明区）。
    // 拖拽期间锁定 ignore=false；非拖拽时根据 hit region 判断。
    window.addEventListener("pointermove", (event) => {
      if (this.dragging) return; // 拖拽期间不切换
      const rigPoint = this.rig.screenToRig(event.clientX, event.clientY);
      const inside = this.rig.isBodyHit(rigPoint, this.bodyOffset);
      this.applyPassthrough(!inside);
    });

    this.panel?.setStatus("Confirmed Soft preset ready");

  }

  /** 只在状态实际变化时才发起 Tauri IPC 调用，减少不必要开销。 */
  private applyPassthrough(ignore: boolean): void {
    if (ignore === this.isPassthrough) return;
    this.isPassthrough = ignore;
    void this.shell.setPassthrough(ignore);
  }

  private updateParameters(parameters: PhysicsParameters): void {
    this.parameters = { ...parameters };
    this.limbs.setParameters(parameters);
    this.bodySpring.setParameters(parameters);
  }


  private resetPhysics(parameters: PhysicsParameters): void {
    this.parameters = { ...parameters };
    this.bodyOffset = { ...ZERO };
    this.bodyVelocity = { ...ZERO };
    this.pointerVelocity = { ...ZERO };
    this.dragging = false;
    this.limbs.setParameters(parameters);
    this.limbs.reset(this.bodyOffset);
    this.bodySpring.setParameters(parameters);
    this.bodySpring.reset();
  }

  private render(frame: FrameInfo): void {
    if (
      this.dragging &&
      performance.now() - this.lastPointerMoveAt > 40 &&
      Math.hypot(this.bodyVelocity.x, this.bodyVelocity.y) > 0.1
    ) {
      this.bodyVelocity = scale(this.bodyVelocity, 0.72);
      this.limbs.setBodyMotion(this.bodyOffset, this.bodyVelocity, true);
      this.bodySpring.setBodyVelocity(this.bodyVelocity);
    }

    const snapshots = this.limbs.snapshots();
    const bodyPose = this.bodySpring.pose();
    this.rig.render(this.bodyOffset, snapshots, bodyPose);

    const now = performance.now();
    if (this.panel && now - this.lastMetricUpdate >= 80) {
      this.lastMetricUpdate = now;
      this.panel.updateMetrics({
        pointerVelocity: this.pointerVelocity,
        bodyVelocity: this.bodyVelocity,
        fps: frame.fps,
        physicsState:
          this.limbs.isSleeping() && this.bodySpring.isSleeping() ? "SLEEP" : "ACTIVE",
        physicsSteps: frame.physicsSteps,
        maxLimbLength: this.rig.maxCurrentLength(snapshots),
        maxTipSpeed: this.rig.currentTipSpeed(snapshots),
        torsoBendDegrees: bodyPose.bendDegrees,
      });
    }
  }

  private requireElement<T extends HTMLElement = HTMLElement>(id: string): T {
    const element = document.querySelector(`#${id}`);
    if (!element) throw new Error(`FlorkPet shell is missing #${id}`);
    return element as T;
  }
}
