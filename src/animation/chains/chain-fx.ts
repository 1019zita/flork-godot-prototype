import type { WorkshopObjectId, WorkshopScene } from "../../render/workshop/workshop-scene";

/**
 * Scene-level visual effects for action chains. All state is a pure function
 * of timeline time (scrub/loop safe). Overlays live inside the workshop SVG's
 * props layer so they sit above props but below the arms/held layers.
 */

const MARK_PATH_ID = "chain-mark-line";
const MARK_CLIP_ID = "chain-mark-clip";
const BLADE_FX_ID = "chain-blade-fx";

const SVG_NS = "http://www.w3.org/2000/svg";

function propsLayer(scene: WorkshopScene): SVGGElement | null {
  const svg = scene.getSvgElement() as unknown as SVGGElement | null;
  // Headless/test environments may provide a minimal scene SVG without DOM
  // queries — the fx simply do not render there.
  if (!svg || typeof svg.querySelector !== "function") return null;
  return svg.querySelector<SVGGElement>("#workshop__props_layer");
}

/**
 * The cut-line mark is parented INSIDE the raw stone's object group with
 * stone-local coordinates, so it rides every push/slide/carry of the stone
 * and keeps the stone's z-order (no separate fixed layer).
 */
function stoneGroup(scene: WorkshopScene): SVGGElement | null {
  const svg = scene.getSvgElement() as unknown as SVGGElement | null;
  if (!svg || typeof svg.querySelector !== "function") return null;
  return svg.querySelector<SVGGElement>("#workshop-object-raw_stone");
}

function ensureElement(
  scene: WorkshopScene,
  id: string,
  create: (el: SVGElement) => void,
): SVGElement | null {
  const layer = stoneGroup(scene) ?? propsLayer(scene);
  if (!layer) return null;
  let el = layer.querySelector<SVGElement>(`#${id}`);
  if (!el) {
    el = document.createElementNS(SVG_NS, "g");
    el.setAttribute("id", id);
    create(el);
    layer.append(el);
  }
  return el;
}

/**
 * Ensures the progressive cut-line mark exists and reflects state at time t.
 * The mark is a BLACK DASHED stroke revealed by a clip rect that grows along
 * the nib's travel direction (top → bottom on the stone's right edge).
 * `progress` ∈ [0,1]; outside the draw window the mark is hidden.
 */
export function updateMarkLine(
  scene: WorkshopScene,
  pathD: string,
  progress: number,
  visible: boolean,
  pathBounds: { minY: number; maxY: number },
): void {
  const layer = propsLayer(scene);
  if (!layer) return;
  const group = ensureElement(scene, MARK_PATH_ID, (g) => {
    const clip = document.createElementNS(SVG_NS, "clipPath");
    clip.setAttribute("id", MARK_CLIP_ID);
    const rect = document.createElementNS(SVG_NS, "rect");
    rect.setAttribute("x", "-50");
    rect.setAttribute("width", "300");
    rect.setAttribute("y", "0");
    rect.setAttribute("height", "0");
    clip.append(rect);
    const path = document.createElementNS(SVG_NS, "path");
    path.setAttribute("fill", "none");
    path.setAttribute("stroke", "#26251f");
    path.setAttribute("stroke-width", "0.85");
    path.setAttribute("stroke-linecap", "round");
    path.setAttribute("stroke-dasharray", "1.3 0.95");
    path.setAttribute("clip-path", `url(#${MARK_CLIP_ID})`);
    g.append(clip, path);
  });
  if (!group) return;
  group.style.display = visible ? "inline" : "none";
  if (!visible) return;
  const path = group.querySelector<SVGPathElement>("path");
  const rect = group.querySelector<SVGRectElement>("rect");
  if (!path || !rect) return;
  if (path.getAttribute("d") !== pathD) path.setAttribute("d", pathD);
  const clamped = Math.max(0, Math.min(1, progress));
  const revealY = pathBounds.minY + (pathBounds.maxY - pathBounds.minY) * clamped;
  rect.setAttribute("y", pathBounds.minY.toFixed(2));
  rect.setAttribute("height", Math.max(0, revealY - pathBounds.minY).toFixed(2));
}

export interface BladeFxState {
  /** absolute world position of the blade hub (scene units) */
  hub: { x: number; y: number };
  radius: number;
  /** accumulated rotation in degrees (pure function of time upstream) */
  rotation: number;
  visible: boolean;
}

/** Spinning blade highlight ring over the cutter's disc (props layer). */
export function updateBladeFx(scene: WorkshopScene, state: BladeFxState): void {
  const layer = propsLayer(scene);
  if (!layer) return;
  let group = layer.querySelector<SVGGElement>(`#${BLADE_FX_ID}`);
  if (!group) {
    group = document.createElementNS(SVG_NS, "g");
    group.id = BLADE_FX_ID;
    const ring = document.createElementNS(SVG_NS, "circle");
    ring.setAttribute("fill", "none");
    ring.setAttribute("stroke", "#5a5a58");
    ring.setAttribute("stroke-width", "0.5");
    ring.setAttribute("stroke-dasharray", "2.2 1.6");
    ring.setAttribute("opacity", "0.55");
    group.append(ring);
    layer.append(group);
  }
  group.style.display = state.visible ? "inline" : "none";
  if (!state.visible) return;
  const ring = group.querySelector<SVGCircleElement>("circle");
  if (!ring) return;
  ring.setAttribute("cx", state.hub.x.toFixed(3));
  ring.setAttribute("cy", state.hub.y.toFixed(3));
  ring.setAttribute("r", (state.radius * 0.62).toFixed(3));
  ring.setAttribute("transform", `rotate(${state.rotation.toFixed(2)} ${state.hub.x.toFixed(3)} ${state.hub.y.toFixed(3)})`);
}

/** Remove chain overlays (used when their chain is fully reset). */
export function hideChainOverlays(scene: WorkshopScene): void {
  const layer = propsLayer(scene);
  const stone = stoneGroup(scene);
  for (const id of [MARK_PATH_ID, BLADE_FX_ID]) {
    const el = layer?.querySelector<SVGElement>(`#${id}`) ?? stone?.querySelector<SVGElement>(`#${id}`);
    if (el) el.style.display = "none";
  }
}

/**
 * Keep the raw stone's group rendered after (above) the cutter's within the
 * props layer while the stone is seated/fed — the stone reads as in front of
 * the machine. DOM-less environments no-op.
 */
export function updateStoneOverCutter(scene: WorkshopScene, active: boolean): void {
  const svg = scene.getSvgElement() as unknown as SVGGElement | null;
  if (!svg || typeof svg.querySelector !== "function") return;
  const stoneGroup = svg.querySelector<SVGGElement>("#workshop-object-raw_stone");
  const cutterGroup = svg.querySelector<SVGGElement>("#workshop-object-stone_cutter");
  if (!stoneGroup || !cutterGroup) return;
  if (active && stoneGroup.nextSibling !== cutterGroup) {
    cutterGroup.after(stoneGroup);
  }
}

export interface ShakeSubject {
  id: WorkshopObjectId;
  base: { x: number; y: number; rotation: number };
  /** how much of the shake rotation this subject takes (0..1) */
  rotShare?: number;
}

/**
 * Cartoon table wobble: a damped oscillation applied to the table and
 * everything resting on it. Pure function of time — call every frame with
 * `elapsed` = time since the impact (negative/0 → rest).
 */
export function updateTableShake(
  scene: WorkshopScene,
  subjects: ShakeSubject[],
  elapsed: number,
): void {
  // Write only while the wobble is actually active — outside the window the
  // subjects' transforms belong to the other machine branches.
  if (elapsed <= 0.001 || elapsed >= 0.75) return;
  const decay = Math.exp(-5 * elapsed);
  const offY = decay * -1.15 * Math.sin(elapsed * 34);
  const rot = decay * 0.55 * Math.sin(elapsed * 30 + 0.6);
  for (const s of subjects) {
    scene.setObjectTransform(s.id, {
      y: s.base.y + offY,
      rotation: s.base.rotation + rot * (s.rotShare ?? 1),
    });
  }
}
