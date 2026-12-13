import { BossStateController } from "../animation/boss-states/boss-state-controller";
import { CANONICAL_BASELINE } from "../animation/boss-states/boss-state-schema";
import { SceneLayoutEditor } from "../devtools/scene-layout-editor/scene-layout-editor";
import { isTauri } from "@tauri-apps/api/core";
import { AnimationDirector } from "../animation/animation-director";
import { AttachmentPoints } from "../animation/attachment-points";
import { CharacterRig } from "../animation/character-rig";
import { AnimationPlayground } from "../devtools/animation-playground/animation-playground";
import { WorkshopScene } from "../render/workshop/workshop-scene";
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
import { PassthroughController } from "../shell/window/passthrough-controller";
import { BrowserWindowShell } from "../shell/window/browser-window-shell";
import { TauriWindowShell } from "../shell/window/tauri-window-shell";
import type { WindowShell } from "../shell/window/window-shell";



const ZERO: Vec2 = { x: 0, y: 0 };

export class FlorkPetApp {
  private readonly shell: WindowShell;
  private rig!: FlorkRig;
  private scene!: WorkshopScene;
  private animationDirector!: AnimationDirector;
  private limbs!: DampedSpringLimbSolver;
  private bodySpring!: BodySpringSolver;
  private panel: PhysicsTuningPanel | null = null;
  private animationPlayground: AnimationPlayground | null = null;
  private layoutEditor: SceneLayoutEditor | null = null;
  private bossStateController!: BossStateController;
  private characterTransform = { ...CANONICAL_BASELINE.objects.character };
  private isLayoutEditMode = false;
  private parameters!: PhysicsParameters;
  private bodyOffset: Vec2 = { ...ZERO };
  private bodyVelocity: Vec2 = { ...ZERO };
  private pointerVelocity: Vec2 = { ...ZERO };
  private dragging = false;
  private lastPointerMoveAt = 0;
  private lastMetricUpdate = 0;
  private passthrough!: PassthroughController;
  private rigReady = false;
  private uiRects: DOMRect[] | null = null;
  private uiRectsMeasuredAt = Number.NEGATIVE_INFINITY;
  constructor(shell?: WindowShell) {
    this.shell = shell ?? (isTauri() ? new TauriWindowShell() : new BrowserWindowShell());
  }

  async start(): Promise<void> {
    this.passthrough = new PassthroughController({
      shell: this.shell,
      isInteractive: this.isPointerInteractive,
    });
    await this.passthrough.start();

    let manifest = await loadRigManifest("/assets/manifests/flork.rig.json");
    try {
      manifest = applyRigCalibration(manifest, await this.shell.loadRigCalibration());
    } catch (error) {
      console.warn("[rig] Could not load saved anchor calibration", error);
    }

    this.parameters = { ...manifest.physics.parameters };
    this.rig = new FlorkRig(this.requireElement("rig-host"), manifest);
    await this.rig.load();
    this.scene = new WorkshopScene(this.requireElement<SVGSVGElement>("flork__rig"));
    this.scene.mount();
    const character = new CharacterRig(this.requireElement("rig-host"));
    const attachments = new AttachmentPoints(character, this.scene);
    this.animationDirector = new AnimationDirector({
      character,
      attachments,
      scene: this.scene,
    });
    this.rigReady = true;
    this.limbs = new DampedSpringLimbSolver(
      toLimbRig(manifest),
      this.parameters,
      manifest.physics.limbSleep,
      manifest.physics.torso.pivot,
    );
    this.bodySpring = new BodySpringSolver(this.parameters, manifest.physics.torso);
    this.scene.applyLayout(CANONICAL_BASELINE);
    this.bossStateController = new BossStateController({
      scene: this.scene, character, attachments, director: this.animationDirector,
      baseline: CANONICAL_BASELINE,
      getCharacterTransform: () => ({ ...this.characterTransform }),
      setCharacterTransform: (transform) => {
        this.characterTransform = { ...transform };
        // Update the scene matrices before solving a state's grip anchors.
        this.rig.render(this.bodyOffset, this.limbs.snapshots(), this.bodySpring.pose(), transform);
      },
    });
    this.rig.render(this.bodyOffset, this.limbs.snapshots(), this.bodySpring.pose(), this.characterTransform);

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
    if (import.meta.env.DEV) {
      this.layoutEditor = new SceneLayoutEditor({
        root: this.requireElement("layout-editor-panel"),
        scene: this.scene,
        shell: this.shell,
        getCharacterTransform: () => ({ ...this.characterTransform }),
        setCharacterTransform: (t) => {
          this.characterTransform = { ...t };
        },
        onLayoutChange: (layout) => {
          this.characterTransform = { ...layout.objects.character };
          this.bossStateController.setBaseline(layout);
        },
        onEditModeToggle: (enabled) => {
          this.isLayoutEditMode = enabled;
          this.passthrough.setDragging(enabled);
        },
      });
      await this.layoutEditor.loadInitialLayout(CANONICAL_BASELINE);

      this.animationPlayground = new AnimationPlayground(
        this.requireElement("animation-playground"),
        this.animationDirector,
        {
          onToggleLayoutEditor: () => {
            if (this.bossStateController.currentState !== "custom") this.bossStateController.reset();
            if (this.layoutEditor) {
              this.layoutEditor.setEditMode(!this.layoutEditor.isInEditMode());
            }
          },
          bossStateController: this.bossStateController,
        },
      );
    }
    const requestedState = new URLSearchParams(location.search).get("state");
    if (import.meta.env.DEV && requestedState) {
      this.bossStateController.apply(requestedState);
    } else {
      this.animationDirector.play("idle");
    }

    new DragPointerController(
      this.requireElement("pet-surface"),
      this.rig,
      manifest.physics.pointerSampling,
      {
        getBodyOffset: () => ({ ...this.bodyOffset }),
        onDragStart: (bodyOffset) => {
          if (this.isLayoutEditMode) return;
          this.dragging = true;
          this.passthrough.setDragging(true);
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
          this.passthrough.setDragging(false);
          this.bodyOffset = bodyOffset;
          this.pointerVelocity = releaseVelocity;
          this.bodyVelocity = { ...ZERO };
          this.limbs.releaseBody(this.bodyOffset);
          this.bodySpring.release();
          this.panel?.setStatus(
            `Released at ${Math.hypot(releaseVelocity.x, releaseVelocity.y).toFixed(0)} u/s`,
          );
        },
        onAnchorMove: (anchorId, worldPoint) => {
          // 标定拖拽没有独立的 start 回调，在移动时顺带锁定可交互状态。
          this.passthrough.setDragging(true);
          this.rig.moveAnchor(anchorId, worldPoint, this.bodyOffset);
          this.limbs.setRig(toLimbRig(this.rig.getManifest()));
          this.limbs.setBodyMotion(this.bodyOffset, ZERO, false);
        },
        onAnchorMoveEnd: () => {
          this.passthrough.setDragging(false);
          this.panel?.setStatus("Anchor moved; save when ready");
        },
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

    // 窗口尺寸或 DPI 变化会改变 CSS 布局，缓存的 UI 命中矩形随之失效。
    window.addEventListener("resize", () => {
      this.uiRects = null;
    });

    this.panel?.setStatus("Confirmed Soft preset ready");
  }

  /**
   * 窗口内必须保持可交互的 UI 区域：titlebar、dev 调参面板和动画 Playground。
   * dev 面板在启动后才显示，所以按秒重测，避免首次采样早于面板布局时缓存空矩形。
   */
  private uiHitRects(): DOMRect[] {
    const now = performance.now();
    if (this.uiRects === null || now - this.uiRectsMeasuredAt >= 1000) {
      this.uiRectsMeasuredAt = now;
      this.uiRects = [
        this.requireElement("titlebar"),
        this.requireElement("dev-panel"),
        this.requireElement("animation-playground"),
        this.requireElement("layout-editor-panel"),
      ]
        .map((element) => element.getBoundingClientRect())
        .filter((rect) => rect.width > 0 && rect.height > 0);
    }
    return this.uiRects;
  }

  /** 光标是否落在可交互区域内（rig body ellipse 或窗口 UI）；`padding` 为外扩像素。 */
  private isPointerInteractive = (clientX: number, clientY: number, padding: number): boolean => {
    if (this.rigReady) {
      const point = this.rig.screenToRig(clientX, clientY);
      if (this.rig.isBodyHit(point, this.bodyOffset, padding)) return true;
    }
    return this.uiHitRects().some(
      (rect) =>
        clientX >= rect.left - padding &&
        clientX <= rect.right + padding &&
        clientY >= rect.top - padding &&
        clientY <= rect.bottom + padding,
    );
  };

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
    this.passthrough.setDragging(false);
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
    this.rig.render(this.bodyOffset, snapshots, bodyPose, this.characterTransform);
    this.animationDirector.tick();
    this.animationPlayground?.update(this.animationDirector.snapshot());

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

  private requireElement<T extends Element = HTMLElement>(id: string): T {
    const element = document.querySelector(`#${id}`);
    if (!element) throw new Error(`FlorkPet shell is missing #${id}`);
    return element as T;
  }
}
