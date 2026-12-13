# Flork Animation QA Protocol

> The protocol distinguishes deterministic engineering checks from automated visual checks and human animation judgment.

## 1. Evidence levels

| Level | Meaning | What it can prove |
|---|---|---|
| Numerical | Values/state/matrices/timing satisfy assertions | State transitions, limits, continuity numbers, reset values |
| Automated visual | Sampled/rendered frames satisfy declared constraints | Penetration, support gaps, discontinuities, bounds/layer observations |
| Manual visual | Reviewer watches the actual surface | Intent, weight, staging, timing, acting, style and naturalness |

Never collapse these into one `PASS`. A build or unit test is not a manual visual verdict.

## 2. Required sample points

Capture the start/rest pose, anticipation, first contact, grasp/attach, lift/manipulation peak, release/detach, settle/end pose, and cancellation/reset when applicable. Review the action at original speed, `0.5×`, `0.25×`, and frame-by-frame around contact/state events.

Inspect:

- full scene / main camera;
- hand + prop close view;
- feet/support/table contact;
- depth/occlusion transition;
- cancellation and reset.

## 3. Constraint checklist

| Check | Measurement / observation |
|---|---|
| Contact-point error | Scene-space hand/grip or prop/support distance at key frames |
| Transform continuity | Scene displacement before/after bind, detach, cancel, reset |
| Penetration | Prop/table, hand/prop, limb/body and support-plane intersections |
| Foot sliding | Planted support displacement in scene space and slow motion |
| Floating props | Gap between prop support point and declared surface |
| Occlusion | Actual visible order at rest, held, released, and foreground edge |
| Motion path | Hand/elbow/head/root/prop arcs and unintended corners |
| Timing | Phase durations, holds, ease, perceived weight and intent |
| Restoration | Stable end/reset pose after repeat, interrupt, and cancellation |
| Style | Hand-drawn contour, joins, scale, silhouette and line connection |

## 4. A/B procedure

Keep original and revision as separate artifacts. Freeze action spec, viewport, camera, sample frames, and playback rates. Watch A once without labels, record timestamped observations, then watch B under the same conditions. Report what changed, evidence of improvement, regressions/tradeoffs, and unverified points.

A before/after screenshot does not prove temporal quality. A corrected runtime file must not overwrite the initial artifact.

## 5. Failure record

Each failure records:

```text
action / revision
frame or timestamp
camera / playback rate
observed symptom
expected invariant
owning layer or likely cause
minimal reproduction
numerical result (if any)
automated visual result (if any)
manual visual judgment (if any)
```

Do not loosen a tolerance to hide a visual failure. Explain the physical and visual basis for any tolerance change.

## 6. Playground infrastructure plan

Reuse the dev-only Animation Playground. The planned order is:

1. timeline progress drag, current time, and `0.25× / 0.5× / 1×` playback;
2. frame-step and deterministic key-pose capture;
3. anchor, joint, support-plane, grip, and trajectory overlays;
4. automated scene-space constraints for support, attachment, bounds, and layer state;
5. synchronized original/revision A/B comparison.

This phase designs the surface only. None of these controls may be reported as implemented until exercised in the actual Tauri/renderer surface.