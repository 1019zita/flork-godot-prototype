import { DragInput } from "./input/drag-input";
import { FixedStepLoop, type FrameInfo } from "./physics/fixed-step-loop";
import { LimbPhysicsSystem } from "./physics/limb-physics";
import { BodyDeformationSystem } from "./physics/body-deformation";
import { scale } from "./physics/physics-guards";
import type { PhysicsParameters, Vec2 } from "./physics/types";
import { FlorkRig } from "./rig/flork-rig";
import {
  applyRigOverrides,
  createRigOverrides,
  DEFAULT_RIG_MANIFEST,
} from "./rig/prototype-rig-manifest";
import {
  closePrototypeWindow,
  loadRigOverrides,
  saveRigOverrides,
} from "./shell/window-shell";
import { DEFAULT_PARAMETERS } from "./tuning/physics-presets";
import { TuningPanel } from "./tuning/tuning-panel";

const ZERO: Vec2 = { x: 0, y: 0 };

export class PhysicsFeelPrototype {
  private rig!: FlorkRig;
  private physics!: LimbPhysicsSystem;
  private bodyDeformation!: BodyDeformationSystem;
  private panel: TuningPanel | null = null;
  private parameters: PhysicsParameters = { ...DEFAULT_PARAMETERS };
  private bodyOffset: Vec2 = { ...ZERO };
  private bodyVelocity: Vec2 = { ...ZERO };
  private pointerVelocity: Vec2 = { ...ZERO };
  private dragging = false;
  private lastPointerMoveAt = 0;
  private lastMetricUpdate = 0;

  async start(): Promise<void> {
    const rigHost = this.requireElement("rig-host");
    const surface = this.requireElement("pet-surface");
    let manifest = structuredClone(DEFAULT_RIG_MANIFEST);

    try {
      manifest = applyRigOverrides(manifest, await loadRigOverrides());
    } catch (error) {
      console.warn("[rig] Could not load saved prototype anchors", error);
    }

    this.rig = new FlorkRig(rigHost, manifest);
    await this.rig.load();
    this.physics = new LimbPhysicsSystem(manifest, this.parameters);
    this.bodyDeformation = new BodyDeformationSystem(this.parameters);

    if (import.meta.env.DEV) {
      document.body.classList.add("dev-mode");
      this.panel = new TuningPanel(
        this.requireElement("dev-panel"),
        this.parameters,
        {
          onParameters: (parameters) => this.updateParameters(parameters),
          onReset: (parameters) => this.resetPrototype(parameters),
          onCalibration: (enabled) => this.rig.setCalibrationEnabled(enabled),
          onSaveAnchors: () => this.saveAnchors(),
        },
      );
    }

    new DragInput(surface, this.rig, {
      getBodyOffset: () => ({ ...this.bodyOffset }),
      onDragStart: (bodyOffset) => {
        this.dragging = true;
        this.bodyOffset = bodyOffset;
        this.bodyVelocity = { ...ZERO };
        this.pointerVelocity = { ...ZERO };
        this.physics.setBodyMotion(this.bodyOffset, this.bodyVelocity, true);
        this.bodyDeformation.setBodyVelocity(this.bodyVelocity);
        this.panel?.setStatus("Dragging body");
      },
      onDragMove: (bodyOffset, velocity) => {
        this.bodyOffset = bodyOffset;
        this.bodyVelocity = velocity;
        this.pointerVelocity = velocity;
        this.lastPointerMoveAt = performance.now();
        this.physics.setBodyMotion(this.bodyOffset, velocity, true);
        this.bodyDeformation.setBodyVelocity(velocity);
      },
      onDragEnd: (bodyOffset, releaseVelocity) => {
        this.dragging = false;
        this.bodyOffset = bodyOffset;
        this.pointerVelocity = releaseVelocity;
        this.bodyVelocity = { ...ZERO };
        this.physics.releaseBody(this.bodyOffset);
        this.bodyDeformation.release();
        this.panel?.setStatus(
          `Released at ${Math.hypot(releaseVelocity.x, releaseVelocity.y).toFixed(0)} u/s`,
        );
      },
      onAnchorMove: (anchorId, worldPoint) => {
        this.rig.moveAnchor(anchorId, worldPoint, this.bodyOffset);
        const nextManifest = this.rig.getManifest();
        this.physics.setManifest(nextManifest);
        this.physics.setBodyMotion(this.bodyOffset, ZERO, false);
      },
      onAnchorMoveEnd: () => this.panel?.setStatus("Anchor moved; save when ready"),
    });

    this.requireElement<HTMLButtonElement>("close-window").addEventListener(
      "click",
      () => void closePrototypeWindow(),
    );

    new FixedStepLoop(
      () => this.parameters.timeScale,
      () =>
        !this.physics.isSleeping() || !this.bodyDeformation.isSleeping(),
      (dt) => {
        this.bodyDeformation.step(dt);
        this.physics.setBodyDeformation(this.bodyDeformation.pose());
        this.physics.step(dt);
      },
      (frame) => this.render(frame),
    ).start();

    this.panel?.setStatus("Soft preset ready; drag the Flork body");
  }

  private updateParameters(parameters: PhysicsParameters): void {
    this.parameters = { ...parameters };
    this.physics.setParameters(parameters);
    this.bodyDeformation.setParameters(parameters);
  }

  private resetPrototype(parameters: PhysicsParameters): void {
    this.parameters = { ...parameters };
    this.bodyOffset = { ...ZERO };
    this.bodyVelocity = { ...ZERO };
    this.pointerVelocity = { ...ZERO };
    this.dragging = false;
    this.physics.setParameters(parameters);
    this.physics.reset(this.bodyOffset);
    this.bodyDeformation.setParameters(parameters);
    this.bodyDeformation.reset();
  }

  private async saveAnchors(): Promise<string> {
    return saveRigOverrides(createRigOverrides(this.rig.getManifest()));
  }

  private render(frame: FrameInfo): void {
    if (
      this.dragging &&
      performance.now() - this.lastPointerMoveAt > 40 &&
      Math.hypot(this.bodyVelocity.x, this.bodyVelocity.y) > 0.1
    ) {
      this.bodyVelocity = scale(this.bodyVelocity, 0.72);
      this.physics.setBodyMotion(this.bodyOffset, this.bodyVelocity, true);
      this.bodyDeformation.setBodyVelocity(this.bodyVelocity);
    }

    const snapshots = this.physics.snapshots();
    const bodyPose = this.bodyDeformation.pose();
    this.rig.render(this.bodyOffset, snapshots, bodyPose);

    const now = performance.now();
    if (this.panel && now - this.lastMetricUpdate >= 80) {
      this.lastMetricUpdate = now;
      this.panel.updateMetrics({
        pointerVelocity: this.pointerVelocity,
        bodyVelocity: this.bodyVelocity,
        fps: frame.fps,
        physicsState:
          this.physics.isSleeping() && this.bodyDeformation.isSleeping()
            ? "SLEEP"
            : "ACTIVE",
        physicsSteps: frame.physicsSteps,
        maxLimbLength: this.rig.maxCurrentLength(snapshots),
        maxTipSpeed: this.rig.currentTipSpeed(snapshots),
        torsoBendDegrees: bodyPose.bendDegrees,
      });
    }
  }

  private requireElement<T extends HTMLElement = HTMLElement>(id: string): T {
    const element = document.querySelector(`#${id}`);
    if (!element) throw new Error(`Prototype shell is missing #${id}`);
    return element as T;
  }
}
