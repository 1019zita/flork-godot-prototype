import type { RigManifest } from "../../assets/rig-manifest";
import { length, subtract } from "../../physics/shared/vector";
import type {
  AnchorId, BodyDeformationPose, LimbId, LimbSnapshots, Vec2,
} from "../../physics/shared/types";

const SVG_NS = "http://www.w3.org/2000/svg";
type ManifestLimb = RigManifest["parts"]["limbs"][LimbId];

interface DebugNodes {
  restLine: SVGLineElement;
  currentLine: SVGLineElement;
  anchor: SVGCircleElement;
  tip: SVGCircleElement;
  lengthLabel: SVGTextElement;
  anchorLabel: SVGTextElement;
}

export class FlorkRig {
  private svg!: SVGSVGElement;
  private root!: SVGGElement;
  private armsRoot!: SVGGElement;
  private torso!: SVGGElement;
  private debugLayer!: SVGGElement;
  private bodyBoundsRect!: SVGRectElement;
  private limbPhysicsGroups = {} as Record<LimbId, SVGGElement>;
  private debugNodes = {} as Record<LimbId, DebugNodes>;
  private calibrationEnabled = false;

  constructor(private readonly host: HTMLElement, private manifest: RigManifest) {}

  async load(): Promise<void> {
    const response = await fetch(this.manifest.svg);
    if (!response.ok) throw new Error(`Failed to load runtime Flork SVG: ${response.status}`);
    this.host.innerHTML = await response.text();

    this.svg = this.requireElement<SVGSVGElement>("flork__rig");
    this.root = this.requireElement<SVGGElement>(this.manifest.rootElementId);
    this.armsRoot = this.requireElement<SVGGElement>("flork__arms_root");
    this.torso = this.requireElement<SVGGElement>(this.manifest.parts.torso.elementId);
    this.debugLayer = this.requireElement<SVGGElement>("flork__debug_overlay");
    this.requireElement(this.manifest.parts.body.elementId);
    this.requireElement(this.manifest.parts.head.elementId);
    this.requireElement(this.manifest.parts.face.elementId);
    for (const [id, config] of this.limbEntries()) {
      this.requireElement(config.elementId);
      this.limbPhysicsGroups[id] = this.requireElement<SVGGElement>(config.physicsElementId);
    }
    this.createDebugOverlay();
  }

  private limbEntries(): Array<[LimbId, ManifestLimb]> {
    return Object.entries(this.manifest.parts.limbs) as Array<[LimbId, ManifestLimb]>;
  }

  private requireElement<T extends Element = Element>(id: string): T {
    const element = this.host.querySelector(`#${id}`);
    if (!element) throw new Error(`Runtime rig is missing #${id}`);
    return element as T;
  }

  private createSvgElement<K extends keyof SVGElementTagNameMap>(
    tag: K,
    attributes: Record<string, string>,
  ): SVGElementTagNameMap[K] {
    const element = document.createElementNS(SVG_NS, tag);
    for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
    return element;
  }

  private createDebugOverlay(): void {
    this.debugLayer.replaceChildren();
    const bounds = this.manifest.bodyBounds;
    this.bodyBoundsRect = this.createSvgElement("rect", {
      class: "debug-body-bounds", x: String(bounds.x), y: String(bounds.y),
      width: String(bounds.width), height: String(bounds.height),
    });
    this.debugLayer.append(this.bodyBoundsRect);
    for (const [id, config] of this.limbEntries()) {
      const restLine = this.createSvgElement("line", { class: "debug-rest-vector" });
      const currentLine = this.createSvgElement("line", { class: "debug-current-vector" });
      const anchor = this.createSvgElement("circle", {
        class: "debug-anchor", r: "2.2", "data-anchor-id": config.anchorId,
      });
      const tip = this.createSvgElement("circle", { class: "debug-tip", r: "1.6" });
      const lengthLabel = this.createSvgElement("text", { class: "debug-length-label" });
      const anchorLabel = this.createSvgElement("text", { class: "debug-anchor-label" });
      anchorLabel.textContent = config.anchorId;
      this.debugLayer.append(restLine, currentLine, anchor, tip, lengthLabel, anchorLabel);
      this.debugNodes[id] = { restLine, currentLine, anchor, tip, lengthLabel, anchorLabel };
    }
    this.setCalibrationEnabled(false);
  }

  screenToRig(clientX: number, clientY: number): Vec2 {
    const point = this.svg.createSVGPoint();
    point.x = clientX;
    point.y = clientY;
    const matrix = this.svg.getScreenCTM();
    if (!matrix) return { x: 0, y: 0 };
    const local = point.matrixTransform(matrix.inverse());
    return { x: local.x, y: local.y };
  }

  /**
   * body 命中判定。`paddingCss` 为客户端 CSS 像素的命中区外扩量，用于穿透切换的滞回。
   */
  isBodyHit(point: Vec2, bodyOffset: Vec2, paddingCss = 0): boolean {
    const region = this.manifest.hitRegions[0];
    const padding = paddingCss === 0 ? 0 : paddingCss * this.userUnitsPerCssPixel();
    const dx = (point.x - region.center[0] - bodyOffset.x) / (region.radius[0] + padding);
    const dy = (point.y - region.center[1] - bodyOffset.y) / (region.radius[1] + padding);
    return dx * dx + dy * dy <= 1;
  }

  /** 1 个客户端 CSS 像素对应多少 rig 用户单位（由 SVG 的屏幕 CTM 比例得出）。 */
  private userUnitsPerCssPixel(): number {
    const matrix = this.svg.getScreenCTM();
    if (!matrix) return 1;
    const cssPerUnit = Math.hypot(matrix.a, matrix.b);
    return cssPerUnit === 0 ? 1 : 1 / cssPerUnit;
  }

  clampBodyOffset(offset: Vec2): Vec2 {
    const [x, y, width, height] = this.manifest.viewBox;
    const bounds = this.manifest.bodyBounds;
    const margin = 10;
    return {
      x: Math.min(x + width - margin - bounds.x - bounds.width, Math.max(x + margin - bounds.x, offset.x)),
      y: Math.min(y + height - margin - bounds.y - bounds.height, Math.max(y + margin - bounds.y, offset.y)),
    };
  }

  render(
    bodyOffset: Vec2,
    snapshots: LimbSnapshots,
    pose: BodyDeformationPose,
    layout?: { x: number; y: number; scale: number; rotation: number },
  ): void {
    const targetX = (layout ? layout.x : 71.0) + bodyOffset.x;
    const targetY = (layout ? layout.y : 68.5) + bodyOffset.y;
    const cScale = layout?.scale ?? 1;
    const cRot = layout?.rotation ?? 0;
    const tStr = `translate(${targetX} ${targetY}) rotate(${cRot}) scale(${cScale}) translate(-71.0 -68.5)`;
    this.root.setAttribute("transform", tStr);
    this.armsRoot.setAttribute("transform", tStr);
    this.bodyBoundsRect.setAttribute("transform", tStr);
    const pivot = this.manifest.physics.torso.pivot;
    this.torso.setAttribute(
      "transform",
      `translate(${pivot.x} ${pivot.y}) rotate(${pose.bendDegrees}) scale(${pose.scaleX} ${pose.scaleY}) translate(${-pivot.x} ${-pivot.y})`,
    );

    for (const snapshot of Object.values(snapshots)) {
      const config = this.manifest.parts.limbs[snapshot.id];
      const localAnchor = subtract(snapshot.anchor, bodyOffset);
      const vector = subtract(snapshot.tip, snapshot.anchor);
      const restAngle = Math.atan2(snapshot.restVector.y, snapshot.restVector.x);
      const angle = ((Math.atan2(vector.y, vector.x) - restAngle) * 180) / Math.PI;
      const stretch = snapshot.currentLength / Math.max(snapshot.restLength, 1e-6);
      this.limbPhysicsGroups[snapshot.id].setAttribute(
        "transform",
        `translate(${localAnchor.x} ${localAnchor.y}) rotate(${angle}) scale(${stretch}) translate(${-config.anchorLocal[0]} ${-config.anchorLocal[1]})`,
      );

      const nodes = this.debugNodes[snapshot.id];
      const restEnd = {
        x: snapshot.anchor.x + snapshot.restVector.x,
        y: snapshot.anchor.y + snapshot.restVector.y,
      };
      this.setLine(nodes.restLine, snapshot.anchor, restEnd);
      this.setLine(nodes.currentLine, snapshot.anchor, snapshot.tip);
      this.setPoint(nodes.anchor, snapshot.anchor);
      this.setPoint(nodes.tip, snapshot.tip);
      nodes.lengthLabel.setAttribute("x", String(snapshot.tip.x + 2));
      nodes.lengthLabel.setAttribute("y", String(snapshot.tip.y - 2));
      nodes.lengthLabel.textContent = snapshot.currentLength.toFixed(1);
      nodes.anchorLabel.setAttribute("x", String(snapshot.anchor.x + 2.8));
      nodes.anchorLabel.setAttribute("y", String(snapshot.anchor.y + 1));
    }
  }

  private setLine(element: SVGLineElement, from: Vec2, to: Vec2): void {
    element.setAttribute("x1", String(from.x));
    element.setAttribute("y1", String(from.y));
    element.setAttribute("x2", String(to.x));
    element.setAttribute("y2", String(to.y));
  }

  private setPoint(element: SVGCircleElement, point: Vec2): void {
    element.setAttribute("cx", String(point.x));
    element.setAttribute("cy", String(point.y));
  }

  setCalibrationEnabled(enabled: boolean): void {
    this.calibrationEnabled = enabled;
    for (const nodes of Object.values(this.debugNodes)) {
      nodes.anchor.classList.toggle("is-calibrating", enabled);
      nodes.anchor.style.pointerEvents = enabled ? "all" : "none";
    }
  }

  anchorFromTarget(target: EventTarget | null): AnchorId | null {
    if (!this.calibrationEnabled || !(target instanceof Element)) return null;
    return target.getAttribute("data-anchor-id") as AnchorId | null;
  }

  moveAnchor(anchorId: AnchorId, worldPoint: Vec2, bodyOffset: Vec2): void {
    const config = Object.values(this.manifest.parts.limbs).find((item) => item.anchorId === anchorId);
    if (!config) return;
    const local = subtract(worldPoint, bodyOffset);
    config.anchorLocal = [local.x, local.y];
  }

  getManifest(): RigManifest {
    return structuredClone(this.manifest);
  }

  maxCurrentLength(snapshots: LimbSnapshots): number {
    return Math.max(...Object.values(snapshots).map((item) => item.currentLength));
  }

  currentTipSpeed(snapshots: LimbSnapshots): number {
    return Math.max(...Object.values(snapshots).map((item) => length(item.velocity)));
  }
}
