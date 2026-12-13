# Flork Anchor Register

The register is semantic. Numeric values belong in the scene/rig manifest or an action-specific record after visual measurement; this file does not invent missing coordinates.

## Character

| ID | Owner | Meaning | Evidence |
|---|---|---|---|
| `character_root` | `#flork__root` / animation root | Scene placement of the character | Root transform and shared viewBox |
| `character_foot_anchor` | leg tips / support markers | Actual support point(s) | Visible contact with `ground_anchor` or `work_surface` |
| `ground_anchor` | scene contract | Desktop/table support plane | Measured from the visible surface, not bitmap bounds |
| `hand_attachment` | `#flork__hand_attachment_left/right` | Rig-side attachment origin | `getScreenCTM()` converted to scene space |
| `grip_anchor` | prop-local | Point that coincides with the hand while held | Prop asset measurement |

## Workshop

| ID | Owner | Meaning |
|---|---|---|
| `table_top_anchor` | table asset | Top contact plane |
| `table_front_edge` | table asset | Foreground occlusion boundary |
| `work_surface` | scene contract | Valid prop-resting region |
| `stone_rest_anchor` | raw stone | Bottom/support point at home |

## Registering a new numeric anchor

1. State the source asset and coordinate space.
2. Record the visible feature used for measurement.
3. Record the transform path from the owning node to scene space.
4. Record tolerance and camera assumptions.
5. Capture a debug frame and a clean frame.
6. Add the value to the manifest or action spec; do not hide it in a tween callback.

`UNRESOLVED` is a valid value while planning. It means the action cannot be accepted as spatially complete yet.