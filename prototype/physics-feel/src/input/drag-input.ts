import type { AnchorId, Vec2 } from "../physics/types";
import type { FlorkRig } from "../rig/flork-rig";

interface PointerSample {
  point: Vec2;
  time: number;
}

export interface DragCallbacks {
  getBodyOffset(): Vec2;
  onDragStart(bodyOffset: Vec2): void;
  onDragMove(bodyOffset: Vec2, velocity: Vec2): void;
  onDragEnd(bodyOffset: Vec2, releaseVelocity: Vec2): void;
  onAnchorMove(anchorId: AnchorId, worldPoint: Vec2): void;
  onAnchorMoveEnd(): void;
}

export class DragInput {
  private pointerId: number | null = null;
  private mode: "body" | "anchor" | null = null;
  private activeAnchor: AnchorId | null = null;
  private pointerStart: Vec2 = { x: 0, y: 0 };
  private bodyStart: Vec2 = { x: 0, y: 0 };
  private samples: PointerSample[] = [];
  private lastVelocity: Vec2 = { x: 0, y: 0 };

  constructor(
    private readonly surface: HTMLElement,
    private readonly rig: FlorkRig,
    private readonly callbacks: DragCallbacks,
  ) {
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
      this.samples = [];
      this.addSample(point, event.timeStamp);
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
    this.addSample(point, event.timeStamp);
    const nextOffset = this.rig.clampBodyOffset({
      x: this.bodyStart.x + point.x - this.pointerStart.x,
      y: this.bodyStart.y + point.y - this.pointerStart.y,
    });
    this.lastVelocity = this.estimateVelocity();
    this.callbacks.onDragMove(nextOffset, this.lastVelocity);
    event.preventDefault();
  };

  private onPointerUp = (event: PointerEvent): void => {
    if (event.pointerId !== this.pointerId) return;
    if (this.mode === "body") {
      const point = this.rig.screenToRig(event.clientX, event.clientY);
      this.addSample(point, event.timeStamp);
      this.lastVelocity = this.estimateVelocity();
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
    this.samples = [];
  }

  private addSample(point: Vec2, time: number): void {
    this.samples.push({ point, time });
    const cutoff = time - 120;
    this.samples = this.samples.filter((sample) => sample.time >= cutoff).slice(-12);
  }

  private estimateVelocity(): Vec2 {
    if (this.samples.length < 2) return { x: 0, y: 0 };
    const newest = this.samples[this.samples.length - 1];
    const origin = this.samples[0].time;
    let weightSum = 0;
    let timeMean = 0;
    let xMean = 0;
    let yMean = 0;

    this.samples.forEach((sample, index) => {
      const weight = 1 + index / Math.max(1, this.samples.length - 1);
      const time = (sample.time - origin) / 1000;
      weightSum += weight;
      timeMean += weight * time;
      xMean += weight * sample.point.x;
      yMean += weight * sample.point.y;
    });
    timeMean /= weightSum;
    xMean /= weightSum;
    yMean /= weightSum;

    let denominator = 0;
    let xNumerator = 0;
    let yNumerator = 0;
    for (let index = 0; index < this.samples.length; index += 1) {
      const sample = this.samples[index];
      const weight = 1 + index / Math.max(1, this.samples.length - 1);
      const time = (sample.time - origin) / 1000;
      const centered = time - timeMean;
      denominator += weight * centered * centered;
      xNumerator += weight * centered * (sample.point.x - xMean);
      yNumerator += weight * centered * (sample.point.y - yMean);
    }

    if (denominator < 1e-7 || newest.time === origin) return { x: 0, y: 0 };
    return {
      x: xNumerator / denominator,
      y: yNumerator / denominator,
    };
  }
}
