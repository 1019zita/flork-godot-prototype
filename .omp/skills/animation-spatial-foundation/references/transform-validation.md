# Transform Validation Checklist

## Before motion

- [ ] Rig and workshop SVG use `-45 -30 230 205`.
- [ ] Every point is labeled local, scene/world, client, or OS/window.
- [ ] `getScreenCTM()` is available for both source and destination SVGs.
- [ ] Bounds exclude transparent padding where contact matters.
- [ ] The current owning layer and intended held/released layer are named.

## Matrix checks

For a point `p` on an attachment:

```text
p_scene = inverse(M_scene_screen) · M_attachment_screen · p_local
```

For an attach transition:

```text
before = M_prop_scene_before · grip_anchor_local
after  = M_prop_scene_after  · grip_anchor_local
error  = distance(before, after)
```

Record `error`, tolerance, frame/time, and the matrices or equivalent transform values. A finite number is not automatically a small number.

## Bounds and surfaces

- Resting prop bottom ≤ surface tolerance below/above the declared plane.
- Held prop grip error ≤ declared attachment tolerance.
- Character support point remains on the support plane while planted.
- No body/prop visible bounds cross a forbidden occlusion boundary without a layer change.
- Reset returns to the recorded home transform after cancellation and repeated trigger.

## Common false fixes

- Scaling a prop to hide a table penetration changes its mass and silhouette.
- Adding a constant y-offset hides a wrong surface measurement and fails at another scale.
- Using client pixels as scene units passes only at one window size/DPI.
- Reparenting without preserving the world matrix creates a one-frame jump.
- Moving a node in z-order without changing its render layer leaves the occlusion unchanged.