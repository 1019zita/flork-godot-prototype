import savedBaseline from "../../../states/baseline.scene-layout.json";
import type { ObjectTransformConfig, SceneLayoutConfig } from "../../render/workshop/scene-layout";
import type { WorkshopObjectId } from "../../render/workshop/workshop-scene";
import type { CurvePose, HandAttachmentId } from "../character-rig";

export type { ObjectTransformConfig } from "../../render/workshop/scene-layout";

export const BASELINE_SOURCE = "states/baseline.scene-layout.json";

/**
 * The captured save used a rig-local character offset, unlike image centers.
 * Normalize that offset to the layout editor's absolute character pivot, once.
 * The saved JSON and the user's persistent scene are never rewritten.
 */
export const CANONICAL_BASELINE: SceneLayoutConfig = {
  version: 1,
  objects: {
    ...savedBaseline.objects,
    character: {
      ...savedBaseline.objects.character,
      x: 71 + savedBaseline.objects.character.x,
      y: 68.5 + savedBaseline.objects.character.y,
    },
  },
};

export const BOSS_STATE_IDS = [
  "waiting_idle", "checking_stone", "cutting_stone", "marking_stone",
  "polishing_jade", "opened_green_success", "failed_cut", "closing_shop",
] as const;
export type BossStateId = (typeof BOSS_STATE_IDS)[number];

export interface StateGrip {
  hand: HandAttachmentId;
  /** Measured prop-local contact, excluding transparent PNG margins. */
  anchor: { x: number; y: number };
}

export interface StateObjectEntry {
  transform?: Partial<ObjectTransformConfig>;
  hidden?: boolean;
  layer?: "props" | "held" | "rear" | "stash";
  grip?: StateGrip;
}

export interface BossStateDefinition {
  id: BossStateId;
  label: string;
  description: string;
  /** Absolute character pivot offset relative to the saved mother scene. */
  characterOffset?: { x: number; y: number };
  objects: Partial<Record<WorkshopObjectId, StateObjectEntry>>;
  pose: CurvePose;
}

export interface BossStateScene {
  version: 1;
  id: BossStateId;
  label: string;
  description: string;
  baseline: typeof BASELINE_SOURCE;
  character: ObjectTransformConfig;
  pose: CurvePose;
  objects: Record<WorkshopObjectId, {
    asset: string;
    transform: ObjectTransformConfig;
    visible: boolean;
    layer: "table" | "props" | "held" | "rear" | "stash";
    grip?: StateGrip;
  }>;
}
