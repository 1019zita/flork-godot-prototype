# Flork Action Specification

> Copy this template before designing a new action. Fill every section or mark the item `UNRESOLVED`; do not begin runtime implementation with silent gaps.

## 1. Action Intent

- Action name:
- Observable intent:
- User-visible result:
- Primary route: `animation-spatial-foundation` / `character-body-mechanics` / `prop-contact-interaction` / `svg-rigging-gsap`
- Composed skills:

## 2. Start Pose

- Character root / body:
- Head / attention:
- Supporting foot or surface:
- Arm/hand pose:
- Prop state and transform:
- Current layer/occlusion:

## 3. End Pose

- Character root / body:
- Head / attention:
- Supporting foot or surface:
- Arm/hand pose:
- Prop state and transform:
- Final layer/occlusion:
- Reset/restoration policy:

## 4. Participating Body Parts

| Part / SVG ID | Owner | Intended change | Limit / style risk |
|---|---|---|---|
|  |  |  |  |

## 5. Support / Balance

- `ground_anchor`:
- `character_foot_anchor`:
- Base of support by phase:
- Center-of-mass movement:
- Anticipation / counteraction:
- Foot plant / lift policy:

## 6. Target Object

- Object ID:
- Asset/source:
- Home transform:
- Object center of mass:
- Visible bounds:
- Current owner:
- Planned owner by phase:

## 7. Contact Points

| Contact | Space | Owner | Tolerance | Measurement/evidence |
|---|---|---|---|---|
| `hand_attachment` | scene |  |  |  |
| `grip_anchor` | prop-local → scene |  |  |  |
| `stone_rest_anchor` / support | scene |  |  |  |
| `table_top_anchor` / `work_surface` | scene |  |  |  |

## 8. Object State Transitions

| Time/frame | From | Event | To | Driver / binding / layer |
|---|---|---|---|---|
|  |  |  |  |  |

Allowed primary states: `RESTING_ON_SURFACE`, `APPROACHING`, `CONTACTING`, `HELD`, `MACHINE_CLAMPED`, `IN_PROCESS`, `RELEASED`, `SETTLING`.

## 9. Motion Trajectory

- Character root path:
- Hand/elbow/wrist path:
- Prop grip / center-of-mass path:
- Support point path:
- Motion arc / direction changes:
- Scene/world conversion:
- Planned render-order changes:

## 10. Timing / Easing

| Beat | Start | End | Duration | Ease | Hold / label |
|---|---:|---:|---:|---|---|
| Anticipation |  |  |  |  |  |
| Contact |  |  |  |  |  |
| Grasp / lift |  |  |  |  |  |
| Manipulate |  |  |  |  |  |
| Release |  |  |  |  |  |
| Settle |  |  |  |  |  |

## 11. Secondary Motion

- Head/attention:
- Torso/follow-through:
- Free hand:
- Grip/prop response:
- Squash/stretch (if any, with reason):

## 12. Occlusion

- Resting layer:
- Contact/held layer:
- Released/settling layer:
- Foreground table edge:
- Which silhouette must remain visible:
- Known transparent-padding risk:

## 13. Acceptance Criteria

### Numerical

- [ ] scene-space contact error ≤:
- [ ] attach/detach displacement ≤:
- [ ] support/penetration tolerance:
- [ ] joint/trajectory limits:
- [ ] cancellation/reset invariant:

### Automated visual

- [ ] key frames sampled:
- [ ] no penetration:
- [ ] no floating prop:
- [ ] no foot sliding:
- [ ] occlusion/layer check:
- [ ] style/contour check:

### Manual visual

- [ ] original speed reviewed:
- [ ] `0.5×` reviewed:
- [ ] `0.25×` and frame-step reviewed:
- [ ] intent and staging readable without labels:
- [ ] weight/support/settle believable:
- [ ] A/B comparison recorded if revised:

Record evidence paths, timestamps, reviewer, and unresolved limitations. Do not call an action natural solely because build or unit tests pass.