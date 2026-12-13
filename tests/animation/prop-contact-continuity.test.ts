import { describe, expect, it } from "vitest";
import { AttachmentPoints } from "../../src/animation/attachment-points";
import type { HandAttachmentId, CharacterRig } from "../../src/animation/character-rig";
import { WorkshopScene, type WorkshopObjectTransform } from "../../src/render/workshop/workshop-scene";

class MockScene {
  private transforms = new Map<string, WorkshopObjectTransform>([
    ["raw_stone", { x: 88.0, y: 65.0, scale: 1, rotation: 0 }],
  ]);
  public layers = new Map<string, "props" | "held">([
    ["raw_stone", "props"],
  ]);

  getSvgElement(): { getScreenCTM(): { a: number; b: number; c: number; d: number; e: number; f: number } } {
    return {
      getScreenCTM: () => ({ a: 2, b: 0, c: 0, d: 2, e: 100, f: 50 }),
    };
  }

  getObjectTransform(id: string): WorkshopObjectTransform {
    return { ...(this.transforms.get(id) ?? { x: 0, y: 0, scale: 1, rotation: 0 }) };
  }

  setObjectPosition(id: string, pos: { x: number; y: number }): void {
    const current = this.transforms.get(id) ?? { x: 0, y: 0, scale: 1, rotation: 0 };
    this.transforms.set(id, { ...current, ...pos });
  }

  setObjectLayer(id: string, layer: "props" | "held"): void {
    this.layers.set(id, layer);
  }
}

class MockCharacter {
  getAttachmentElement(_id: HandAttachmentId): {
    getScreenCTM(): { a: number; b: number; c: number; d: number; e: number; f: number };
  } {
    // In screen space with scene SVG at (100, 50, scale 2):
    // Hand at scene (88, 65) maps to screen: x = 100 + 88*2 = 276, y = 50 + 65*2 = 180
    return {
      getScreenCTM: () => ({ a: 2, b: 0, c: 0, d: 2, e: 276, f: 180 }),
    };
  }
}

describe("Prop Contact Continuity & State Transitions", () => {
  it("computes exact scene coordinates from CTM matrices", () => {
    const scene = new MockScene() as unknown as WorkshopScene;
    const character = new MockCharacter() as unknown as CharacterRig;
    const attachments = new AttachmentPoints(character, scene);

    const scenePoint = attachments.getScenePoint("hand_right");
    expect(scenePoint).not.toBeNull();
    expect(scenePoint!.x).toBeCloseTo(88.0, 4);
    expect(scenePoint!.y).toBeCloseTo(65.0, 4);
  });

  it("binds prop with zero position displacement (continuous grip)", () => {
    const scene = new MockScene() as unknown as WorkshopScene;
    const character = new MockCharacter() as unknown as CharacterRig;
    const attachments = new AttachmentPoints(character, scene);

    const posBefore = scene.getObjectTransform("raw_stone");
    expect(attachments.getPropState("raw_stone")).toBe("RESTING_ON_SURFACE");

    // Bind without explicit offset: computes exact continuous offset
    attachments.bind("raw_stone", "hand_right");

    const posAfter = scene.getObjectTransform("raw_stone");
    const displacement = Math.hypot(posAfter.x - posBefore.x, posAfter.y - posBefore.y);

    // Grip error must be exactly 0
    expect(displacement).toBeCloseTo(0, 4);
    expect(attachments.getPropState("raw_stone")).toBe("HELD");
    expect(attachments.isBound("raw_stone")).toBe(true);
    expect((scene as unknown as MockScene).layers.get("raw_stone")).toBe("held");
  });

  it("unbinds prop continuously and restores props layer", () => {
    const scene = new MockScene() as unknown as WorkshopScene;
    const character = new MockCharacter() as unknown as CharacterRig;
    const attachments = new AttachmentPoints(character, scene);

    attachments.bind("raw_stone", "hand_right");
    expect(attachments.isBound("raw_stone")).toBe(true);

    const posBeforeUnbind = scene.getObjectTransform("raw_stone");
    attachments.unbind("raw_stone", "RESTING_ON_SURFACE");

    const posAfterUnbind = scene.getObjectTransform("raw_stone");
    expect(posAfterUnbind.x).toBeCloseTo(posBeforeUnbind.x, 4);
    expect(posAfterUnbind.y).toBeCloseTo(posBeforeUnbind.y, 4);

    expect(attachments.isBound("raw_stone")).toBe(false);
    expect(attachments.getPropState("raw_stone")).toBe("RESTING_ON_SURFACE");
    expect((scene as unknown as MockScene).layers.get("raw_stone")).toBe("props");
  });

  it("handles unbindAll during reset without leaking bindings or layers", () => {
    const scene = new MockScene() as unknown as WorkshopScene;
    const character = new MockCharacter() as unknown as CharacterRig;
    const attachments = new AttachmentPoints(character, scene);

    attachments.bind("raw_stone", "hand_right");
    expect(attachments.isBound("raw_stone")).toBe(true);
    expect((scene as unknown as MockScene).layers.get("raw_stone")).toBe("held");

    attachments.unbindAll();

    expect(attachments.isBound("raw_stone")).toBe(false);
    expect(attachments.getPropState("raw_stone")).toBe("RESTING_ON_SURFACE");
    expect((scene as unknown as MockScene).layers.get("raw_stone")).toBe("props");
  });
});
