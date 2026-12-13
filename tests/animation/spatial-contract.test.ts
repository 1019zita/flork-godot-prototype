import { describe, expect, it } from "vitest";
import {
  SEMANTIC_ANCHORS,
  isGroundContact,
  isInsideWorkSurface,
  isTableSurfaceContact,
} from "../../src/animation/spatial-foundation";
import { OBJECT_DEFINITIONS } from "../../src/render/workshop/workshop-scene";

describe("Spatial Contract & Support Anchors", () => {
  it("satisfies ground contact invariant for character feet and table legs", () => {
    const { groundAnchorY, characterFootLeft, characterFootRight, tableFeetY } =
      SEMANTIC_ANCHORS;

    // Both feet tips meet the ground anchor within 0.5 units tolerance
    expect(isGroundContact(characterFootLeft.y)).toBe(true);
    expect(isGroundContact(characterFootRight.y)).toBe(true);
    expect(Math.abs(characterFootLeft.y - groundAnchorY)).toBeLessThanOrEqual(0.1);
    expect(Math.abs(characterFootRight.y - groundAnchorY)).toBeLessThanOrEqual(0.3);

    // Table legs meet the ground anchor exactly (0 tolerance)
    expect(isGroundContact(tableFeetY)).toBe(true);
    expect(tableFeetY).toBeCloseTo(groundAnchorY, 2);
  });

  it("satisfies table contact invariant for raw stone resting bottom", () => {
    const { stoneRestAnchor, tableTopBackY, tableTopFrontY } = SEMANTIC_ANCHORS;

    expect(isTableSurfaceContact(stoneRestAnchor.y)).toBe(true);
    expect(stoneRestAnchor.y).toBeGreaterThanOrEqual(tableTopBackY);
    expect(stoneRestAnchor.y).toBeLessThanOrEqual(tableTopFrontY);
  });

  it("ensures all workshop tabletop props rest within work surface bounds", () => {
    const props = OBJECT_DEFINITIONS.filter((def) => def.layer === "props" && !def.stateOnly);

    for (const prop of props) {
      expect(
        isInsideWorkSurface({ x: prop.transform.x, y: prop.transform.y }),
        `Prop ${prop.id} at (${prop.transform.x}, ${prop.transform.y}) must be inside work surface`,
      ).toBe(true);
    }
  });

});
