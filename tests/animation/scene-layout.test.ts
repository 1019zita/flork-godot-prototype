import { describe, expect, it } from "vitest";
import {
  DEFAULT_SCENE_LAYOUT,
  LayoutHistory,
  cloneSceneLayout,
  validateSceneLayout,
  type SceneLayoutConfig,
} from "../../src/render/workshop/scene-layout";

describe("Scene Layout Model & History Stack", () => {
  it("provides valid default layout configuration", () => {
    expect(DEFAULT_SCENE_LAYOUT.version).toBe(1);
    expect(DEFAULT_SCENE_LAYOUT.objects.character).toBeDefined();
    expect(DEFAULT_SCENE_LAYOUT.objects.table).toBeDefined();
    expect(DEFAULT_SCENE_LAYOUT.objects.raw_stone).toBeDefined();
    expect(DEFAULT_SCENE_LAYOUT.objects.digital_scale).toBeDefined();
    expect(DEFAULT_SCENE_LAYOUT.objects.marker).toBeDefined();
    expect(DEFAULT_SCENE_LAYOUT.objects.flashlight).toBeDefined();
  });

  it("clones layout configuration with deep immutability", () => {
    const clone = cloneSceneLayout(DEFAULT_SCENE_LAYOUT);
    expect(clone).toEqual(DEFAULT_SCENE_LAYOUT);
    expect(clone).not.toBe(DEFAULT_SCENE_LAYOUT);
    expect(clone.objects.table).not.toBe(DEFAULT_SCENE_LAYOUT.objects.table);

    clone.objects.table.x = 999;
    expect(DEFAULT_SCENE_LAYOUT.objects.table.x).toBe(70.0);
  });

  it("validates and repairs malformed layout inputs", () => {
    // Completely invalid input falls back to default
    const fromNull = validateSceneLayout(null);
    expect(fromNull).toEqual(DEFAULT_SCENE_LAYOUT);

    const fromArray = validateSceneLayout([1, 2, 3]);
    expect(fromArray).toEqual(DEFAULT_SCENE_LAYOUT);

    // Partial input keeps valid numbers and fills missing with defaults
    const partial = {
      version: 1,
      objects: {
        table: { x: 75, y: "bad", scale: -5, rotation: 10 },
      },
    };
    const validated = validateSceneLayout(partial);
    expect(validated.objects.table.x).toBe(75);
    expect(validated.objects.table.y).toBe(90.3); // Kept default
    expect(validated.objects.table.scale).toBe(1); // Kept default because -5 < 0.05
    expect(validated.objects.table.rotation).toBe(10);
    expect(validated.objects.raw_stone.x).toBe(88.0);
  });

  it("manages undo and redo history accurately", () => {
    const history = new LayoutHistory(10);
    expect(history.canUndo()).toBe(false);
    expect(history.canRedo()).toBe(false);

    const state0: SceneLayoutConfig = cloneSceneLayout(DEFAULT_SCENE_LAYOUT);
    const state1: SceneLayoutConfig = cloneSceneLayout(DEFAULT_SCENE_LAYOUT);
    state1.objects.table.x = 80;

    history.push(state0);
    expect(history.canUndo()).toBe(true);

    const undone = history.undo(state1);
    expect(undone).not.toBeNull();
    expect(undone!.objects.table.x).toBe(70.0);
    expect(history.canUndo()).toBe(false);
    expect(history.canRedo()).toBe(true);

    const redone = history.redo(undone!);
    expect(redone).not.toBeNull();
    expect(redone!.objects.table.x).toBe(80.0);
    expect(history.canUndo()).toBe(true);
    expect(history.canRedo()).toBe(false);
  });

  it("clears redo stack upon new push", () => {
    const history = new LayoutHistory(10);
    const state0 = cloneSceneLayout(DEFAULT_SCENE_LAYOUT);
    const state1 = cloneSceneLayout(DEFAULT_SCENE_LAYOUT);
    state1.objects.table.x = 85;

    history.push(state0);
    history.undo(state1);
    expect(history.canRedo()).toBe(true);

    const state2 = cloneSceneLayout(DEFAULT_SCENE_LAYOUT);
    state2.objects.table.x = 90;
    history.push(state2);

    expect(history.canRedo()).toBe(false);
  });
});
