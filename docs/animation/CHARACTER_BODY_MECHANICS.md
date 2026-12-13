# Flork Character Body Mechanics

> This is a project-specific design contract, not a claim that the current runtime has complete anatomy or IK.

## 1. What the body must communicate

Flork's simplified hand-drawn character only needs a small number of readable signals:

- where the weight is supported;
- where the body is going;
- what the character is attending to;
- whether a hand is reaching, holding, pushing, or releasing;
- whether the action is light, heavy, hesitant, committed, or settling.

A mathematically valid transform that disconnects the contour, collapses the silhouette, or contradicts the support surface fails the visual contract.

## 2. Mechanics model

### Center of mass and base of support

Treat the torso/head and any held prop as the visual center of mass. The projected center should remain over the supporting foot/feet or declared table contact, except for a short transfer that a step or counter-lean visibly resolves.

The base of support is phase-dependent: left foot, right foot, both feet, or an explicitly declared lean/support against the table. Every action spec states the owner of support at each key pose.

### Root, torso, and limbs

- The root/body establishes the primary direction.
- The torso and head may lag or counter-lean.
- The shoulder, upper arm, forearm, and wrist deliver the hand trajectory.
- A free hand or head turn may be secondary; it must not cancel the main action.
- The current nested arm groups provide control points, but the source arm remains a single hand-drawn path. True elbow behavior requires rendered contour review.

## 3. Action construction order

1. Convert the intent to an observable verb: reach, inspect, lift, turn, brace, release.
2. Mark start, anticipation, contact/load, action peak, release, and settle.
3. Declare support and the expected center-of-mass transfer.
4. Pose root, torso, head, and support contacts.
5. Place the primary hand or prop path as an arc.
6. Let shoulder/elbow/wrist follow the path within the rig's actual limits.
7. Add one or two context-specific secondary actions.
8. Choose timing/easing, then restore an explicit end pose.

Do not layer generic sinusoidal motion on every joint. Repetition without a cause reads as mechanical noise.

## 4. Principle application

| Principle | Flork rule |
|---|---|
| Anticipation | Use a task-specific counter-lean, withdrawal, or grip preparation before the main move. |
| Staging | Protect the silhouette, support contact, hand/prop contact, and attention direction. |
| Timing | Give heavy actions preparation and settle; give light actions a shorter but still readable contact. |
| Slow in/out | Use around preparation, contact, release, and settle; avoid smoothing away a deliberate hold. |
| Arcs | Hand, elbow, head, root, and prop should follow an intentional path. |
| Follow through | Let torso/head/free hand finish only when the action gives them a reason. |
| Overlap | Start/stop body parts at different beats; avoid synchronized robotic motion. |
| Secondary action | Add a glance, breath, grip, or balance cue only after the primary read works. |
| Squash/stretch | Optional stylization; never use it to hide missing support or contact. |

## 5. Pattern rules

### Reach

Prepare at the shoulder/body, keep the support foot stable, move the hand on an arc, decelerate at contact, and hold before grasp.

### Inspect / bend

Move the torso/root toward the work surface, preserve the base of support, and use head/face orientation to direct attention. A head-only rotation is not a bend.

### Turn

Attention and torso direction lead; root and feet follow. If holding a prop, grip continuity wins over decorative twisting.

### Lift

Prepare, load, commit, decelerate, hold, and settle. A heavier prop changes the whole body's timing and counteraction, not only the hand.

### Place

Approach the destination, slow before the support plane, establish support, release ownership, then recover the hand/body.

## 6. Evidence split

- **Numerical:** joint limits, timing, trajectory, and support calculations.
- **Automated visual:** sampled-frame continuity, contact/penetration, and support checks.
- **Manual visual:** a reviewer can read intent, balance, weight, and settle at original speed and slow motion.

Build/test success is not a manual animation verdict. Use `ANIMATION_QA_PROTOCOL.md` for the review record.