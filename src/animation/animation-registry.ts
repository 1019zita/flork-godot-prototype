import type { WorkshopScene } from "../render/workshop/workshop-scene";
import type { AttachmentPoints } from "./attachment-points";
import type { CharacterRig } from "./character-rig";
import type { JointController } from "./joint-controller";

export type AnimationName =
  | "idle"
  | "reach"
  | "pickup"
  | "place"
  | "chain_inspect_flashlight"
  | "chain_cutting_stone"
  | "chain_mark_then_cut";

export interface AnimationContext {
  character: CharacterRig;
  joints: JointController;
  attachments: AttachmentPoints;
  scene: WorkshopScene;
}

export interface AnimationDefinition {
  name: AnimationName;
  label: string;
  build: (timeline: gsap.core.Timeline, context: AnimationContext) => void;
}

export class AnimationRegistry {
  private readonly definitions = new Map<AnimationName, AnimationDefinition>();

  register(definition: AnimationDefinition): void {
    if (this.definitions.has(definition.name)) {
      throw new Error(`Animation already registered: ${definition.name}`);
    }
    this.definitions.set(definition.name, definition);
  }

  get(name: AnimationName): AnimationDefinition {
    const definition = this.definitions.get(name);
    if (!definition) throw new Error(`Animation is not registered: ${name}`);
    return definition;
  }

  names(): AnimationName[] {
    return [...this.definitions.keys()];
  }
}
