import type { WorkshopObjectId, WorkshopScene } from "../../render/workshop/workshop-scene";
import { cloneSceneLayout, type ObjectTransformConfig, type SceneLayoutConfig } from "../../render/workshop/scene-layout";
import type { AnimationDirector } from "../animation-director";
import type { AttachmentPoints } from "../attachment-points";
import { REST_CURVE_POSE, type CharacterRig } from "../character-rig";
import { BOSS_STATES, getBossState, isBossStateId } from "./boss-states";
import { BASELINE_SOURCE, type BossStateId, type BossStateScene, type StateGrip } from "./boss-state-schema";

export interface BossStateSnapshot {
  stateId: BossStateId | "custom";
  label: string;
  description: string;
}

export interface BossStateControllerOptions {
  scene: WorkshopScene;
  character: CharacterRig;
  director: AnimationDirector;
  attachments: AttachmentPoints;
  baseline: SceneLayoutConfig;
  getCharacterTransform: () => ObjectTransformConfig;
  setCharacterTransform: (transform: ObjectTransformConfig) => void;
}

export class BossStateController {
  private currentId: BossStateId | "custom" = "custom";
  private baseline: SceneLayoutConfig;
  private readonly grips = new Map<WorkshopObjectId, StateGrip>();
  private readonly listeners = new Set<(snapshot: BossStateSnapshot) => void>();

  constructor(private readonly options: BossStateControllerOptions) {
    this.baseline = cloneSceneLayout(options.baseline);
    options.scene.setHomeLayout(this.baseline);
  }

  get currentState(): BossStateId | "custom" {
    return this.currentId;
  }

  /** Layout editing changes the working mother scene, never the captured save file. */
  setBaseline(layout: SceneLayoutConfig): void {
    this.baseline = cloneSceneLayout(layout);
    this.options.scene.setHomeLayout(this.baseline);
  }

  apply(stateId: string): void {
    const state = getBossState(stateId);
    this.reset();
    const { scene, character } = this.options;
    const root = { ...this.baseline.objects.character };
    root.x += state.characterOffset?.x ?? 0;
    root.y += state.characterOffset?.y ?? 0;
    this.options.setCharacterTransform(root);
    character.applyCurvePose(state.pose);

    for (const [id, entry] of Object.entries(state.objects)) {
      const objectId = id as WorkshopObjectId;
      if (entry.transform) scene.setObjectTransform(objectId, entry.transform);
      scene.setObjectVisible(objectId, !entry.hidden);
      if (entry.layer) scene.setObjectLayer(objectId, entry.layer);
      if (entry.grip && !entry.hidden) this.bindGrip(objectId, entry.grip);
    }
    this.currentId = state.id;
    this.notify();
  }

  reset(): void {
    this.options.director.reset();
    this.options.scene.applyLayout(this.baseline);
    this.options.setCharacterTransform({ ...this.baseline.objects.character });
    this.grips.clear();
    this.currentId = "custom";
    this.notify();
  }

  listStates(): Array<{ id: BossStateId; label: string }> {
    return BOSS_STATES.map(({ id, label }) => ({ id, label }));
  }

  snapshot(): BossStateSnapshot {
    const state = this.currentId === "custom" ? null : getBossState(this.currentId);
    return {
      stateId: this.currentId,
      label: state?.label ?? "已保存母版",
      description: state?.description ?? "母版布局；状态预览与保存不会覆盖你的全局 Save。",
    };
  }

  subscribe(listener: (snapshot: BossStateSnapshot) => void): () => void {
    this.listeners.add(listener);
    listener(this.snapshot());
    return () => this.listeners.delete(listener);
  }

  exportScene(): BossStateScene {
    if (this.currentId === "custom") throw new Error("请先选择一个老板状态");
    const { scene, character } = this.options;
    const objects = {} as BossStateScene["objects"];
    for (const id of scene.getObjectIds()) {
      const definition = scene.getObjectDefinition(id);
      const parentId = scene.getSvgElement().querySelector(`#workshop-object-${id}`)?.parentElement?.id;
      objects[id] = {
        asset: this.assetPath(definition.assetUrl),
        transform: scene.getObjectTransform(id),
        visible: scene.isObjectVisible(id),
        layer: parentId === "workshop__held_layer" ? "held"
          : parentId === "workshop__props_layer" ? "props"
          : parentId === "workshop__rear_layer" ? "rear"
          : parentId === "workshop__stash_layer" ? "stash" : definition.layer,
        ...(this.grips.has(id) ? { grip: structuredClone(this.grips.get(id)!) } : {}),
      };
    }
    const state = getBossState(this.currentId);
    return {
      version: 1, id: state.id, label: state.label, description: state.description,
      baseline: BASELINE_SOURCE,
      character: { ...this.options.getCharacterTransform() },
      pose: character.getCurvePose(), objects,
    };
  }

  save(): void {
    const scene = this.exportScene();
    localStorage.setItem(this.storageKey(scene.id), JSON.stringify(scene));
  }

  restore(): boolean {
    if (this.currentId === "custom") throw new Error("请先选择一个老板状态");
    const raw = localStorage.getItem(this.storageKey(this.currentId));
    if (!raw) return false;
    this.loadScene(JSON.parse(raw));
    return true;
  }

  /** Re-open the exact full scene produced by Export JSON, without changing the mother scene. */
  loadScene(value: unknown): void {
    const saved = this.readScene(value);
    this.reset();
    this.options.setCharacterTransform(saved.character);
    this.options.character.applyCurvePose(saved.pose);
    for (const id of this.options.scene.getObjectIds()) {
      const entry = saved.objects[id];
      this.options.scene.setObjectTransform(id, entry.transform);
      this.options.scene.setObjectVisible(id, entry.visible);
      if (entry.layer !== "table") this.options.scene.setObjectLayer(id, entry.layer);
      if (entry.visible && entry.grip) this.bindGrip(id, entry.grip);
    }
    this.currentId = saved.id;
    this.notify();
  }

  private bindGrip(id: WorkshopObjectId, grip: StateGrip): void {
    const hand = this.options.attachments.getScenePoint(grip.hand);
    if (!hand) throw new Error(`Hand matrix unavailable: ${grip.hand}`);
    const transform = this.options.scene.getObjectTransform(id);
    const angle = transform.rotation * Math.PI / 180;
    const dx = transform.scale * (grip.anchor.x * Math.cos(angle) - grip.anchor.y * Math.sin(angle));
    const dy = transform.scale * (grip.anchor.x * Math.sin(angle) + grip.anchor.y * Math.cos(angle));
    this.options.scene.setObjectPosition(id, { x: hand.x - dx, y: hand.y - dy });
    this.options.attachments.bind(id, grip.hand, { x: -dx, y: -dy });
    this.grips.set(id, structuredClone(grip));
  }

  private readScene(value: unknown): BossStateScene {
    if (!value || typeof value !== "object") throw new Error("无效状态场景");
    const scene = value as BossStateScene;
    const validTransform = (t: ObjectTransformConfig | undefined) =>
      t && [t.x, t.y, t.scale, t.rotation].every(Number.isFinite) && t.scale > 0;
    if (scene.version !== 1 || !isBossStateId(scene.id) || !validTransform(scene.character) ||
        !scene.pose || !Object.keys(REST_CURVE_POSE).every((key) => Number.isFinite(scene.pose[key as keyof typeof REST_CURVE_POSE])) ||
        !scene.objects || !this.options.scene.getObjectIds().every((id) => {
          const entry = scene.objects[id];
          return entry && validTransform(entry.transform) && typeof entry.visible === "boolean" &&
            (id === "table" ? entry.layer === "table" && entry.visible : ["props", "held", "rear"].includes(entry.layer)) &&
            (!entry.grip || (["hand_left", "hand_right"].includes(entry.grip.hand) &&
              Number.isFinite(entry.grip.anchor?.x) && Number.isFinite(entry.grip.anchor?.y)));
        })) throw new Error("状态场景字段不完整或不兼容");
    return structuredClone(scene);
  }

  private assetPath(url: string): string {
    const name = url.split("/").pop()!.split("?")[0].replace(/-[\w-]{8}\.png$/, ".png");
    return `assets/flork-asset-pack/png/handdrawn_v2/${name}`;
  }

  private storageKey(id: BossStateId): string {
    return `flork_boss_state_v1:${id}`;
  }

  private notify(): void {
    const snapshot = this.snapshot();
    for (const listener of this.listeners) listener(snapshot);
  }
}
