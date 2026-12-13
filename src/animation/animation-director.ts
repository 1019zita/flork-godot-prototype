import { gsap } from "gsap";
import { AnimationRegistry, type AnimationContext, type AnimationName } from "./animation-registry";
import { JointController } from "./joint-controller";
import type { AttachmentPoints, PropState } from "./attachment-points";
import { REST_CURVE_POSE, type CharacterRig, type CurvePose } from "./character-rig";
import { buildInspectFlashlightChain } from "./chains/inspect-flashlight-chain";
import { buildCuttingSegments } from "./chains/cutting-stone-chain";
import { buildMarkThenCutChain, MARK_CUT_TIMING } from "./chains/chain-mark-cut";
import { hideChainOverlays } from "./chains/chain-fx";
import { applyPropStorage, type StowableProp } from "./chains/prop-storage";
import type { WorkshopObjectId, WorkshopScene } from "../render/workshop/workshop-scene";

const IDLE_CYCLE_SECONDS = 1.6;

/** Props each chain owns (reset before play; tweens killed on switch). */
const CHAIN_STOW: Partial<Record<DirectorAction, StowableProp[]>> = {
  chain_inspect_flashlight: ["flashlight"],
  chain_cutting_stone: ["stone_cutter"],
  chain_mark_then_cut: ["stone_cutter", "magnifier"],
};

const CHAIN_PROPS: Partial<Record<DirectorAction, WorkshopObjectId[]>> = {
  chain_inspect_flashlight: ["flashlight", "raw_stone"],
  chain_cutting_stone: ["raw_stone", "stone_cutter"],
  chain_mark_then_cut: ["marker", "raw_stone", "stone_cutter"],
};

export type AnimationState =
  | "idle"
  | "playing"
  | "reached"
  | "contact"
  | "holding"
  | "placed"
  | "reset"
  | "cancelled";

export type DirectorAction = AnimationName | "reset";

export interface AnimationSnapshot {
  state: AnimationState;
  action: DirectorAction;
  progress: number;
  time: number;
  duration: number;
  speed: number;
  binding: string;
  propState: PropState;
  isPaused: boolean;
  looping: boolean;
}

export type AnimationSnapshotListener = (snapshot: AnimationSnapshot) => void;

export interface AnimationDirectorOptions {
  character: CharacterRig;
  attachments: AttachmentPoints;
  scene: WorkshopScene;
  registry?: AnimationRegistry;
}

export class AnimationDirector {
  readonly registry: AnimationRegistry;
  private readonly context: AnimationContext;
  private readonly listeners = new Set<AnimationSnapshotListener>();
  private activeTimeline: gsap.core.Timeline | null = null;
  private state: AnimationState = "reset";
  private action: DirectorAction = "reset";
  private speed = 1.0;

  constructor(options: AnimationDirectorOptions) {
    this.registry = options.registry ?? new AnimationRegistry();
    this.context = {
      character: options.character,
      joints: new JointController(options.character),
      attachments: options.attachments,
      scene: options.scene,
    };
    this.registerDefaultAnimations();
  }

  play(name: AnimationName): void {
    this.stopCurrent();
    this.prepareFor(name);

    const timeline = gsap.timeline({
      paused: true,
      defaults: { overwrite: "auto" },
    });
    timeline.timeScale(this.speed);
    this.activeTimeline = timeline;
    this.action = name;
    this.state = name === "idle" ? "idle" : "playing";

    timeline.eventCallback("onUpdate", () => {
      this.context.attachments.sync();
      this.notify();
    });

    timeline.eventCallback("onComplete", () => {
      this.state = this.completedState(name);
      this.notify();
    });

    this.registry.get(name).build(timeline, this.context);
    timeline.play(0);
    this.notify();
  }

  pause(): void {
    if (this.activeTimeline) {
      this.activeTimeline.pause();
      this.notify();
    }
  }

  resume(): void {
    if (this.activeTimeline) {
      this.activeTimeline.resume();
      this.notify();
    }
  }

  seek(progress: number): void {
    if (this.activeTimeline) {
      const clamped = Math.max(0, Math.min(1, progress));
      if (this.isLooping()) {
        // Looping timelines have infinite totalDuration; seek within one iteration.
        const dur = this.activeTimeline.duration();
        this.activeTimeline.time(clamped >= 1 ? 0 : clamped * dur);
      } else {
        this.activeTimeline.progress(clamped);
      }
      this.context.attachments.sync();
      this.notify();
    }
  }

  /** Seek to an absolute time inside the current timeline (label stepping). */
  seekTime(seconds: number): void {
    if (this.activeTimeline) {
      const dur = this.activeTimeline.duration();
      const t = Math.max(0, Math.min(dur, seconds));
      this.activeTimeline.time(t);
      this.context.attachments.sync();
      this.notify();
    }
  }

  togglePause(): void {
    if (!this.activeTimeline) return;
    if (this.activeTimeline.paused()) this.resume();
    else this.pause();
  }

  isLooping(): boolean {
    return this.activeTimeline?.repeat() === -1;
  }

  setLoop(looping: boolean): void {
    if (this.activeTimeline) {
      this.activeTimeline.repeat(looping ? -1 : 0);
      this.notify();
    }
  }

  getTimelineLabels(): Array<{ name: string; time: number }> {
    const labels = this.activeTimeline?.labels ?? {};
    return Object.entries(labels)
      .map(([name, time]) => ({ name, time }))
      .sort((a, b) => a.time - b.time);
  }

  setSpeed(speed: number): void {
    this.speed = Math.max(0.1, Math.min(4.0, speed));
    if (this.activeTimeline) {
      this.activeTimeline.timeScale(this.speed);
      this.notify();
    }
  }

  reset(): void {
    this.stopCurrent();
    this.context.character.resetCurvePose();
    this.context.joints.reset();
    this.context.attachments.unbindAll();
    this.context.scene.resetObjects();
    this.action = "reset";
    this.state = "reset";
    this.notify();
  }

  stop(): void {
    this.stopCurrent();
    this.state = "cancelled";
    this.notify();
  }

  tick(): void {
    this.context.attachments.sync();
  }

  snapshot(): AnimationSnapshot {
    const timeline = this.activeTimeline;
    const looping = this.isLooping();
    const duration = timeline?.duration() ?? 0;
    let progress: number;
    let time: number;
    if (timeline && looping && duration > 0) {
      time = timeline.time() % duration;
      progress = time / duration;
    } else if (timeline && this.action === "idle") {
      time = timeline.time() % IDLE_CYCLE_SECONDS;
      progress = time / IDLE_CYCLE_SECONDS;
    } else {
      time = timeline?.time() ?? 0;
      progress = timeline?.progress() ?? (this.state === "reset" ? 0 : 1);
    }

    // Report the state of the prop the current action actually drives.
    const actorProp =
      this.actorPropFor(this.action, timeline && looping ? timeline.time() : (timeline?.time() ?? 0)) ??
      this.context.attachments.actorPropId() ??
      "raw_stone";
    return {
      state: this.state,
      action: this.action,
      progress,
      time,
      duration: this.action === "idle" && !looping ? IDLE_CYCLE_SECONDS : duration,
      speed: this.speed,
      binding: this.context.attachments.bindingLabel(),
      propState: this.context.attachments.getPropState(actorProp),
      isPaused: timeline?.paused() ?? false,
      looping,
    };
  }

  subscribe(listener: AnimationSnapshotListener): () => void {
    this.listeners.add(listener);
    listener(this.snapshot());
    return () => this.listeners.delete(listener);
  }

  private stopCurrent(): void {
    if (this.activeTimeline) {
      this.activeTimeline.kill();
      this.activeTimeline = null;
    }
    this.context.joints.kill();
    gsap.killTweensOf(this.context.character.getCurvePose());
    for (const id of ["raw_stone", "flashlight", "marker", "stone_cutter", "raw_stone_open_green", "fx_stone_dust"] as WorkshopObjectId[]) {
      gsap.killTweensOf(this.context.scene.getMutableObjectTransform(id));
    }
  }

  private prepareFor(name: DirectorAction): void {
    this.context.joints.reset();
    this.context.attachments.unbindAll();
    hideChainOverlays(this.context.scene);
    if (name === "chain_mark_then_cut" || name === "chain_inspect_flashlight" || name === "chain_cutting_stone") {
      for (const id of CHAIN_PROPS[name] ?? []) {
        this.context.scene.resetObject(id);
        this.context.attachments.setPropState(id, "RESTING_ON_SURFACE");
      }
      this.context.scene.setObjectVisible("raw_stone_open_green", false);
      this.context.scene.setObjectVisible("fx_stone_dust", false);
      applyPropStorage(this.context.scene, CHAIN_STOW[name]);
      if (name === "chain_cutting_stone" || name === "chain_mark_then_cut") {
        this.context.scene.setObjectVisible("stone_cutter", true);
      }
      return;
    }
    if (name !== "place") {
      this.context.scene.resetObject("raw_stone");
      this.context.attachments.setPropState("raw_stone", "RESTING_ON_SURFACE");
    }
  }

  private registerDefaultAnimations(): void {
    this.registry.register({
      name: "idle",
      label: "Idle",
      build: (timeline, context) => this.buildIdle(timeline, context),
    });
    this.registry.register({
      name: "reach",
      label: "Reach",
      build: (timeline, context) => this.buildReach(timeline, context),
    });
    this.registry.register({
      name: "pickup",
      label: "Pickup",
      build: (timeline, context) => this.buildPickup(timeline, context),
    });
    this.registry.register({
      name: "place",
      label: "Place",
      build: (timeline, context) => this.buildPlace(timeline, context),
    });
    this.registry.register({
      name: "chain_inspect_flashlight",
      label: "Chain: Inspect Flashlight",
      build: (timeline, context) => buildInspectFlashlightChain(timeline, context),
    });
    this.registry.register({
      name: "chain_cutting_stone",
      label: "Chain: Cutting Stone",
      build: (timeline, context) => {
        timeline.repeat(-1);
        const machine = buildCuttingSegments(timeline, context, 0, "cut_");
        const directorUpdate = timeline.eventCallback("onUpdate") as (() => void) | undefined;
        timeline.eventCallback("onUpdate", () => {
          machine(timeline.time());
          if (directorUpdate) directorUpdate();
        });
      },
    });
    this.registry.register({
      name: "chain_mark_then_cut",
      label: "Chain: Mark then Cut",
      build: (timeline, context) => buildMarkThenCutChain(timeline, context),
    });
  }

  private buildIdle(timeline: gsap.core.Timeline, context: AnimationContext): void {
    const pose: CurvePose = { ...REST_CURVE_POSE };

    // Torso subtle breathing curve
    timeline.to(
      pose,
      {
        duration: 1.25,
        torsoBend: 0.8,
        armLeftShoulder: -1.5,
        armLeftElbow: 2.0,
        armRightShoulder: 1.5,
        armRightElbow: 2.0,
        ease: "sine.inOut",
        repeat: -1,
        yoyo: true,
        onUpdate: () => context.character.applyCurvePose(pose),
      },
      0,
    );
  }

  private buildReach(timeline: gsap.core.Timeline, context: AnimationContext): void {
    timeline.addLabel("anticipation", 0);
    timeline.addLabel("reach", 0.12);
    timeline.addLabel("contact", 0.70);

    const pose: CurvePose = { ...REST_CURVE_POSE };

    // 1. Anticipation: slight torso counter-lean
    timeline.to(
      pose,
      {
        duration: 0.12,
        torsoBend: -1.0,
        armRightShoulder: -2.0,
        armRightElbow: 5.0,
        ease: "sine.out",
        onUpdate: () => context.character.applyCurvePose(pose),
      },
      0,
    );

    // 2. Reach: Torso curves forward, arm forms smooth Bezier extension to stone
    timeline.to(
      pose,
      {
        duration: 0.58,
        torsoBend: 4.2,
        armRightShoulder: -7.0,
        armRightElbow: 108.0,
        ease: "power2.out",
        onUpdate: () => context.character.applyCurvePose(pose),
      },
      0.12,
    );

    timeline.call(() => context.attachments.setPropState("raw_stone", "APPROACHING"), [], 0.12);
    timeline.call(
      () => {
        context.attachments.setPropState("raw_stone", "CONTACTING");
        this.state = "contact";
      },
      [],
      0.70,
    );
  }

  private buildPickup(timeline: gsap.core.Timeline, context: AnimationContext): void {
    timeline.addLabel("anticipation", 0);
    timeline.addLabel("reach", 0.12);
    timeline.addLabel("contact", 0.70);
    timeline.addLabel("grasp", 0.85);
    timeline.addLabel("lift", 1.40);
    timeline.addLabel("hold", 1.65);

    const pose: CurvePose = { ...REST_CURVE_POSE };

    // 1. Anticipation: slight torso counter-lean
    timeline.to(
      pose,
      {
        duration: 0.12,
        torsoBend: -1.0,
        armRightShoulder: -2.0,
        armRightElbow: 5.0,
        ease: "sine.out",
        onUpdate: () => context.character.applyCurvePose(pose),
      },
      0,
    );

    // 2. Reach: Torso curves forward, arm extends to stone
    timeline.to(
      pose,
      {
        duration: 0.58,
        torsoBend: 4.2,
        armRightShoulder: -7.0,
        armRightElbow: 108.0,
        ease: "power2.out",
        onUpdate: () => context.character.applyCurvePose(pose),
      },
      0.12,
    );

    timeline.call(() => context.attachments.setPropState("raw_stone", "APPROACHING"), [], 0.12);

    // 3. Contact: Hand touches stone on table
    timeline.call(
      () => {
        context.attachments.setPropState("raw_stone", "CONTACTING");
        this.state = "contact";
      },
      [],
      0.70,
    );

    // 4. Grasp: Stone binds to hand at contact beat with continuous world coordinates
    timeline.call(
      () => {
        context.attachments.bind("raw_stone", "hand_right");
      },
      [],
      0.85,
    );

    // 5. Lift: Arm lifts stone, torso curves backward (-3.5 deg) counterbalancing weight
    timeline.to(
      pose,
      {
        duration: 0.55,
        torsoBend: -3.5,
        armRightShoulder: -42.0,
        armRightElbow: 48.0,
        ease: "power2.inOut",
        onUpdate: () => context.character.applyCurvePose(pose),
      },
      0.85,
    );

    // 6. Hold: Settles into comfortable upright holding posture
    timeline.to(
      pose,
      {
        duration: 0.25,
        torsoBend: 0.0,
        armRightShoulder: -40.0,
        armRightElbow: 50.0,
        ease: "sine.inOut",
        onUpdate: () => context.character.applyCurvePose(pose),
      },
      1.40,
    );
  }

  private buildPlace(timeline: gsap.core.Timeline, context: AnimationContext): void {
    timeline.addLabel("move", 0);
    timeline.addLabel("lower", 0.40);
    timeline.addLabel("contact", 0.75);
    timeline.addLabel("release", 0.85);
    timeline.addLabel("settle", 1.35);

    const pose: CurvePose = {
      torsoBend: 0,
      armRightShoulder: -40.0,
      armRightElbow: 50.0,
      armLeftShoulder: 0,
      armLeftElbow: 0,
    };

    // 1. Move & Lower: Torso curves forward, arm lowers towards tabletop contact
    timeline.to(
      pose,
      {
        duration: 0.75,
        torsoBend: 4.2,
        armRightShoulder: -7.0,
        armRightElbow: 108.0,
        ease: "power2.inOut",
        onUpdate: () => context.character.applyCurvePose(pose),
      },
      0,
    );

    // 2. Contact: Stone touches the tabletop at 0.75s
    timeline.call(() => {
      context.attachments.setPropState("raw_stone", "CONTACTING");
    }, [], 0.75);

    // 3. Release: Hand unbinds from stone at 0.85s; stone settles on table at rest transform
    timeline.call(() => {
      const stoneRest = context.scene.getRestTransform("raw_stone");
      context.attachments.unbind("raw_stone", "RESTING_ON_SURFACE");
      context.scene.setObjectPosition("raw_stone", { x: stoneRest.x, y: stoneRest.y });
    }, [], 0.85);

    // 4. Settle / Retract: Arm retracts back to rest pose, torso recovers
    timeline.to(
      pose,
      {
        duration: 0.50,
        torsoBend: 0,
        armRightShoulder: 0,
        armRightElbow: 0,
        ease: "power2.inOut",
        onUpdate: () => context.character.applyCurvePose(pose),
      },
      0.85,
    );
  }

  private actorPropFor(action: DirectorAction, time = 0): WorkshopObjectId | null {
    if (action === "chain_inspect_flashlight") return "flashlight";
    if (action === "chain_mark_then_cut") {
      return time < MARK_CUT_TIMING.markEnd ? "marker" : "raw_stone";
    }
    return null;
  }

  private completedState(name: AnimationName): AnimationState {
    switch (name) {
      case "idle":
        return "idle";
      case "reach":
        return "reached";
      case "pickup":
        return "holding";
      case "place":
        return "placed";
      case "chain_inspect_flashlight":
      case "chain_cutting_stone":
      case "chain_mark_then_cut":
        return "playing";
    }
  }

  private notify(): void {
    const snapshot = this.snapshot();
    for (const listener of this.listeners) listener(snapshot);
  }
}
