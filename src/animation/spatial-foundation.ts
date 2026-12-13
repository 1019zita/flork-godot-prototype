import type { Vec2 } from "../physics/shared/types";

/**
 * Canonical SVG ViewBox shared by the character rig and workshop scene.
 */
export const WORKSHOP_VIEW_BOX = "-45 -30 230 205";

export interface SemanticAnchors {
  groundAnchorY: number;
  characterFootLeft: Vec2;
  characterFootRight: Vec2;
  tableTopBackY: number;
  tableTopFrontY: number;
  tableClothHemY: number;
  tableFeetY: number;
  workSurface: {
    xMin: number;
    xMax: number;
    yBack: number;
    yFront: number;
  };
  stoneRestAnchor: Vec2;
  stoneRestCenter: Vec2;
}

/**
 * Measured semantic anchors in SVG user units (viewBox: -45 -30 230 205).
 * All coordinates are derived from visible asset contours, not transparent image padding.
 */
export const SEMANTIC_ANCHORS: SemanticAnchors = {
  // Ground support plane: where Flork's feet and the table legs meet the floor.
  groundAnchorY: 120.8,

  // Character foot tips at rest pose in flork.svg
  characterFootLeft: { x: 51.33, y: 120.83 },
  characterFootRight: { x: 89.55, y: 120.56 },

  // Table artwork visible boundaries when table is scaled to waist-height
  // Table image: 1427x747, visible width 1139px, visible height 595px.
  // Scale factor = (120.8 - 80.0) / 398 = 0.1025125.
  // Width: 146.28, Height: 76.58. Center: (70.0, 90.3).
  tableTopBackY: 60.73,
  tableTopFrontY: 80.0,
  tableClothHemY: 108.2,
  tableFeetY: 120.8,

  // Bounded tabletop work surface where props can rest
  workSurface: {
    xMin: 22.0,
    xMax: 118.0,
    yBack: 60.73,
    yFront: 80.0,
  },

  // Raw stone resting contact reference on the tabletop
  // Stone image 367x278, visible width 24.0 (scale 0.08247), height 22.93.
  // Distance from center to bottom contact = 9.07 units.
  // Resting contact Y = 74.07 (inside tabletop work surface [60.73, 80.0]).
  // Center: (88.0, 65.0).
  stoneRestAnchor: { x: 88.0, y: 74.07 },
  stoneRestCenter: { x: 88.0, y: 65.0 },
};

/**
 * Check if a scene point lies inside the tabletop work surface bounds.
 */
export function isInsideWorkSurface(point: Vec2, margin = 2.0): boolean {
  const ws = SEMANTIC_ANCHORS.workSurface;
  return (
    point.x >= ws.xMin - margin &&
    point.x <= ws.xMax + margin &&
    point.y >= ws.yBack - margin &&
    point.y <= ws.yFront + margin
  );
}

/**
 * Check if a point is within ground contact tolerance.
 */
export function isGroundContact(y: number, tolerance = 1.5): boolean {
  return Math.abs(y - SEMANTIC_ANCHORS.groundAnchorY) <= tolerance;
}

/**
 * Check if a resting prop's bottom contact is within table surface tolerance.
 */
export function isTableSurfaceContact(y: number, tolerance = 1.5): boolean {
  return (
    y >= SEMANTIC_ANCHORS.tableTopBackY - tolerance &&
    y <= SEMANTIC_ANCHORS.tableTopFrontY + tolerance
  );
}
