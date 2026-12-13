# Flork Action Specification: Pickup & Place

> Canonical instance for Flork Phase 2.1 Spatial & Motion Reconstruction.
> Target Object: `raw_stone` (Handdrawn V2 raw stone).
> Character: Flork Stall Owner (`老板本体`).

## 1. Action Intent

- **Action names:** `pickup`, `place`
- **Observable intent:**
  - `pickup`: The boss leans forward, reaches out to the raw stone resting on the table, contacts and grasps it, lifts it upward while counterbalancing with the torso, and holds it steadily in front of the chest.
  - `place`: From the holding posture, the boss leans forward, lowers the stone onto the tabletop surface, establishes surface contact, releases grip, and retracts the hand back to the neutral rest pose while the stone remains settled on the table.
- **User-visible result:** The stone is physically lifted from the table into the hand without teleporting, floats, or table penetration, and returned to its exact tabletop rest location.
- **Primary routes:** `prop-contact-interaction` + `character-body-mechanics` + `animation-spatial-foundation` + `svg-rigging-gsap`.

## 2. Start Pose (for Pickup) / End Pose (for Place)

- **Character root / body:** Default home position, neutral upright standing behind table (`x: 0, y: 0, rotation: 0°`).
- **Head / attention:** Forward-facing, looking toward customer/table.
- **Supporting foot or surface:** Both feet planted on `ground_anchor` (`Y = 120.8`): Left foot `(51.33, 120.83)`, Right foot `(89.55, 120.56)`.
- **Arm/hand pose:** Resting at sides: Left arm hanging naturally at `(28.34, 76.19)`, Right arm hanging at `(110.67, 72.18)`.
- **Prop state and transform:** `RESTING_ON_SURFACE`, `{ x: 88.0, y: 65.0, scale: 1, rotation: 0 }`. Bottom contact at `Y = 74.07`.
- **Current layer/occlusion:**
  - Body and legs: `flork__root` (behind table).
  - Table: `workshop__table_layer` (in front of legs and waist).
  - Resting props: `workshop__props_layer` (on tabletop).
  - Arms: `flork__arms_root` (in front of table).
  - Held prop: `workshop__held_layer` (empty).

## 3. Peak Pose (Holding)

- **Character root / body:** Upright posture with slight counter-lean to balance stone weight.
- **Head / attention:** Looking down slightly toward held stone.
- **Supporting foot or surface:** Both feet firmly on `ground_anchor`.
- **Arm/hand pose:** Right upper arm rotated `-42°`, forearm bent `+48°` holding the stone at chest level `(x ≈ 92, y ≈ 52)`.
- **Prop state and transform:** `HELD`, attached to `flork__hand_attachment_right`.
- **Final layer/occlusion:** Stone is in `workshop__held_layer`, rendering on top with the hand in front of table and body.

## 4. Participating Body Parts

| Part / SVG ID | Owner | Intended change | Limit / style risk |
|---|---|---|---|
| `flork__body_shape` & `flork__face` | GSAP / Curve Rig | Continuous spine curvature via `deformTorsoPath(torsoBend)` and `deformFaceTransform(torsoBend)` (+4.2° reach, -3.5° lift counter-lean) | Quadratic falloff ensures hips remain grounded at base. |
| `flork__arm_right__curve_path` | GSAP / Curve Rig | Continuous composite cubic Bézier arm path via `solveBezierArm` (-7° shoulder, +108° elbow) | C1 tangent continuity at elbow; zero seams or kinks. |
| `flork__hand_attachment_right` | Curve Rig | Dynamically updated to hand tip `(W.x + rotatedHandTip.x, W.y + rotatedHandTip.y)` | Preserves exact scene-space matrix. |
| `flork__leg_*__animation` | Rig / Physics | Remains planted on ground plane | No foot sliding during reach/place. |

## 5. Support / Balance

- `ground_anchor`: `Y = 120.8` (shared ground plane for feet and table legs).
- `character_foot_anchor`: Left foot `Y = 120.83`, Right foot `Y = 120.56`. Error ≤ 0.24 scene units.
- **Base of support by phase:** Both feet planted continuously behind the table.
- **Center-of-mass movement:**
  - Reach: Shifts slightly forward (+1.5 units X, +1.0 unit Y, +2.8° rotation).
  - Lift: Counter-leans slightly backward (-1.0 unit X, -0.5 units Y, -2.0° rotation).
  - Settle: Returns to exact neutral (0, 0, 0°).
- **Foot plant / lift policy:** Feet remain strictly planted; no foot sliding.

## 6. Target Object

- **Object ID:** `raw_stone`
- **Asset/source:** `assets/flork-asset-pack/png/handdrawn_v2/raw_stone_gray_handdrawn.png`
- **Home transform:** `{ x: 88.0, y: 65.0, scale: 1, rotation: 0 }`
- **Visible bounds:** Width `24.0` scene units (scale 0.08247), Height `18.23` scene units.
- **Bottom contact point:** `(88.0, 74.07)` on `tableTop` work surface `[60.73, 80.00]`.
- **Current owner:** `WorkshopScene` (resting) → `AttachmentPoints` (held) → `WorkshopScene` (resting).

## 7. Contact Points

| Contact | Space | Owner | Tolerance | Measurement / evidence |
|---|---|---|---|---|
| `hand_attachment` | scene | Rig / Character | ≤ 0.5 units | Lands at `(87.92, 64.86)` at contact beat (error 0.16 units). |
| `grip_anchor` | scene | Prop / Attachment | ≤ 0.2 units | Computed offset preserves exact position at grasp (`error = 0.0000`). |
| `stone_rest_anchor` | scene | Prop / Surface | ≤ 0.5 units | `Y = 74.07`, resting on tabletop plane `[60.73, 80.00]`. |
| `table_top_anchor` | scene | Scene / Furniture | Exact | Front edge `80.00`, back edge `60.73`, legs `120.80`. |

## 8. Object State Transitions

### Pickup

| Time | From | Event | To | Layer / Driver |
|---|---|---|---|---|
| 0.00s | `RESTING_ON_SURFACE` | start | `RESTING_ON_SURFACE` | `workshop__props_layer` (stationary) |
| 0.12s | `RESTING_ON_SURFACE` | reach | `APPROACHING` | Hand moving, stone stationary on table |
| 0.70s | `APPROACHING` | contact | `CONTACTING` | Hand touches stone on table |
| 0.85s | `CONTACTING` | grasp | `HELD` | `workshop__held_layer`, bound to `hand_right` |
| 1.40s | `HELD` | lift_peak | `HELD` | Follows hand to holding pose |
| 1.65s | `HELD` | hold_settle | `HELD` | Settle in hold pose |

### Place

| Time | From | Event | To | Layer / Driver |
|---|---|---|---|---|
| 0.00s | `HELD` | move | `HELD` | Hand lowering from hold pose |
| 0.75s | `HELD` | contact | `CONTACTING` | Stone contacts tabletop surface (`Y = 74.07`) |
| 0.85s | `CONTACTING` | release | `RESTING_ON_SURFACE` | `workshop__props_layer`, detached from hand |
| 1.35s | `RESTING_ON_SURFACE` | settle | `RESTING_ON_SURFACE` | Hand retracted to rest, stone settled |

## 9. Timing & Easing

### Pickup Timeline (Duration: 1.65s)

| Beat | Start | End | Duration | Ease | Label |
|---|---:|---:|---:|---|---|
| Anticipation | 0.00s | 0.12s | 0.12s | `sine.out` | `anticipation` |
| Reach | 0.12s | 0.70s | 0.58s | `power2.out` | `reach` |
| Contact | 0.70s | 0.85s | 0.15s | hold / decelerate | `contact` |
| Grasp & Lift | 0.85s | 1.40s | 0.55s | `power2.inOut` | `lift` |
| Hold Settle | 1.40s | 1.65s | 0.25s | `sine.inOut` | `hold` |

### Place Timeline (Duration: 1.35s)

| Beat | Start | End | Duration | Ease | Label |
|---|---:|---:|---:|---|---|
| Move & Lower | 0.00s | 0.75s | 0.75s | `power2.inOut` | `move` / `lower` |
| Surface Contact | 0.75s | 0.85s | 0.10s | decelerate | `contact` |
| Release & Settle | 0.85s | 1.35s | 0.50s | `power2.inOut` | `release` / `settle` |

## 10. Acceptance Evidence Summary

- **Numerical tests:** 25/25 unit tests pass in `tests/animation/`.
  - Ground contact error: ≤ 0.24 units.
  - Table contact error: stone bottom contact `74.07` inside `[60.73, 80.00]`.
  - Attach/Detach continuity displacement: `0.0000` units.
  - Reset restoration: exact return to `(88.0, 65.0)`.
- **Automated visual checks:**
  - No table penetration.
  - No floating stone.
  - Hand approaches stone before stone moves.
  - Table cloth occludes legs and lower body.
  - Head and arms visible above table.
- **Manual visual checks:**
  - Original speed (1x), 0.5x, and 0.25x slow motion tested in Playground and live Tauri window.
  - Keyframes captured: Idle, Reach, Contact, Lift, Hold, Place.
