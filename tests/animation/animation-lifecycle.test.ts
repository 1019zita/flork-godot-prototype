import { describe, expect, it } from "vitest";
import { AnimationDirector } from "../../src/animation/animation-director";
import { AttachmentPoints } from "../../src/animation/attachment-points";
import type { CharacterRig, HandAttachmentId } from "../../src/animation/character-rig";
import { WorkshopScene, type WorkshopObjectTransform } from "../../src/render/workshop/workshop-scene";

class MockScene {
  private transforms: Record<string, WorkshopObjectTransform> = {
    raw_stone: { x: 88.0, y: 65.0, scale: 1, rotation: 0 },
  };
  public visibility: Record<string, boolean> = {};
  public layers: Record<string, "props" | "held"> = {
    raw_stone: "props",
  };

  getSvgElement(): { getScreenCTM(): { a: number; b: number; c: number; d: number; e: number; f: number } } {
    return {
      getScreenCTM: () => ({ a: 2, b: 0, c: 0, d: 2, e: 100, f: 50 }),
    };
  }

  getObjectTransform(id: string): WorkshopObjectTransform {
    return { ...(this.transforms[id] ?? { x: 0, y: 0, scale: 1, rotation: 0 }) };
  }

  getRestTransform(id: string): WorkshopObjectTransform {
    return { ...(this.transforms[id] ?? { x: 0, y: 0, scale: 1, rotation: 0 }) };
  }

  getMutableObjectTransform(id: string): WorkshopObjectTransform {
    if (!this.transforms[id]) {
      this.transforms[id] = { x: 0, y: 0, scale: 1, rotation: 0 };
    }
    return this.transforms[id];
  }

  refreshObject(_id: string): void {}

  setObjectVisible(id: string, visible: boolean): void {
    this.visibility[id] = visible;
  }

  resetObject(id: string): void {
    this.transforms[id] = { x: 88.0, y: 65.0, scale: 1, rotation: 0 };
    this.layers[id] = "props";
  }

  resetObjects(): void {
    this.resetObject("raw_stone");
  }

  setObjectPosition(id: string, pos: { x: number; y: number }): void {
    const current = this.transforms[id] ?? { x: 0, y: 0, scale: 1, rotation: 0 };
    this.transforms[id] = { ...current, ...pos };
  }

  setObjectLayer(id: string, layer: "props" | "held"): void {
    this.layers[id] = layer;
  }
}

class MockCharacter {
  private pose = {
    torsoBend: 0,
    armRightShoulder: 0,
    armRightElbow: 0,
    armLeftShoulder: 0,
    armLeftElbow: 0,
  };

  getJointElement(_id: string): { style: Record<string, string> } {
    return { style: {} };
  }

  getAttachmentElement(_id: HandAttachmentId): {
    getScreenCTM(): { a: number; b: number; c: number; d: number; e: number; f: number };
  } {
    return {
      getScreenCTM: () => ({ a: 2, b: 0, c: 0, d: 2, e: 276, f: 180 }),
    };
  }

  getCurvePose(): typeof this.pose {
    return { ...this.pose };
  }

  applyCurvePose(pose: Partial<typeof this.pose>): void {
    Object.assign(this.pose, pose);
  }

  resetCurvePose(): void {
    this.pose = {
      torsoBend: 0,
      armRightShoulder: 0,
      armRightElbow: 0,
      armLeftShoulder: 0,
      armLeftElbow: 0,
    };
  }
}

describe("Animation Director Lifecycle & Speed Controls", () => {
  it("initializes in reset state with clean bindings and rest transforms", () => {
    const scene = new MockScene() as unknown as WorkshopScene;
    const character = new MockCharacter() as unknown as CharacterRig;
    const attachments = new AttachmentPoints(character, scene);
    const director = new AnimationDirector({ character, attachments, scene });

    const snapshot = director.snapshot();
    expect(snapshot.state).toBe("reset");
    expect(snapshot.action).toBe("reset");
    expect(snapshot.progress).toBe(0);
    expect(snapshot.binding).toContain("RESTING_ON_SURFACE");
    expect(snapshot.propState).toBe("RESTING_ON_SURFACE");
  });

  it("plays pickup through timeline phases without error", () => {
    const scene = new MockScene() as unknown as WorkshopScene;
    const character = new MockCharacter() as unknown as CharacterRig;
    const attachments = new AttachmentPoints(character, scene);
    const director = new AnimationDirector({ character, attachments, scene });

    director.play("pickup");
    const snapshot = director.snapshot();
    expect(snapshot.action).toBe("pickup");
    expect(snapshot.state).toBe("playing");
    expect(snapshot.duration).toBeGreaterThan(1.0);
  });

  it("supports speed controls 0.25x, 0.5x, 1x", () => {
    const scene = new MockScene() as unknown as WorkshopScene;
    const character = new MockCharacter() as unknown as CharacterRig;
    const attachments = new AttachmentPoints(character, scene);
    const director = new AnimationDirector({ character, attachments, scene });

    director.setSpeed(0.25);
    expect(director.snapshot().speed).toBe(0.25);

    director.setSpeed(0.5);
    expect(director.snapshot().speed).toBe(0.5);

    director.setSpeed(1.0);
    expect(director.snapshot().speed).toBe(1.0);
  });

  it("handles scrub seek and pause/resume", () => {
    const scene = new MockScene() as unknown as WorkshopScene;
    const character = new MockCharacter() as unknown as CharacterRig;
    const attachments = new AttachmentPoints(character, scene);
    const director = new AnimationDirector({ character, attachments, scene });

    director.play("pickup");
    director.pause();
    expect(director.snapshot().isPaused).toBe(true);

    director.seek(0.5);
    expect(director.snapshot().progress).toBeCloseTo(0.5, 2);

    director.resume();
    expect(director.snapshot().isPaused).toBe(false);
  });

  it("resets cleanly after rapid repeated plays without leaking bindings", () => {
    const scene = new MockScene() as unknown as WorkshopScene;
    const character = new MockCharacter() as unknown as CharacterRig;
    const attachments = new AttachmentPoints(character, scene);
    const director = new AnimationDirector({ character, attachments, scene });

    director.play("reach");
    director.play("pickup");
    director.play("place");
    director.reset();

    const snapshot = director.snapshot();
    expect(snapshot.state).toBe("reset");
    expect(snapshot.action).toBe("reset");
    expect(snapshot.progress).toBe(0);
    expect(attachments.isBound("raw_stone")).toBe(false);
    expect(attachments.getPropState("raw_stone")).toBe("RESTING_ON_SURFACE");
    expect(scene.getObjectTransform("raw_stone").x).toBe(88.0);
    expect(scene.getObjectTransform("raw_stone").y).toBe(65.0);
  });
});
