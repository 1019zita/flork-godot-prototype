# Flork Prop Contact Model

> Scope: the current desktop pet's SVG/GSAP interactions. No physics engine is introduced.

## 1. Interaction phases

Every character/prop action is planned as:

```text
Reach → Contact → Grasp → Lift → Hold → Manipulate → Release → Settle
```

The phases describe visible ownership and support, not merely timeline labels. Contact requires a readable hand/grip relationship; grasp establishes the binding; release ends hand ownership before the prop settles on a surface.

## 2. Object states

| State | Invariant |
|---|---|
| `RESTING_ON_SURFACE` | Support point lies on `work_surface`; no hand owns the prop. |
| `APPROACHING` | Prop or hand is moving toward a declared contact/destination. |
| `CONTACTING` | Contact is being established; support and hand influence are explicitly bounded. |
| `HELD` | One hand attachment owns the prop through a stable grip transform. |
| `MACHINE_CLAMPED` | A machine/fixture owns the prop; hand ownership is ended. |
| `IN_PROCESS` | A machine operation owns the visible process. |
| `RELEASED` | Hand ownership is ended; prop travels to a declared support destination. |
| `SETTLING` | Residual motion resolves before stable support is declared. |

Only one primary state is active. A visible hand/prop separation cannot coexist with `HELD`; a floating prop cannot be `RESTING_ON_SURFACE`.

## 3. Current runtime mapping

`AttachmentPoints` currently:

- converts a hand attachment's screen CTM into workshop scene coordinates;
- stores `objectId → attachmentId + offset` bindings;
- synchronizes bound object position each animation tick;
- unbinds by deleting the binding.

`AnimationDirector` currently moves `raw_stone` toward `hand_right`, binds it with `{ x: 0, y: 4 }`, retracts the arm, and in `Place` unbinds and tweens to the home transform. This explains the existing prototype behavior and also identifies the missing production contracts: explicit object states, world-space matrix preservation at bind/detach, prop orientation/grip metadata, held-prop render order, and robust cancellation ownership.

## 4. Continuity equation

Let `G` be the prop-local grip point. At attachment:

```text
before = M_prop_scene_before · G
after  = M_prop_scene_after  · G
error  = distance(before, after)
```

`error` must be below the action tolerance. The binding operation must not create a jump. On detach, preserve the current scene transform first; only then move along the release trajectory.

The center of mass, visible bounds, bottom/support point, and grip point are distinct. Weight affects body timing and counteraction even when the prop is visually small.

## 5. Render-order contract

The current complete workshop SVG is behind the complete rig SVG. A prop that remains in the workshop layer can be geometrically attached and still draw behind the hand. Held props require a declared held layer, split rendering, or another reviewed depth solution. Coordinate correctness does not imply occlusion correctness.

## 6. Failure prohibitions

- instant pickup/drop;
- attach/detach position jump;
- table penetration;
- floating or disappearing props;
- hand/prop state mismatch;
- stale callback rebinding after cancellation;
- direct client/OS pixel transforms;
- compensating offsets that only work at one scale;
- adding a physics engine to mask missing anchors or state ownership.

## 7. Acceptance evidence

For every prop action, capture state transitions and frames around Contact, Grasp, Lift, Release, and Settle at `1×`, `0.5×`, `0.25×`, and frame-step. Report numeric continuity, automated visual constraints, and manual visual judgment separately.