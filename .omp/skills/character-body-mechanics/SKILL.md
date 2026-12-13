---
name: character-body-mechanics
description: Plan readable weight, balance, anticipation, reach, bend, turn, and lift for Flork's simplified hand-drawn SVG character. Use for posture and body posing; combine with prop-contact-interaction when a prop drives the action.
---

# Flork Character Body Mechanics

Use this skill to design the body's cause-and-effect, not to add arbitrary joint noise. Flork is a small, stylized 2D character: a readable silhouette, support relationship, and clear action line matter more than mechanically complete anatomy.

## Core model

- **Center of mass** is the visual mass of the torso/head and any held prop. Its projection must remain over the **base of support** (the supporting foot/feet or the declared table contact) except for a brief, intentional transfer that a recovery step or counter-lean resolves.
- **Root** carries the primary body direction. The torso, head, shoulder, elbow, and wrist overlap that motion; they do not all start and stop at the same time.
- **Anticipation** prepares the direction or load before the main action. A small counter-lean or hand withdrawal is enough; do not add a generic dip to every clip.
- **Staging** keeps the action legible in the silhouette and in the current camera. Protect the contact point and the prop outline from accidental overlap.
- **Timing** communicates weight. A loaded lift needs preparation, a committed acceleration, a controlled deceleration, and a settle; a light reach can be quicker but still needs a readable contact hold.
- **Arcs** apply to hand, elbow, head, and prop trajectories. Prefer one intentional path over independent linear segments that create a mechanical corner.
- **Slow in / slow out** applies around preparation, contact, and settle. Use linear motion only when a constant travel speed is intentional.
- **Follow through / overlapping action** lets the torso, head, or free hand finish after the main hand motion. Keep secondary motion subordinate to the action intent.
- **Secondary action** is a small supporting cue such as a glance, breath, grip tightening, or balance correction. Squash and stretch are optional stylization, never a substitute for support and contact.

## Flork-specific simplification

The runtime rig currently exposes nested `upper → forearm → hand` groups and elbow/wrist anchors, but the original arm artwork remains a single path under the physics layer. Treat this as a controllable scaffold, not a finished visual two-bone rig. Do not claim a complete elbow solve until the rendered contour has been reviewed.

Use the smallest body vocabulary that makes the beat readable:

- root/body direction;
- supporting foot or feet;
- torso lean and counter-lean;
- shoulder-to-wrist reach arc;
- head/face orientation;
- free-hand or prop-specific counteraction;
- settle and return to a named pose.

A technically valid transform that makes the black hand-drawn line disconnect, fold through the torso, or lose its silhouette fails visual review.

## Pose planning order

1. Write the action intent as an observable verb: reach, inspect, lift, brace, turn, release.
2. Mark start, anticipation, contact/load, action peak, release, and settle poses.
3. Declare support: left foot, right foot, both feet, or a deliberate lean against the table.
4. Place the root, torso, head, and support contact first. Check the center-of-mass projection.
5. Place the primary hand/prop trajectory. The elbow and shoulder follow the trajectory; they do not independently chase the end point.
6. Add the free hand, head, and small secondary motion only after the main read is clear.
7. Choose timing and easing by phase. Hold the contact and peak poses long enough to read.
8. Restore the intended rest pose through an explicit transition; never leave a temporary compensation in the default pose.

## Action patterns

### Reach

Anticipate with a small body or shoulder preparation, then send the hand along an arc. Keep the support foot stable. At contact, decelerate and hold before grasping; the hand should not pass through the object while the object waits.

### Bend / inspect

Lower the torso/root toward the work surface while keeping the support relation readable. The head or face leads attention, but the body must explain how the character stays balanced. Avoid rotating the head alone to fake a full-body bend.

### Turn

Lead with attention and torso direction, then let the root and feet follow. If a prop is held, the prop path and grip constraint take priority over a decorative twist.

### Lift

Prepare, load, then rise from the support. A heavy object produces slower acceleration, more torso participation, and a controlled settle. A light object can be faster but still needs a visible transfer from surface to hand.

### Place / release

Move the body and hand toward the destination, decelerate before the support plane, establish object support, then release the grip and recover the body. Do not let the hand snap away before the prop has a stable resting state.

## Verification

Separate these claims:

- **Numerical:** planned joint values, trajectories, and timing are within declared limits.
- **Automated visual:** sampled frames show no disconnected nodes, support-plane penetration, or transform discontinuity under the checker.
- **Manual visual:** at original speed and slow motion, a reviewer can read the intent, weight, support, and settle without relying on labels.

A build, a unit test, or a successful GSAP timeline is not evidence that the pose has weight. Use `animation-visual-qa` for the review protocol and `prop-contact-interaction` for the prop state machine.

## Out of scope

Do not introduce a full physics solver, new animation clips, walking, or a complete IK implementation in this skill. Plan the pose and state the missing runtime capability; implementation is a separate user-authorized phase.