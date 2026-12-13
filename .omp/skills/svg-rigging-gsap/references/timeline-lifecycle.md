# GSAP Timeline Lifecycle

## Build

- create one paused timeline;
- set defaults for overwrite/ease only where the action contract allows;
- add semantic labels for anticipation, contact, grasp, lift, release, and settle;
- use position parameters for overlap;
- register callbacks that check the action identity before mutating state.

## Replace / cancel

1. kill the active timeline;
2. kill controlled joint tweens;
3. invalidate or guard stale callbacks;
4. restore the animation layer or preserve a declared current pose;
5. clear/retain binding according to the object-state policy;
6. notify the director of cancellation.

## Complete / reset

- publish the terminal state only from the current action;
- clear temporary transforms;
- leave physics-owned transforms alone;
- reset scene objects and bindings explicitly;
- verify repeated triggers return the same home transform.

A timeline's `onComplete` is not an authority after cancellation. Use an action token or equivalent lifecycle guard when asynchronous callbacks are introduced.