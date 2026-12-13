export type LayoutObjectId =
  | "character"
  | "table"
  | "raw_stone"
  | "flashlight"
  | "marker"
  | "digital_scale";

export interface ObjectTransformConfig {
  x: number;
  y: number;
  scale: number;
  rotation: number;
}

export interface SceneLayoutConfig {
  version: 1;
  objects: Record<LayoutObjectId, ObjectTransformConfig>;
}

export const DEFAULT_SCENE_LAYOUT: SceneLayoutConfig = {
  version: 1,
  objects: {
    character: { x: 71.0, y: 68.5, scale: 1, rotation: 0 },
    table: { x: 70.0, y: 90.3, scale: 1, rotation: 0 },
    raw_stone: { x: 88.0, y: 65.0, scale: 1, rotation: 0 },
    digital_scale: { x: 38.0, y: 66.0, scale: 1, rotation: 0 },
    marker: { x: 104.0, y: 63.5, scale: 1, rotation: 12 },
    flashlight: { x: 114.0, y: 67.0, scale: 1, rotation: 0 },
  },
};

export const LAYOUT_OBJECT_LABELS: Record<LayoutObjectId, string> = {
  character: "Flork Character",
  table: "Workshop Table",
  raw_stone: "Raw Stone",
  digital_scale: "Digital Scale",
  marker: "Marker Pen",
  flashlight: "Flashlight",
};

export function cloneSceneLayout(config: SceneLayoutConfig): SceneLayoutConfig {
  return {
    version: 1,
    objects: {
      character: { ...config.objects.character },
      table: { ...config.objects.table },
      raw_stone: { ...config.objects.raw_stone },
      digital_scale: { ...config.objects.digital_scale },
      marker: { ...config.objects.marker },
      flashlight: { ...config.objects.flashlight },
    },
  };
}

export function validateSceneLayout(value: unknown): SceneLayoutConfig {
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    return cloneSceneLayout(DEFAULT_SCENE_LAYOUT);
  }

  const raw = value as { version?: unknown; objects?: Record<string, unknown> };
  if (raw.version !== 1 || !raw.objects || typeof raw.objects !== "object") {
    return cloneSceneLayout(DEFAULT_SCENE_LAYOUT);
  }

  const result = cloneSceneLayout(DEFAULT_SCENE_LAYOUT);
  for (const key of Object.keys(DEFAULT_SCENE_LAYOUT.objects) as LayoutObjectId[]) {
    const entry = raw.objects[key];
    if (entry && typeof entry === "object") {
      const obj = entry as Record<string, unknown>;
      if (typeof obj.x === "number" && Number.isFinite(obj.x)) result.objects[key].x = obj.x;
      if (typeof obj.y === "number" && Number.isFinite(obj.y)) result.objects[key].y = obj.y;
      if (typeof obj.scale === "number" && Number.isFinite(obj.scale) && obj.scale > 0.05) {
        result.objects[key].scale = obj.scale;
      }
      if (typeof obj.rotation === "number" && Number.isFinite(obj.rotation)) {
        result.objects[key].rotation = obj.rotation;
      }
    }

    // Migrate older prototype where character was stored as (0, 0)
    if (key === "character" && Math.hypot(result.objects.character.x, result.objects.character.y) < 1.0) {
      result.objects.character.x = 71.0;
      result.objects.character.y = 68.5;
    }
  }

  return result;
}

/**
 * Undo / Redo history manager for layout operations.
 */
export class LayoutHistory {
  private undoStack: SceneLayoutConfig[] = [];
  private redoStack: SceneLayoutConfig[] = [];
  private readonly maxDepth: number;

  constructor(maxDepth = 30) {
    this.maxDepth = maxDepth;
  }

  push(state: SceneLayoutConfig): void {
    this.undoStack.push(cloneSceneLayout(state));
    if (this.undoStack.length > this.maxDepth) {
      this.undoStack.shift();
    }
    this.redoStack = [];
  }

  undo(current: SceneLayoutConfig): SceneLayoutConfig | null {
    if (this.undoStack.length === 0) return null;
    this.redoStack.push(cloneSceneLayout(current));
    return this.undoStack.pop() ?? null;
  }

  redo(current: SceneLayoutConfig): SceneLayoutConfig | null {
    if (this.redoStack.length === 0) return null;
    this.undoStack.push(cloneSceneLayout(current));
    return this.redoStack.pop() ?? null;
  }

  canUndo(): boolean {
    return this.undoStack.length > 0;
  }

  canRedo(): boolean {
    return this.redoStack.length > 0;
  }

  clear(): void {
    this.undoStack = [];
    this.redoStack = [];
  }
}
