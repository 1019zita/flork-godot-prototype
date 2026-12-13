# Flork Rig Hierarchy Reference

## Required IDs

- SVG: `flork__rig`
- root: `flork__root`
- animation: `flork__animation`
- body: `flork__body__animation`
- arms: `flork__arm_left/right__animation`
- arm joints: `__upper`, `__forearm`, `__hand`
- legs: `flork__leg_left/right__animation`
- attachments: `flork__hand_attachment_left/right`

## Ownership

| Layer | Owner | Rule |
|---|---|---|
| `__animation` | GSAP/action clips | Clear only this layer during animation reset |
| `__physics` | existing physics renderer | Do not overwrite from action clips |
| source path/art | original asset / runtime copy | Preserve contour and provenance |
| debug overlay | dev-only diagnostics | Must be hidden in production |

## Joint readiness

The runtime includes shoulder/elbow/wrist anchors and nested groups. Before treating an arm as a two-bone visual rig, verify that the source contour remains connected through the separated control groups. A stable endpoint alone is insufficient.