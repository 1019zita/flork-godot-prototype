import type { WorkshopObjectId, WorkshopScene } from "../../render/workshop/workshop-scene";
import type { Vec2 } from "../../physics/shared/types";

/**
 * Prop storage system (user directive 2026-11-07): the table keeps only the
 * digital scale, the raw stone and the marker. Every other prop lives at a
 * stow spot behind the stall (stash layer — occluded by the tablecloth) and
 * is drawn out / stowed back by the chains with a real layer switch, not
 * hide/show.
 */

export const TABLE_KEEP_PROPS: WorkshopObjectId[] = ["digital_scale", "raw_stone", "marker", "marker_cap"];

/** Transient stow spot for the raw stone between cut rounds (loop reset). */
export const RAW_STONE_STOW: { x: number; y: number } = { x: 48, y: 72 };

/**
 * Move one arm's whole animation group behind the table layer so the hand
 * can dive under the tablecloth while rummaging. Both layers live directly
 * under the SVG root with no transforms of their own, so the arm's CTM is
 * unchanged — this is a pure z-order switch. Idempotent per frame.
 */
export function setArmBehindTable(scene: WorkshopScene, arm: "left" | "right", behind: boolean): void {
  const svg = scene.getSvgElement() as unknown as SVGGElement | null;
  if (!svg || typeof svg.querySelector !== "function") return;
  const armGroup = svg.querySelector<SVGGElement>(`#flork__arm_${arm}__animation`);
  if (!armGroup) return;
  const stash = svg.querySelector("#workshop__stash_layer");
  const armsRoot = svg.querySelector("#flork__arms_root");
  if (behind && stash && armGroup.parentElement !== stash) stash.appendChild(armGroup);
  else if (!behind && armsRoot && armGroup.parentElement !== armsRoot) armsRoot.appendChild(armGroup);
}

export type StowableProp = Extract<
  WorkshopObjectId,
  "flashlight" | "magnifier" | "hand_fan" | "jade_tray" | "stone_cutter"
>;

export const STOWABLE_PROPS: StowableProp[] = [
  "flashlight", "magnifier", "hand_fan", "jade_tray", "stone_cutter",
];

export interface StowSpot {
  x: number;
  y: number;
  rotation: number;
}

/** Hidden behind the tablecloth (stash layer, y ≳ 66). All positions are
 *  mother-scene coordinates and deliberately varied so props don't overlap. */
export const STOW_SPOTS: Record<StowableProp, StowSpot> = {
  flashlight: { x: 106, y: 70, rotation: -30 },
  magnifier: { x: 58, y: 69, rotation: 15 },
  hand_fan: { x: 88, y: 68, rotation: 40 },
  jade_tray: { x: 46, y: 71, rotation: 0 },
  stone_cutter: { x: 72, y: 84, rotation: 0 },
};

/** Place a prop into its stowed state (stash layer + stow transform). */
export function applyStowState(scene: WorkshopScene, prop: StowableProp): void {
  const spot = STOW_SPOTS[prop];
  scene.setObjectLayer(prop, "stash");
  scene.setObjectTransform(prop, { x: spot.x, y: spot.y, rotation: spot.rotation });
  scene.setObjectVisible(prop, true);
}

/** Apply the storage pass to every storable prop (bootstrap / after reset). */
export function applyPropStorage(scene: WorkshopScene, props?: readonly StowableProp[]): void {
  for (const prop of props ?? STOWABLE_PROPS) {
    applyStowState(scene, prop);
  }
}

/** Emergence point: where a drawn prop clears the table's back edge. */
export function emergencePoint(spot: StowSpot, clearY = 54): Vec2 {
  return { x: spot.x, y: Math.min(spot.y, clearY) };
}
