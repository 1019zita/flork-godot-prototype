import type { AnchorId, PointerSamplingConfig, Vec2 } from "../../physics/shared/types";
import type { FlorkRig } from "../../render/rig/flork-rig";
import { PointerVelocitySampler } from "./pointer-velocity-sampler";

export interface DragCallbacks {
  getBodyOffset(): Vec2;
  onDragStart(bodyOffset: Vec2): void;
  onDragMove(bodyOffset: Vec2, velocity: Vec2): void;
  onDragEnd(bodyOffset: Vec2, releaseVelocity: Vec2): void;
  onAnchorMove(anchorId: AnchorId, worldPoint: Vec2): void;
  onAnchorMoveEnd(): void;
}

export class DragPointerController {
  private pointerId: number | null = null;
  private mode: "body" | "anchor" | null = null;
  private activeAnchor: AnchorId | null = null;
  private pointerStart: Vec2 = { x: 0, y: 0 };
  private bodyStart: Vec2 = { x: 0, y: 0 };
  private lastVelocity: Vec2 = { x: 0, y: 0 };
  private readonly sampler: PointerVelocitySampler;

  constructor(
    private readonly surface: HTMLElement,
    private readonly rig: FlorkRig,
    sampling: PointerSamplingConfig,
    private readonly callbacks: DragCallbacks,
  ) {
    this.sampler = new PointerVelocitySampler(sampling);
    surface.addEventListener("pointerdown", this.onPointerDown);
    surface.addEventListener("pointermove", this.onPointerMove);
    surface.addEventListener("pointerup", this.onPointerUp);
    surface.addEventListener("pointercancel", this.onPointerCancel);
    surface.addEventListener("contextmenu", (event) => event.preventDefault());
  }

  currentVelocity(): Vec2 {
    return { ...this.lastVelocity };
  }

  private onPointerDown = (event: PointerEvent): void => {
    if (this.pointerId !== null || event.button !== 0) return;
    const point = this.rig.screenToRig(event.clientX, event.clientY);
    const anchorId = this.rig.anchorFromTarget(event.target);

    if (anchorId) {
      this.mode = "anchor";
      this.activeAnchor = anchorId;
    } else if (this.rig.isBodyHit(point, this.callbacks.getBodyOffset())) {
      this.mode = "body";
      this.pointerStart = point;
      this.bodyStart = this.callbacks.getBodyOffset();
      this.sampler.reset();
      this.sampler.add(point, event.timeStamp);
      this.callbacks.onDragStart(this.bodyStart);
    } else {
      return;
    }

    this.pointerId = event.pointerId;
    this.surface.setPointerCapture(event.pointerId);
    event.preventDefault();
  };

  private onPointerMove = (event: PointerEvent): void => {
    if (event.pointerId !== this.pointerId) return;
    const point = this.rig.screenToRig(event.clientX, event.clientY);

    if (this.mode === "anchor" && this.activeAnchor) {
      this.callbacks.onAnchorMove(this.activeAnchor, point);
      event.preventDefault();
      return;
    }

    if (this.mode !== "body") return;
    this.sampler.add(point, event.timeStamp);
    const nextOffset = this.rig.clampBodyOffset({
      x: this.bodyStart.x + point.x - this.pointerStart.x,
      y: this.bodyStart.y + point.y - this.pointerStart.y,
    });
    this.lastVelocity = this.sampler.estimate();
    this.callbacks.onDragMove(nextOffset, this.lastVelocity);
    event.preventDefault();
  };

  private onPointerUp = (event: PointerEvent): void => {
    if (event.pointerId !== this.pointerId) return;
    if (this.mode === "body") {
      this.sampler.add(this.rig.screenToRig(event.clientX, event.clientY), event.timeStamp);
      this.lastVelocity = this.sampler.estimate();
      this.callbacks.onDragEnd(this.callbacks.getBodyOffset(), this.lastVelocity);
    } else if (this.mode === "anchor") {
      this.callbacks.onAnchorMoveEnd();
    }
    this.finish(event.pointerId);
  };

  private onPointerCancel = (event: PointerEvent): void => {
    if (event.pointerId !== this.pointerId) return;
    if (this.mode === "body") {
      this.lastVelocity = { x: 0, y: 0 };
      this.callbacks.onDragEnd(this.callbacks.getBodyOffset(), this.lastVelocity);
    } else if (this.mode === "anchor") {
      this.callbacks.onAnchorMoveEnd();
    }
    this.finish(event.pointerId);
  };

  private finish(pointerId: number): void {
    if (this.surface.hasPointerCapture(pointerId)) {
      this.surface.releasePointerCapture(pointerId);
    }
    this.pointerId = null;
    this.mode = null;
    this.activeAnchor = null;
    this.sampler.reset();
  }
}
