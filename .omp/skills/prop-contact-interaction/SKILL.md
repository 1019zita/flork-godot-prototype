---
name: prop-contact-interaction
description: Design continuous Flork character-to-prop interactions: reach, contact, grasp, lift, hold, manipulate, release, and settle. Use for stones and tools; enforce attachment, support, occlusion, and object-state invariants without adding a physics engine.
---

# Flork Prop Contact Interaction

This is the primary skill for any action in which a hand and an object must appear to touch, carry, manipulate, or release each other. Treat the character, prop, support surface, and render order as one system.

## Interaction phases

Every prop action declares the following phases, even when two phases share a frame:

```text
Reach
→ Contact
→ Grasp
→ Lift
→ Hold
→ Manipulate
→ Release
→ Settle
```

The phase names describe intent and evidence, not just timeline labels. A hand reaching the right coordinates is not contact until the visible contact point and support relationship agree. A prop moving to a hand is not grasp until the grip relationship is established and held.

## Object state model

Use exactly one primary state at a time:

| State | Invariant |
|---|---|
| `RESTING_ON_SURFACE` | The prop's support point is on `work_surface`; no hand binding is active. |
| `APPROACHING` | The prop is moving toward a declared contact or destination; it is not yet held. |
| `CONTACTING` | Hand/grip and prop contact are being established; support and hand may both influence the pose only for the declared transition. |
| `HELD` | The prop follows one hand attachment through a stable prop-local `grip_anchor`; it must not drift or float. |
| `MACHINE_CLAMPED` | A machine or fixture, not a hand, owns the prop transform. This phase is reserved for future cut/grind actions. |
| `IN_PROCESS` | A machine operation owns the prop and visual contact; the hand must not still read as the driver unless specified. |
| `RELEASED` | The hand no longer owns the prop; the prop is moving toward or already at its support destination. |
| `SETTLING` | Small residual motion resolves while support is re-established. |

Transitions must be explicit and monotonic for one action. Never display `HELD` after the hand has visibly separated, and never display `RESTING_ON_SURFACE` while the prop is floating.

## Flork attachment contract

The current runtime uses `AttachmentPoints`:

- `getScenePoint(hand)` converts the hand attachment CTM through screen space into the workshop scene's SVG space.
- `bind(objectId, attachmentId, offset)` records the binding and immediately syncs the object position.
- `sync()` reapplies the binding each animation tick.
- `unbind()` removes ownership; it does not itself place the object on a surface.

The current `AnimationDirector` pickup clip moves `raw_stone` toward `hand_right`, calls `bind("raw_stone", "hand_right", { x: 0, y: 4 })`, then retracts the arm. Place begins by unbinding and tweening the stone to its home transform. This is a working prototype path, not a complete contact model: explicit object states, grip orientation, hand/prop render-layer switching, and robust world-matrix preservation remain Phase 2.1 work.

## Continuity invariant

At every attach or detach event, compare the prop's scene-space grip point before and after the ownership change:

```text
error = distance(grip_anchor_scene_before, grip_anchor_scene_after)
```

The error must be within the action's declared tolerance. If the prop changes parent or binding, first preserve its world transform, then solve the new local transform. Never bind by setting a new position from a guessed constant and hope the visual jump is hidden by easing.

For a held prop:

```text
prop_scene_matrix * grip_anchor_local = hand_attachment_scene_matrix * hand_offset
```

The prop's center of mass, visible silhouette, and grip anchor are different values. A stone can be held off-center while its mass still changes the wrist, shoulder, torso, and timing.

## Weight and body response

- Light object: small grip closure, quick but readable acceleration, limited torso response.
- Heavy object: anticipation, lower/forward center-of-mass shift, shoulder and torso participation, slower lift, controlled settle.
- Tool impact: the tool path and contact normal lead; the character braces before impact and follows through after it. Do not use a constant hand shake as a substitute for force.
- Two-hand interaction: select one driver (usually the prop or primary hand). The other hand follows a target; do not create circular constraints in which both hands independently drive the same object.

## Forbidden failure modes

- Instantaneous pickup or drop with no approach/contact/release evidence.
- A binding event that changes the prop's scene-space position.
- A prop penetrating the table or hovering above its support plane.
- A prop that disappears behind an unrelated layer when held.
- A hand visibly separated from a prop that still reports `HELD`.
- A hand or prop following client/OS pixels directly instead of scene coordinates.
- A compensating offset that fixes one frame but breaks reset, cancellation, or another camera scale.
- Adding a full physics engine to hide an unresolved anchor or state transition.

## Required action record

For each interaction, record: target object, hand, prop-local `grip_anchor`, prop center of mass, bottom/support point, table/work-surface contact, state transition frames, hand/prop layer for every phase, scene-space trajectory, orientation policy, timing/easing, detach policy, and reset transform.

## Verification

Check the same action at original speed, 0.5×, 0.25×, and sampled frames around Contact, Grasp, Lift, Release, and Settle. Report numerical continuity, automated penetration/occlusion checks, and manual visual judgment separately. Use `animation-spatial-foundation` for coordinate conversion and `animation-visual-qa` for evidence.