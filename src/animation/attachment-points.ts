import type { Vec2 } from "../physics/shared/types";
import type { WorkshopObjectId, WorkshopScene } from "../render/workshop/workshop-scene";
import type { CharacterRig, HandAttachmentId } from "./character-rig";

export type PropState =
  | "RESTING_ON_SURFACE"
  | "APPROACHING"
  | "CONTACTING"
  | "HELD"
  | "RELEASED"
  | "SETTLING";

interface Binding {
  objectId: WorkshopObjectId;
  attachmentId: HandAttachmentId;
  offset: Vec2;
}

export class AttachmentPoints {
  private readonly bindings = new Map<WorkshopObjectId, Binding>();
  private readonly propStates = new Map<WorkshopObjectId, PropState>();
  private lastActor: WorkshopObjectId | null = null;

  constructor(
    private readonly character: CharacterRig,
    private readonly scene: WorkshopScene,
  ) {
    this.propStates.set("raw_stone", "RESTING_ON_SURFACE");
    this.propStates.set("flashlight", "RESTING_ON_SURFACE");
    this.propStates.set("marker", "RESTING_ON_SURFACE");
    this.propStates.set("digital_scale", "RESTING_ON_SURFACE");
  }

  getPropState(id: WorkshopObjectId): PropState {
    return this.propStates.get(id) ?? "RESTING_ON_SURFACE";
  }

  setPropState(id: WorkshopObjectId, state: PropState): void {
    this.propStates.set(id, state);
  }

  getScenePoint(id: HandAttachmentId): Vec2 | null {
    const attachment = this.character.getAttachmentElement(id);
    const attachmentMatrix = attachment.getScreenCTM();
    const sceneMatrix = this.scene.getSvgElement().getScreenCTM();
    if (!attachmentMatrix || !sceneMatrix) return null;
    if (typeof DOMPoint !== "undefined" && typeof DOMMatrix !== "undefined") {
      const screenPoint = new DOMPoint(0, 0).matrixTransform(attachmentMatrix);
      const scenePoint = screenPoint.matrixTransform(sceneMatrix.inverse());
      if (!Number.isFinite(scenePoint.x) || !Number.isFinite(scenePoint.y)) return null;
      return { x: scenePoint.x, y: scenePoint.y };
    }

    // Direct 2D affine matrix transformation for headless / test environments
    const det = sceneMatrix.a * sceneMatrix.d - sceneMatrix.b * sceneMatrix.c;
    if (Math.abs(det) < 1e-9) return null;

    const screenX = attachmentMatrix.e;
    const screenY = attachmentMatrix.f;

    const invA = sceneMatrix.d / det;
    const invC = -sceneMatrix.c / det;
    const invE = (sceneMatrix.c * sceneMatrix.f - sceneMatrix.d * sceneMatrix.e) / det;
    const invB = -sceneMatrix.b / det;
    const invD = sceneMatrix.a / det;
    const invF = (sceneMatrix.b * sceneMatrix.e - sceneMatrix.a * sceneMatrix.f) / det;

    const sceneX = invA * screenX + invC * screenY + invE;
    const sceneY = invB * screenX + invD * screenY + invF;

    if (!Number.isFinite(sceneX) || !Number.isFinite(sceneY)) return null;
    return { x: sceneX, y: sceneY };
  }
  /**
   * Bind an object to a hand attachment point with continuous coordinate preservation.
   * If offset is not supplied, calculates the offset such that the object's scene-space
   * position remains strictly continuous with 0 jump.
   */
  bind(
    objectId: WorkshopObjectId,
    attachmentId: HandAttachmentId,
    explicitOffset?: Vec2,
  ): void {
    const handPoint = this.getScenePoint(attachmentId);
    const currentTransform = this.scene.getObjectTransform(objectId);

    let offset: Vec2;
    if (explicitOffset) {
      offset = { ...explicitOffset };
    } else if (handPoint) {
      offset = {
        x: currentTransform.x - handPoint.x,
        y: currentTransform.y - handPoint.y,
      };
    } else {
      offset = { x: 0, y: 0 };
    }

    this.bindings.set(objectId, {
      objectId,
      attachmentId,
      offset,
    });
    this.lastActor = objectId;
    this.propStates.set(objectId, "HELD");

    // Move to held layer for foreground render order
    this.scene.setObjectLayer(objectId, "held");
    this.syncBinding(this.bindings.get(objectId));
  }

  unbind(objectId: WorkshopObjectId, nextState: PropState = "RESTING_ON_SURFACE"): void {
    this.bindings.delete(objectId);
    this.propStates.set(objectId, nextState);
    this.scene.setObjectLayer(objectId, "props");
  }

  /**
   * Update the binding offset of an already-bound prop (scene units from the
   * hand attachment). Used by action chains whose prop rotates in the fist:
   * the offset is recomputed so the grip anchor stays exactly in the hand.
   */
  setBindingOffset(objectId: WorkshopObjectId, offset: Vec2): void {
    const binding = this.bindings.get(objectId);
    if (binding) binding.offset = { ...offset };
  }

  unbindAll(): void {
    for (const objectId of this.bindings.keys()) {
      this.scene.setObjectLayer(objectId, "props");
      this.propStates.set(objectId, "RESTING_ON_SURFACE");
    }
    this.bindings.clear();
  }

  isBound(objectId: WorkshopObjectId): boolean {
    return this.bindings.has(objectId);
  }

  /** The prop the current action drives: the active binding, or the last one. */
  actorPropId(): WorkshopObjectId | null {
    for (const objectId of this.bindings.keys()) return objectId;
    return this.lastActor;
  }

  bindingLabel(): string {
    if (this.bindings.size === 0) return `none [${this.getPropState("raw_stone")}]`;
    let label = "";
    for (const binding of this.bindings.values()) {
      if (label) label += "; ";
      label += `${binding.objectId} [${this.getPropState(binding.objectId)}] → ${binding.attachmentId}`;
    }
    return label;
  }

  sync(): void {
    for (const binding of this.bindings.values()) this.syncBinding(binding);
  }

  private syncBinding(binding: Binding | undefined): void {
    if (!binding) return;
    const point = this.getScenePoint(binding.attachmentId);
    if (!point) return;
    this.scene.setObjectPosition(binding.objectId, {
      x: point.x + binding.offset.x,
      y: point.y + binding.offset.y,
    });
  }
}
