# Attachment Continuity Review

## Attach

1. Sample the prop grip point in scene space immediately before the bind.
2. Record hand attachment scene matrix and prop scene matrix.
3. Establish the grip offset/orientation in prop-local space.
4. Bind or reparent.
5. Sample the same grip point immediately after.
6. Reject the transition if the displacement exceeds the action tolerance.

## Hold

- `hand_attachment` drives the prop transform once ownership is `HELD`.
- The prop does not independently tween its world `x/y` while bound.
- If the hand moves, the prop follows through the same matrix path.
- Render layer keeps the grip visible; logical parent and draw order may be different but must be explicit.

## Detach

1. Sample the current held scene transform.
2. Remove binding without changing that scene transform.
3. Establish the destination/support trajectory.
4. Move to support, then mark `RESTING_ON_SURFACE` after settle.

## Failure signatures

- one-frame jump at bind: world transform was not preserved;
- prop slides through hand: grip anchor or orientation is wrong;
- prop floats after release: support point is not the bottom/contact point;
- prop is hidden behind the character: layer policy is missing;
- reset drifts: relative transforms or stale binding were not cleared.