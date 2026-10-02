import { length, subtract } from "../physics/physics-guards";
import { TORSO_PIVOT } from "../physics/body-deformation";
import type {
  AnchorId,
  BodyDeformationPose,
  LimbId,
  LimbSnapshot,
  RigManifest,
  Vec2,
} from "../physics/types";

const SVG_NS = "http://www.w3.org/2000/svg";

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
  private character!: SVGGElement;
  private torsoShell!: SVGGElement;
  private debugLayer!: SVGGElement;
  private bodyBoundsRect!: SVGRectElement;
  private limbGroups = {} as Record<LimbId, SVGGElement>;
  private debugNodes = {} as Record<LimbId, DebugNodes>;
  private calibrationEnabled = false;

  constructor(
    private readonly host: HTMLElement,
    private manifest: RigManifest,
  ) {}

  async load(): Promise<void> {
    const response = await fetch("/runtime/flork.prototype.svg");
    if (!response.ok) {
      throw new Error(`Failed to load runtime Flork SVG: ${response.status}`);
    }
    this.host.innerHTML = await response.text();

    this.svg = this.requireElement<SVGSVGElement>("flork-prototype-svg");
    this.character = this.requireElement<SVGGElement>("flork-character");
    this.torsoShell = this.requireElement<SVGGElement>("flork-torso-shell");
    this.debugLayer = this.requireElement<SVGGElement>("flork-debug-overlay");
    this.requireElement<SVGGElement>(this.manifest.parts.body);
    this.requireElement<SVGGElement>(this.manifest.parts.face);

    for (const config of Object.values(this.manifest.limbs)) {
      this.limbGroups[config.id] = this.requireElement<SVGGElement>(config.elementId);
    }

    this.createDebugOverlay();
  }

  private requireElement<T extends Element>(id: string): T {
    const element = this.host.querySelector(`#${id}`);
    if (!element) throw new Error(`Runtime rig is missing #${id}`);
    return element as T;
  }

  private createSvgElement<K extends keyof SVGElementTagNameMap>(
    tag: K,
    attributes: Record<string, string>,
  ): SVGElementTagNameMap[K] {
    const element = document.createElementNS(SVG_NS, tag);
    for (const [name, value] of Object.entries(attributes)) {
      element.setAttribute(name, value);
    }
    return element;
  }

  private createDebugOverlay(): void {
    this.debugLayer.replaceChildren();
    const bounds = this.manifest.bodyBounds;
    this.bodyBoundsRect = this.createSvgElement("rect", {
      class: "debug-body-bounds",
      x: String(bounds.x),
      y: String(bounds.y),
      width: String(bounds.width),
      height: String(bounds.height),
    });
    this.debugLayer.append(this.bodyBoundsRect);

    for (const config of Object.values(this.manifest.limbs)) {
      const restLine = this.createSvgElement("line", { class: "debug-rest-vector" });
      const currentLine = this.createSvgElement("line", { class: "debug-current-vector" });
      const anchor = this.createSvgElement("circle", {
        class: "debug-anchor",
        r: "2.2",
        "data-anchor-id": config.anchorId,
      });
      const tip = this.createSvgElement("circle", {
        class: "debug-tip",
        r: "1.6",
      });
      const lengthLabel = this.createSvgElement("text", {
        class: "debug-length-label",
      });
      const anchorLabel = this.createSvgElement("text", {
        class: "debug-anchor-label",
      });
      anchorLabel.textContent = config.anchorId;
      this.debugLayer.append(
        restLine,
        currentLine,
        anchor,
        tip,
        lengthLabel,
        anchorLabel,
      );
      this.debugNodes[config.id] = {
        restLine,
        currentLine,
        anchor,
        tip,
        lengthLabel,
        anchorLabel,
      };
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

  isBodyHit(point: Vec2, bodyOffset: Vec2): boolean {
    const bounds = this.manifest.bodyBounds;
    const center = {
      x: bounds.x + bounds.width / 2 + bodyOffset.x,
      y: bounds.y + bounds.height / 2 + bodyOffset.y,
    };
    const normalizedX = (point.x - center.x) / (bounds.width * 0.54);
    const normalizedY = (point.y - center.y) / (bounds.height * 0.54);
    return normalizedX * normalizedX + normalizedY * normalizedY <= 1;
  }

  clampBodyOffset(offset: Vec2): Vec2 {
    const viewBox = this.svg.viewBox.baseVal;
    const bounds = this.manifest.bodyBounds;
    const margin = 10;
    return {
      x: Math.min(
        viewBox.x + viewBox.width - margin - (bounds.x + bounds.width),
        Math.max(viewBox.x + margin - bounds.x, offset.x),
      ),
      y: Math.min(
        viewBox.y + viewBox.height - margin - (bounds.y + bounds.height),
        Math.max(viewBox.y + margin - bounds.y, offset.y),
      ),
    };
  }

  render(
    bodyOffset: Vec2,
    snapshots: Record<LimbId, LimbSnapshot>,
    bodyPose: BodyDeformationPose,
  ): void {
    this.character.setAttribute(
      "transform",
      `translate(${bodyOffset.x} ${bodyOffset.y})`,
    );
    this.bodyBoundsRect.setAttribute(
      "transform",
      `translate(${bodyOffset.x} ${bodyOffset.y})`,
    );
    this.torsoShell.setAttribute(
      "transform",
      [
        `translate(${TORSO_PIVOT.x} ${TORSO_PIVOT.y})`,
        `rotate(${bodyPose.bendDegrees})`,
        `scale(${bodyPose.scaleX} ${bodyPose.scaleY})`,
        `translate(${-TORSO_PIVOT.x} ${-TORSO_PIVOT.y})`,
      ].join(" "),
    );

    for (const snapshot of Object.values(snapshots)) {
      const config = this.manifest.limbs[snapshot.id];
      const localAnchor = subtract(snapshot.anchor, bodyOffset);
      const currentVector = subtract(snapshot.tip, snapshot.anchor);
      const restAngle = Math.atan2(snapshot.restVector.y, snapshot.restVector.x);
      const currentAngle = Math.atan2(currentVector.y, currentVector.x);
      const deltaDegrees = ((currentAngle - restAngle) * 180) / Math.PI;
      const stretch = snapshot.currentLength / Math.max(snapshot.restLength, 1e-6);
      this.limbGroups[snapshot.id].setAttribute(
        "transform",
        [
          `translate(${localAnchor.x} ${localAnchor.y})`,
          `rotate(${deltaDegrees})`,
          `scale(${stretch})`,
          `translate(${-config.anchor.x} ${-config.anchor.y})`,
        ].join(" "),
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
    const value = target.getAttribute("data-anchor-id");
    return value as AnchorId | null;
  }

  moveAnchor(anchorId: AnchorId, worldPoint: Vec2, bodyOffset: Vec2): void {
    const config = Object.values(this.manifest.limbs).find(
      (candidate) => candidate.anchorId === anchorId,
    );
    if (!config) return;
    config.anchor = subtract(worldPoint, bodyOffset);
  }

  getManifest(): RigManifest {
    return structuredClone(this.manifest);
  }

  replaceManifest(manifest: RigManifest): void {
    this.manifest = structuredClone(manifest);
    this.createDebugOverlay();
  }

  maxCurrentLength(snapshots: Record<LimbId, LimbSnapshot>): number {
    return Math.max(...Object.values(snapshots).map((item) => item.currentLength));
  }

  currentTipSpeed(snapshots: Record<LimbId, LimbSnapshot>): number {
    return Math.max(...Object.values(snapshots).map((item) => length(item.velocity)));
  }
}
