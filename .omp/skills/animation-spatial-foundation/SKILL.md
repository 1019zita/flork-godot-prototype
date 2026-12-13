---
name: animation-spatial-foundation
description: Define and validate Flork's 2D SVG scene space, anchors, transforms, bounds, contact planes, occlusion, and render order. Use before changing scene layout, object placement, hand attachments, or coordinate conversion in Tauri + SVG + GSAP.
---

# Flork Animation Spatial Foundation

Use this skill before designing or implementing any animation that depends on where the character, table, hand, or prop is in space. The project uses inline SVG DOM and GSAP; do not substitute PixiJS, CSS layout, or a physics engine for this contract.

## Runtime facts and boundary

- The canonical scene viewBox is `-45 -30 230 205` (`WORKSHOP_VIEW_BOX`). The runtime rig and the workshop scene must use the same scene-unit frame.
- `public/assets/rigs/flork.svg` is a runtime working copy. `老板本体/flork.svg` and other original art remain read-only.
- `#workshop-host` is rendered at z-index 1 and `#rig-host` at z-index 2. Both SVGs fill the same CSS viewport. The dev overlays are a separate UI layer.
- `WorkshopScene` creates `#workshop-scene-svg > #workshop-scene-world`. Object positions are stored in scene units and applied as `translate(x y) rotate(rotation) scale(scale)`; each image is centered at its group origin.
- Current object home transforms are `table=(70,154)`, `raw_stone=(78,111)`, `flashlight=(145,111)`, `marker=(116,101,12deg)`, and `digital_scale=(153,128)`. Treat these as existing runtime facts, not as a complete contact model.
- The current rig has named shoulder, elbow, wrist, hip, and hand-attachment anchors. The source arm artwork remains a single hand-drawn path; nested groups are an animation control scaffold, not proof of a finished visual two-bone arm.

## Coordinate spaces

1. **Element-local** — coordinates relative to an SVG element's parent group. A joint's `transform` is authored here.
2. **Scene/world** — coordinates in the shared SVG viewBox. `table_top_anchor`, `work_surface`, `stone_rest_anchor`, and `grip_anchor` live here after conversion.
3. **Screen/client** — browser CSS pixels. `getScreenCTM()` maps SVG-local points into this space; pointer events and `getBoundingClientRect()` use this space.
4. **OS/window** — desktop pixels used by Tauri shell, drag, and hit-testing. Never write these directly into an SVG transform.

The safe conversion rule is:

```text
point_scene = inverse(sceneSvg.getScreenCTM()) * attachmentSvg.getScreenCTM() * point_attachment_local
```

`AttachmentPoints.getScenePoint()` is the current implementation of this conversion. Any new conversion must preserve the direction of the matrices and handle a missing or non-invertible CTM by refusing to move the prop.

Never mix client pixels with scene units, use `clientX/clientY` as SVG coordinates, or infer a contact point from a bitmap's CSS rectangle. CSS scaling, DPI, window offsets, and `preserveAspectRatio` make those shortcuts wrong.

## Required semantic anchors

Every new scene or action spec must name these anchors explicitly:

| Anchor | Contract |
|---|---|
| `ground_anchor` | The stable base plane for the desktop pet. It is a semantic plane, not the bottom of an image bounding box. |
| `character_foot_anchor` | The actual support point(s) of the feet/leg tips on the current surface. It must be measured from the rig, not guessed from the body bounds. |
| `character_root` | The root transform that positions the character in scene space. Physics body offset, animation layer, and root placement must not each apply the same translation. |
| `table_top_anchor` | The visual top plane of the table artwork. Define it from the asset's visible surface, excluding transparent padding. |
| `table_front_edge` | The boundary at which front-facing table art can occlude lower body or props. It is both a depth and contact reference. |
| `work_surface` | The bounded region on which workshop props may rest. It is not the whole table bitmap. |
| `stone_rest_anchor` | The stone's bottom/contact reference in `RESTING_ON_SURFACE`; store the home transform and the support offset separately. |
| `hand_attachment` | The rig attachment origin used to drive a held prop. It is not automatically the visible palm center. |
| `grip_anchor` | The prop-local point that coincides with `hand_attachment` while held. The prop's center of mass and visible silhouette remain separate data. |

If an anchor is not yet measured, mark it `UNRESOLVED` in the action spec and stop short of claiming spatial correctness. Do not invent a numeric constant merely to make a tween run.

## Transform and parent rules

- Parent transforms compose before child transforms. A child authored in local coordinates inherits the character root and every joint above it.
- Use nested groups for joints: root → arm animation → upper arm → forearm → hand. Rotate each joint around its own pivot; do not move the SVG path with CSS layout properties.
- Preserve world position when reparenting or attaching a prop. Compute the current scene matrix, change the parent/binding, then solve the new local transform so the scene point is continuous.
- `anchor` is a semantic contact point. `pivot`/`svgOrigin` is a transform operation. Never treat them as interchangeable.
- Bounds have two jobs: visible bounds for staging/occlusion and contact bounds for support. Transparent image padding must not become a support surface.
- A `getScreenCTM()` or bounds read is a measurement. Batch measurements before writes; avoid reading layout in a per-frame write loop.

## Occlusion and render order

Define depth deliberately for every action:

```text
background/table cloth
→ props resting behind the hand
→ character and hand
→ held prop or front-edge overlay
→ foreground table edge / UI debug overlay
```

The current DOM has the workshop scene behind the rig, so a prop that remains in the workshop SVG can appear behind the whole character while it is held. A future held-prop layer must either render above the hand or use a documented split layer; moving only its `x/y` is not a z-order fix. Keep logical parentage, transform space, and render layer decisions separate.

## Spatial acceptance invariants

- Feet remain on the declared support plane unless the action explicitly lifts them.
- A resting prop's support point lies on `work_surface` and its bottom does not penetrate the surface.
- A held prop's `grip_anchor` coincides with `hand_attachment` within the action's stated tolerance.
- Every transform transition is continuous in scene space; no attach/detach frame jumps.
- Bounds used for occlusion do not include unreviewed transparent padding.
- Reset returns the character and every prop to its recorded home transform.

## Workflow

1. Read the scene contract and inspect the actual SVG IDs and asset bounds.
2. Draw or record the anchors and support/depth planes before planning motion.
3. Express action trajectories in scene space, then solve local joint transforms.
4. Declare which layer draws each object at every phase.
5. Validate matrix continuity and bounds numerically; then inspect the rendered frame.
6. If the current rig cannot satisfy the contact contract, report the missing anchor or joint instead of hiding it with a compensating offset.

## Out of scope

This skill does not authorize changing the Workshop Scene, splitting original artwork, installing PixiJS, adding a physics engine, or implementing a new animation clip. Those are separate tasks and require an explicit user request.