# Flork Scene Space Contract

> Status: knowledge and validation contract for the existing Tauri 2 + inline SVG + GSAP runtime. This document does not modify runtime code.

## 1. Canonical frame

The workshop scene and the runtime rig share the SVG viewBox `-45 -30 230 205`. Scene/world coordinates are SVG user units in that frame.

Current runtime hosts:

```text
#pet-surface
├─ #workshop-host (CSS z-index 1)
│  └─ #workshop-scene-svg
│     └─ #workshop-scene-world
└─ #rig-host (CSS z-index 2)
   └─ #flork__rig
      └─ #flork__root
         └─ #flork__animation
```

The current `WorkshopScene` creates five centered image groups in this order:

| Object | Home transform | Current semantic role |
|---|---|---|
| `table` | `translate(70 154) rotate(0) scale(1)` | table artwork / foreground surface reference |
| `raw_stone` | `translate(78 111) rotate(0) scale(1)` | workshop prop |
| `flashlight` | `translate(145 111) rotate(0) scale(1)` | workshop prop |
| `marker` | `translate(116 101) rotate(12) scale(1)` | workshop prop |
| `digital_scale` | `translate(153 128) rotate(0) scale(1)` | workshop prop |

These transforms are implementation facts. They are not proof that the visible table top, front edge, stone bottom, or character feet are spatially correct; those relationships require measured semantic anchors.

## 2. Coordinate spaces

| Space | Meaning | Allowed use |
|---|---|---|
| Element-local | Coordinates relative to an SVG group's parent | Joint pivots, path points, prop-local grip/support points |
| Scene/world | Shared SVG viewBox coordinates | Object trajectories, support planes, hand/prop contact, bounds and occlusion contracts |
| Screen/client | Browser CSS pixels | Pointer events, `getScreenCTM()`, `getBoundingClientRect()` |
| OS/window | Desktop pixels | Tauri shell, drag and hit-testing only |

Never write screen/client or OS/window coordinates directly into SVG transforms. CSS scaling, `preserveAspectRatio`, DPI, window offsets, and the transparent-window shell make that wrong.

For an attachment point:

```text
p_scene = inverse(M_scene_screen)
          · M_attachment_screen
          · p_attachment_local
```

The current `AttachmentPoints.getScenePoint()` follows this rule: it maps the attachment origin to screen space, then applies the inverse scene SVG screen CTM. A future conversion must retain the same direction, handle missing CTMs, and reject non-finite results.

## 3. Transform ownership

- `#flork__animation` is the GSAP/action layer.
- `__physics` groups remain owned by the existing physics renderer.
- `WorkshopScene` owns scene-object transform data and refreshes SVG group attributes.
- `AnimationDirector` owns the active action timeline; it must not leave relative transforms accumulating across actions.
- Logical parentage, scene/world transform, and render order are independent decisions. A prop may follow a hand in world space while drawing in a held-prop layer.

The current rig contains shoulder, elbow, wrist, hip, and hand-attachment anchors. The source arm artwork is still a single hand-drawn path; the nested groups are a scaffold and must not be described as a finished visual two-bone arm.

## 4. Semantic anchor contract

All action specs use the following names:

| Anchor | Required definition |
|---|---|
| `ground_anchor` | Stable desktop/table support plane for the pet. |
| `character_foot_anchor` | Actual visible support point(s) of the feet/leg tips. |
| `character_root` | Character scene placement; no duplicate root translation elsewhere. |
| `table_top_anchor` | Visible top plane of the table artwork, excluding transparent padding. |
| `table_front_edge` | Foreground boundary that controls contact and occlusion. |
| `work_surface` | Bounded region where a prop may rest. |
| `stone_rest_anchor` | Raw stone bottom/contact reference in its resting pose. |
| `hand_attachment` | Rig-side attachment origin for a held prop. |
| `grip_anchor` | Prop-local point that coincides with the hand attachment while held. |

An unresolved anchor is recorded as `UNRESOLVED`; a guessed constant is not an acceptable substitute.

## 5. Contact and depth invariants

1. A planted foot stays on the declared support plane unless the action explicitly lifts it.
2. A resting prop's support point lies inside `work_surface` and does not penetrate it.
3. A held prop's `grip_anchor` follows `hand_attachment` within the action tolerance.
4. Attach and detach preserve scene-space position at the event boundary.
5. Occlusion is explicit for resting, held, released, and foreground-edge phases.
6. Reset returns every prop and animation layer to its recorded home state.

The current DOM puts the complete workshop SVG behind the complete rig SVG. Therefore, merely moving `raw_stone` to the hand does not guarantee correct held-prop occlusion. A Phase 2.1 fix must define a held-prop layer or another explicit render-order solution.

## 6. Spatial workflow

1. Inspect actual SVG IDs, visible asset bounds, and current home transforms.
2. Measure semantic anchors and support/depth planes.
3. Write trajectories in scene space.
4. Solve local joint transforms and prop-local offsets.
5. Declare render layer per action phase.
6. Run numeric continuity and bounds checks.
7. Inspect original-speed and slow-motion rendered frames.

This contract is a prerequisite for changing Workshop Scene placement, attachment code, or a new animation clip.