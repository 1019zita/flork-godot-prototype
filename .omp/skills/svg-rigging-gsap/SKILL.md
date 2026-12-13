---
name: svg-rigging-gsap
description: Build and review Flork's nested SVG rig, pivots, shoulder-elbow-wrist hierarchy, optional two-bone IK, and GSAP timeline lifecycle. Use for SVG/GSAP animation implementation after spatial and pose contracts are defined.
---

# Flork SVG Rigging and GSAP

Use this skill for the implementation boundary between hand-drawn SVG structure and GSAP-controlled animation. Preserve the original contour and line joins; do not replace a rig problem with CSS layout animation.

## Current rig contract

The runtime working copy uses this hierarchy:

```text
#flork__root
└─ #flork__animation
   ├─ leg_*__animation → leg_*__physics → leg_*
   ├─ arm_*__animation
   │  └─ arm_*__upper → arm_*__forearm → arm_*__hand
   │     ├─ joint anchors: shoulder / elbow / wrist
   │     ├─ hand_attachment_*
   │     └─ arm_*__physics → arm_*
   └─ body__animation → body + face
```

`CharacterRig` resolves named animation groups and hand attachments. `JointController` is the only current GSAP write boundary for controlled joints and resets them with `clearProps`. The physics renderer owns `__physics` groups; GSAP must write `__animation` groups so the two systems do not overwrite the same transform.

The original source arm is still one hand-drawn path. The nested upper/forearm/hand groups and elbow anchors provide a safe preparation for later joint work, but a true visual elbow requires separating or otherwise preserving the contour at the elbow and passing a rendered visual review. Never call the current scaffold a complete IK rig.

## Pivots and SVG transforms

- Put the shoulder, elbow, wrist, and hand attachment coordinates in the same scene/viewBox space as the rig.
- Use a stable joint pivot: nested groups with local origins or GSAP `svgOrigin` in the SVG's global user space. Do not guess a CSS percentage pivot for a viewBox-driven SVG.
- Prefer GSAP transform aliases (`x`, `y`, `rotation`, `scaleX`, `scaleY`) and explicit `svgOrigin` over rewriting raw `transform` strings.
- Do not set both `transformOrigin` and `svgOrigin` for one tween.
- When a joint has a parent transform, solve the child in the parent's local space. A world-space target is an input to the solver, not a value to paste directly into a child `transform`.

## Forward kinematics

For a two-segment arm with shoulder `S`, elbow `E`, wrist `W`, and angles `a1/a2`:

```text
E = S + R(a1) · (L1, 0)
W = E + R(a1 + a2) · (L2, 0)
```

Use forward kinematics to validate the rendered result even when a pose is authored by keyframes. Keep segment lengths, joint limits, and the original rest pose explicit. A valid mathematical endpoint can still produce an unreadable contour or an impossible elbow bend.

## Basic two-bone IK boundary

Use a basic two-bone solve only when the target and pole direction are declared:

1. Convert the target and pole from scene/world space into the shoulder parent's local space.
2. Clamp target distance to `[abs(L1-L2), L1+L2]` with a documented reach policy.
3. Solve the shoulder angle with the law of cosines.
4. Solve the elbow bend with the selected pole side; keep the bend sign continuous across frames.
5. Convert the result into the nested upper/forearm local rotations.
6. Validate wrist/grip error, joint limits, contour continuity, and occlusion.

Do not add an IK solver merely to make `Reach` hit an endpoint. If the artwork cannot support the joint separation, keep a pose-level solution and record the limitation.

## Timeline composition

Use one named timeline per action, with defaults and labels:

```ts
const tl = gsap.timeline({ paused: true, defaults: { overwrite: "auto" } });
tl.addLabel("anticipation", 0)
  .addLabel("contact", 0.65)
  .addLabel("release", 1.5)
  .addLabel("settle", 1.9);
```

- Labels express semantic beats; position parameters express overlap.
- Sequence body, hand, prop, and secondary motion on one master timeline or clearly composed child timelines.
- Use `gsap.utils` for clamping, mapping, interpolation, and reusable trajectory functions rather than ad-hoc arithmetic in every tween.
- Register a GSAP plugin once at module/app scope before using it. Do not introduce a plugin when core transforms solve the problem.
- Apply `gsap-performance` rules: transforms over layout, batch reads before writes, reuse/kill timelines, and avoid per-frame allocation.

## Lifecycle and cancellation

The runtime invariant is one active `AnimationDirector` timeline:

1. kill the current timeline and relevant joint tweens;
2. reset the animation layer before building a new action;
3. restore or explicitly preserve prop bindings according to the action state;
4. build a paused timeline with event callbacks;
5. play from time 0;
6. on completion, publish the named terminal state;
7. on cancellation or reset, clear transforms, bindings, scene objects, and listeners that belong to the action.

A timeline completing without errors is not enough. Verify rapid action replacement, reset during Contact/Held, and cancellation while a prop is attached. No callback may rebind a prop after the action has been cancelled.

## Pose restoration

Every clip declares its start and end pose. `reset` is an explicit lifecycle operation, not a side effect of a new tween. Avoid relative transforms that accumulate across repeated triggers; use known rest values, `clearProps`, or a deterministic pose snapshot. Preserve physics-owned transforms and never clear a physics layer from animation cleanup.

## Implementation gate

Before changing runtime code, the action spec and spatial/body/prop contracts must identify: affected IDs, pivots, support plane, contact/grip points, state transitions, labels, cancellation behavior, reset values, and QA evidence. This skill does not authorize a runtime change in the current knowledge-infrastructure phase.