import type { SceneLayoutConfig } from "./scene-layout";
import tableAssetUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/table_gray_cloth.png";
import rawStoneAssetUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/raw_stone_gray_handdrawn.png";
import flashlightAssetUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/flashlight_handdrawn.png";
import markerBodyAssetUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/marker_body.png";
import markerCapAssetUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/marker_cap.png";
import digitalScaleAssetUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/digital_scale.png";
import {
  rawStoneOpenAssetUrl,
  stoolAssetUrl,
  handFanAssetUrl,
  magnifierAssetUrl,
  stoneCutterAssetUrl,
  jadeTrayAssetUrl,
  jadeImperialAssetUrl,
  jadeLightGreenAssetUrl,
  jadePebblesAssetUrl,
  bubbleWaitingAssetUrl,
  bubbleLooksGoodAssetUrl,
  bubbleCuttingAssetUrl,
  bubbleOpenedGreenAssetUrl,
  bubbleOopsAssetUrl,
  fxDustAssetUrl,
  fxSweatAssetUrl,
  fxSparkleAssetUrl,
  fxCloudAssetUrl,
} from "./state-asset-urls";
import { SEMANTIC_ANCHORS, WORKSHOP_VIEW_BOX } from "../../animation/spatial-foundation";

const SVG_NS = "http://www.w3.org/2000/svg";

export { WORKSHOP_VIEW_BOX };

export type WorkshopObjectId =
  | "table"
  | "raw_stone"
  | "flashlight"
  | "marker"
  | "marker_cap"
  | "digital_scale"
  | "raw_stone_open_green"
  | "small_stool"
  | "hand_fan"
  | "magnifier"
  | "stone_cutter"
  | "jade_tray"
  | "jade_polished_imperial"
  | "jade_polished_light_green"
  | "jade_pebbles"
  | "bubble_waiting"
  | "bubble_looks_good"
  | "bubble_cutting"
  | "bubble_opened_green"
  | "bubble_oops"
  | "fx_stone_dust"
  | "fx_sweat_drop"
  | "fx_green_sparkle"
  | "fx_dark_cloud";

export type WorkshopObjectLayer = "table" | "props" | "held" | "rear" | "stash";

export interface WorkshopObjectTransform {
  x: number;
  y: number;
  scale: number;
  rotation: number;
}

export interface WorkshopObjectDefinition {
  id: WorkshopObjectId;
  assetUrl: string;
  width: number;
  height: number;
  transform: WorkshopObjectTransform;
  className: string;
  layer: WorkshopObjectLayer;
  stateOnly: boolean;
}

interface WorkshopObjectNode {
  definition: WorkshopObjectDefinition;
  transform: WorkshopObjectTransform;
  group: SVGGElement;
}
export const OBJECT_DEFINITIONS: WorkshopObjectDefinition[] = [
  {
    id: "table",
    assetUrl: tableAssetUrl,
    width: 146.28,
    height: 76.58,
    transform: { x: 70.0, y: 90.3, scale: 1, rotation: 0 },
    className: "workshop-object workshop-table",
    layer: "table",
    stateOnly: false,
  },
  {
    id: "raw_stone",
    assetUrl: rawStoneAssetUrl,
    width: 30.27,
    height: 22.93,
    transform: { x: SEMANTIC_ANCHORS.stoneRestCenter.x, y: SEMANTIC_ANCHORS.stoneRestCenter.y, scale: 1, rotation: 0 },
    className: "workshop-object workshop-stone",
    layer: "props",
    stateOnly: false,
  },
  {
    id: "digital_scale",
    assetUrl: digitalScaleAssetUrl,
    width: 35.42,
    height: 20.93,
    transform: { x: 38.0, y: 66.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-tool",
    layer: "props",
    stateOnly: false,
  },
  {
    id: "marker",
    assetUrl: markerBodyAssetUrl,
    width: 20.0,
    height: 14.0,
    transform: { x: 104.12, y: 64.06, scale: 1, rotation: 12 },
    className: "workshop-object workshop-tool",
    layer: "props",
    stateOnly: false,
  },
  {
    id: "marker_cap",
    assetUrl: markerCapAssetUrl,
    width: 7.68,
    height: 5.52,
    transform: { x: 104.65, y: 68.73, scale: 1, rotation: 0 },
    className: "workshop-object workshop-tool",
    layer: "props",
    stateOnly: false,
  },
  {
    id: "flashlight",
    assetUrl: flashlightAssetUrl,
    width: 27.66,
    height: 19.85,
    transform: { x: 114.0, y: 67.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-tool",
    layer: "props",
    stateOnly: false,
  },

  // ======== Boss-state objects (hidden by default; states toggle visibility) ========
  {
    id: "small_stool",
    assetUrl: stoolAssetUrl,
    width: 23.93,
    height: 18.4,
    transform: { x: 42.0, y: 113.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-state-object",
    layer: "rear",
    stateOnly: true,
  },
  {
    id: "hand_fan",
    assetUrl: handFanAssetUrl,
    width: 25.91,
    height: 26.24,
    transform: { x: 52.0, y: 52.0, scale: 1, rotation: -14 },
    className: "workshop-object workshop-state-object",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "magnifier",
    assetUrl: magnifierAssetUrl,
    width: 21.95,
    height: 25.08,
    transform: { x: 82.0, y: 58.0, scale: 1, rotation: 18 },
    className: "workshop-object workshop-state-object",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "stone_cutter",
    assetUrl: stoneCutterAssetUrl,
    width: 35.89,
    height: 23.68,
    transform: { x: 118.0, y: 69.0, scale: 2, rotation: 0 },
    className: "workshop-object workshop-state-object",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "raw_stone_open_green",
    assetUrl: rawStoneOpenAssetUrl,
    width: 33.25,
    height: 25.16,
    transform: { x: 88.0, y: 64.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-stone",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "jade_tray",
    assetUrl: jadeTrayAssetUrl,
    width: 37.62,
    height: 19.55,
    transform: { x: 40.0, y: 71.5, scale: 1, rotation: 0 },
    className: "workshop-object workshop-state-object",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "jade_polished_imperial",
    assetUrl: jadeImperialAssetUrl,
    width: 28.71,
    height: 20.87,
    transform: { x: 40.0, y: 62.0, scale: 0.85, rotation: 0 },
    className: "workshop-object workshop-state-object",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "jade_polished_light_green",
    assetUrl: jadeLightGreenAssetUrl,
    width: 26.07,
    height: 18.4,
    transform: { x: 55.0, y: 63.0, scale: 0.8, rotation: -8 },
    className: "workshop-object workshop-state-object",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "jade_pebbles",
    assetUrl: jadePebblesAssetUrl,
    width: 25.41,
    height: 17.0,
    transform: { x: 100.0, y: 72.5, scale: 0.9, rotation: 0 },
    className: "workshop-object workshop-state-object",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "bubble_waiting",
    assetUrl: bubbleWaitingAssetUrl,
    width: 33.5,
    height: 27.23,
    transform: { x: 100.0, y: 6.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-bubble",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "bubble_looks_good",
    assetUrl: bubbleLooksGoodAssetUrl,
    width: 35.48,
    height: 27.23,
    transform: { x: 100.0, y: 6.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-bubble",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "bubble_cutting",
    assetUrl: bubbleCuttingAssetUrl,
    width: 33.0,
    height: 26.81,
    transform: { x: 100.0, y: 6.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-bubble",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "bubble_opened_green",
    assetUrl: bubbleOpenedGreenAssetUrl,
    width: 35.06,
    height: 29.95,
    transform: { x: 100.0, y: 6.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-bubble",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "bubble_oops",
    assetUrl: bubbleOopsAssetUrl,
    width: 32.01,
    height: 28.79,
    transform: { x: 100.0, y: 6.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-bubble",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "fx_stone_dust",
    assetUrl: fxDustAssetUrl,
    width: 19.39,
    height: 13.45,
    transform: { x: 122.0, y: 56.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-fx",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "fx_sweat_drop",
    assetUrl: fxSweatAssetUrl,
    width: 14.77,
    height: 16.34,
    transform: { x: 104.5, y: 24.0, scale: 1, rotation: 12 },
    className: "workshop-object workshop-fx",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "fx_green_sparkle",
    assetUrl: fxSparkleAssetUrl,
    width: 18.07,
    height: 17.66,
    transform: { x: 96.0, y: 30.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-fx",
    layer: "props",
    stateOnly: true,
  },
  {
    id: "fx_dark_cloud",
    assetUrl: fxCloudAssetUrl,
    width: 22.94,
    height: 17.08,
    transform: { x: 96.0, y: 28.0, scale: 1, rotation: 0 },
    className: "workshop-object workshop-fx",
    layer: "props",
    stateOnly: true,
  },
];

export class WorkshopScene {
  private svg!: SVGSVGElement;
  private rearLayer!: SVGGElement;
  private stashLayer!: SVGGElement;
  private tableLayer!: SVGGElement;
  private propsLayer!: SVGGElement;
  private heldLayer!: SVGGElement;
  private readonly objects = new Map<WorkshopObjectId, WorkshopObjectNode>();
  private readonly hiddenObjects = new Set<WorkshopObjectId>();
  private readonly homeTransforms = new Map<WorkshopObjectId, WorkshopObjectTransform>();

  constructor(private readonly mountTarget: SVGSVGElement | HTMLElement) {
    for (const def of OBJECT_DEFINITIONS) {
      this.homeTransforms.set(def.id, { ...def.transform });
    }
  }

  mount(): void {
    if (this.mountTarget instanceof SVGSVGElement) {
      this.svg = this.mountTarget;
    } else {
      const existingSvg = this.mountTarget.querySelector<SVGSVGElement>("#flork__rig");
      if (existingSvg) {
        this.svg = existingSvg;
      } else {
        this.svg = document.createElementNS(SVG_NS, "svg");
        this.svg.id = "workshop-scene-svg";
        this.svg.setAttribute("viewBox", WORKSHOP_VIEW_BOX);
        this.svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
        this.svg.setAttribute("aria-hidden", "true");
        this.svg.classList.add("workshop-scene-svg");
        this.mountTarget.replaceChildren(this.svg);
      }
    }

    // Resolve or create layer groups
    this.rearLayer = this.ensureRearLayer("workshop__rear_layer");
    this.tableLayer = this.ensureLayer("workshop__table_layer");
    this.stashLayer = this.ensureStashLayer("workshop__stash_layer");
    this.propsLayer = this.ensureLayer("workshop__props_layer");
    this.heldLayer = this.ensureHeldLayer("workshop__held_layer");

    this.rearLayer.replaceChildren();
    this.tableLayer.replaceChildren();
    this.propsLayer.replaceChildren();
    this.heldLayer.replaceChildren();
    this.objects.clear();
    this.hiddenObjects.clear();

    for (const definition of OBJECT_DEFINITIONS) {
      const group = document.createElementNS(SVG_NS, "g");
      group.id = `workshop-object-${definition.id}`;
      group.dataset.sceneObject = definition.id;
      group.setAttribute("class", definition.className);
      group.setAttribute("pointer-events", "none");

      const image = document.createElementNS(SVG_NS, "image");
      image.setAttribute("href", definition.assetUrl);
      image.setAttribute("x", String(-definition.width / 2));
      image.setAttribute("y", String(-definition.height / 2));
      image.setAttribute("width", String(definition.width));
      image.setAttribute("height", String(definition.height));
      image.setAttribute("preserveAspectRatio", "none");
      image.setAttribute("draggable", "false");
      group.append(image);

      if (definition.layer === "table") {
        this.tableLayer.append(group);
      } else if (definition.layer === "rear") {
        this.rearLayer.append(group);
      } else if (definition.layer === "held") {
        this.heldLayer.append(group);
      } else {
        this.propsLayer.append(group);
      }

      const home = this.homeTransforms.get(definition.id) ?? definition.transform;
      const transform = { ...home };
      const node = { definition, transform, group };
      this.objects.set(definition.id, node);
      this.applyTransform(node);

      // Extras start hidden; base objects visible
      if (definition.stateOnly) {
        this.hiddenObjects.add(definition.id);
      }
    }
    this.refreshVisibility();
  }

  getObjectIds(): WorkshopObjectId[] {
    return OBJECT_DEFINITIONS.map((def) => def.id);
  }

  getObjectDefinition(id: WorkshopObjectId): WorkshopObjectDefinition {
    const node = this.objects.get(id);
    if (node) return node.definition;
    const def = OBJECT_DEFINITIONS.find((item) => item.id === id);
    if (!def) {
      throw new Error(`Workshop scene is missing object definition: ${id}`);
    }
    return def;
  }

  isObjectVisible(id: WorkshopObjectId): boolean {
    this.requireObject(id);
    return !this.hiddenObjects.has(id);
  }

  setObjectVisible(id: WorkshopObjectId, visible: boolean): void {
    this.requireObject(id);
    if (visible) {
      this.hiddenObjects.delete(id);
    } else {
      this.hiddenObjects.add(id);
    }
    this.refreshVisibility();
  }

  private refreshVisibility(): void {
    for (const [id, node] of this.objects) {
      node.group.style.display = this.hiddenObjects.has(id) ? "none" : "";
    }
  }

  getSvgElement(): SVGSVGElement {
    return this.svg;
  }

  setHomeLayout(layout: SceneLayoutConfig): void {
    for (const [key, transform] of Object.entries(layout.objects)) {
      if (key !== "character") {
        const id = key as WorkshopObjectId;
        this.homeTransforms.set(id, { ...transform });
      }
    }
  }

  applyLayout(layout: SceneLayoutConfig): void {
    for (const [key, transform] of Object.entries(layout.objects)) {
      if (key !== "character") {
        const id = key as WorkshopObjectId;
        if (this.objects.has(id)) {
          this.setObjectTransform(id, transform);
        }
      }
    }
  }

  getRestTransform(id: WorkshopObjectId): WorkshopObjectTransform {
    this.requireObject(id);
    const home = this.homeTransforms.get(id);
    if (home) {
      return { ...home };
    }
    return { ...this.requireObject(id).definition.transform };
  }

  getObjectTransform(id: WorkshopObjectId): WorkshopObjectTransform {
    return { ...this.requireObject(id).transform };
  }

  getMutableObjectTransform(id: WorkshopObjectId): WorkshopObjectTransform {
    return this.requireObject(id).transform;
  }

  refreshObject(id: WorkshopObjectId): void {
    this.applyTransform(this.requireObject(id));
  }

  setObjectTransform(id: WorkshopObjectId, transform: Partial<WorkshopObjectTransform>): void {
    const node = this.requireObject(id);
    Object.assign(node.transform, transform);
    this.applyTransform(node);
  }

  setObjectPosition(id: WorkshopObjectId, position: { x: number; y: number }): void {
    this.setObjectTransform(id, position);
  }

  setObjectLayer(id: WorkshopObjectId, targetLayer: "props" | "held" | "rear" | "stash"): void {
    const node = this.requireObject(id);
    const destination =
      targetLayer === "held"
        ? this.heldLayer
        : targetLayer === "rear"
          ? this.rearLayer
          : targetLayer === "stash"
            ? this.stashLayer
            : this.propsLayer;
    if (node.group.parentNode !== destination) {
      destination.append(node.group);
    }
  }

  resetObject(id: WorkshopObjectId): void {
    const node = this.requireObject(id);
    const home = this.homeTransforms.get(id) ?? node.definition.transform;
    node.transform = { ...home };

    if (node.definition.layer === "table") {
      this.tableLayer.append(node.group);
    } else if (node.definition.layer === "rear") {
      this.rearLayer.append(node.group);
    } else if (node.definition.layer === "held") {
      this.heldLayer.append(node.group);
    } else {
      this.propsLayer.append(node.group);
    }

    if (node.definition.stateOnly) {
      this.hiddenObjects.add(id);
    } else {
      this.hiddenObjects.delete(id);
    }

    this.applyTransform(node);
    this.refreshVisibility();
  }

  resetObjects(): void {
    for (const id of this.objects.keys()) {
      this.resetObject(id);
    }
  }

  private applyTransform(node: WorkshopObjectNode): void {
    const { x, y, scale, rotation } = node.transform;
    node.group.setAttribute(
      "transform",
      `translate(${x} ${y}) rotate(${rotation}) scale(${scale})`,
    );
  }

  private requireObject(id: WorkshopObjectId): WorkshopObjectNode {
    const node = this.objects.get(id);
    if (!node) throw new Error(`Workshop scene is missing object: ${id}`);
    return node;
  }

  private ensureLayer(id: string): SVGGElement {
    let layer = this.svg.querySelector<SVGGElement>(`#${id}`);
    if (!layer) {
      layer = document.createElementNS(SVG_NS, "g");
      layer.id = id;
      this.svg.append(layer);
    }
    return layer;
  }

  private ensureRearLayer(id: string): SVGGElement {
    let layer = this.svg.querySelector<SVGGElement>(`#${id}`);
    const florkRoot = this.svg.querySelector("#flork__root");
    if (!layer) {
      layer = document.createElementNS(SVG_NS, "g");
      layer.id = id;
      if (florkRoot) {
        this.svg.insertBefore(layer, florkRoot);
      } else {
        this.svg.prepend(layer);
      }
    } else if (florkRoot && layer.nextSibling !== florkRoot) {
      this.svg.insertBefore(layer, florkRoot);
    }
    return layer;
  }

  /**
   * Stash layer sits between the character root and the table layer: props
   * stored behind the stall are occluded by the tablecloth, and while being
   * drawn out they render in front of the boss but behind the table edge —
   * the "retrieve from behind the counter" read.
   */
  private ensureStashLayer(id: string): SVGGElement {
    let layer = this.svg.querySelector<SVGGElement>(`#${id}`);
    const tableLayer = this.svg.querySelector("#workshop__table_layer");
    if (!layer) {
      layer = document.createElementNS(SVG_NS, "g");
      layer.id = id;
      if (tableLayer) {
        this.svg.insertBefore(layer, tableLayer);
      } else {
        this.svg.prepend(layer);
      }
    } else if (tableLayer && layer.nextSibling !== tableLayer) {
      this.svg.insertBefore(layer, tableLayer);
    }
    return layer;
  }

  private ensureHeldLayer(id: string): SVGGElement {
    let layer = this.svg.querySelector<SVGGElement>(`#${id}`);
    if (!layer) {
      layer = document.createElementNS(SVG_NS, "g");
      layer.id = id;
    }
    const armsRoot = this.svg.querySelector("#flork__arms_root");
    if (armsRoot) {
      this.svg.insertBefore(layer, armsRoot.nextSibling);
    } else {
      const debugOverlay = this.svg.querySelector("#flork__debug_overlay");
      if (debugOverlay) {
        this.svg.insertBefore(layer, debugOverlay);
      } else if (layer.parentNode !== this.svg) {
        this.svg.append(layer);
      }
    }
    return layer;
  }
}
