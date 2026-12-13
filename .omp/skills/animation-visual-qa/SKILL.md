---
name: animation-visual-qa
description: Review Flork SVG + GSAP motion through key-pose sampling, timing, contact, continuity, penetration, foot sliding, floating props, occlusion, trajectories, and A/B visual comparison. Distinguish numeric, automated visual, and human visual evidence.
---

# Flork Animation Visual QA

Use this skill after an action is planned or implemented. It is a review protocol, not a claim that a build or unit test proves natural motion.

## Three evidence levels

1. **Numerical test passed** — values, state transitions, matrices, bounds, and timing satisfy deterministic assertions.
2. **Automated visual check passed** — sampled frames or rendered geometry satisfy declared image/constraint checks. This can catch discontinuity or penetration but cannot judge acting quality by itself.
3. **Manual visual evaluation passed** — a reviewer watches the actual surface at original speed and slow motion, checks the action without relying on debug labels, and records a concrete judgment.

Always report the three levels separately. `pnpm build`, unit tests, and a successful GSAP timeline are only engineering evidence.

## Sampling protocol

For every action, capture:

- start/rest pose;
- anticipation;
- first contact;
- grasp/attach event;
- lift or manipulation peak;
- release/detach event;
- settle/end pose;
- cancellation/reset if the action is interruptible.

Review at original speed, `0.5×`, and `0.25×`. Use frame-by-frame stepping around contact and state changes. Scrub the full timeline in the existing Animation Playground or an equivalent deterministic preview. Inspect the main camera, a close view of the hand/prop, and a side/occlusion view when available.

## Required checks

| Check | Evidence to collect |
|---|---|
| Contact-point error | Scene-space distance between the declared hand/grip or prop/support anchors at sampled frames. |
| Transform continuity | Before/after matrices and pixel/scene displacement at attach, detach, cancel, and reset. |
| Penetration | Prop/table, hand/prop, limbs/body, and support-plane intersections in sampled frames. |
| Foot sliding | Support foot displacement while declared planted, including slow-motion observation. |
| Floating props | Gap between prop support point and surface, especially during Settle. |
| Occlusion | Layer order and visible silhouette during resting, held, and released phases. |
| Motion path | Hand, elbow, head, root, and prop arcs; flag corners or unintended linear cuts. |
| Timing | Phase durations, holds, ease choice, and whether weight/intent reads without labels. |
| Pose restoration | End pose, reset pose, repeated trigger, and rapid cancellation return to stable values. |
| Style preservation | Hand-drawn contour, line joins, scale, and silhouette remain readable; no detached or stretched artwork. |

## A/B review

Keep the original and revision as separate artifacts. Use the same viewport, camera, playback speed, frame samples, and action spec. Watch A first without commentary, record concrete timestamps, then watch B under the same conditions. Report:

- what changed;
- which defect improved and by what evidence;
- any new defect or tradeoff;
- what remains unverified;
- whether the change is technically correct, visually clearer, both, or neither.

Do not overwrite the original with the revision and do not treat a before/after screenshot as proof of temporal quality.

## Proposed QA playground capabilities

Plan these as small extensions of the existing dev-only Animation Playground, not as a new runtime system:

- timeline progress drag and current-time readout;
- `0.25× / 0.5× / 1×` playback and frame-step controls;
- anchor, joint, support-plane, and grip overlays;
- hand/prop trajectory display;
- deterministic key-pose screenshots;
- A/B source/revision loading with synchronized scrub;
- automated scene-space constraints for support, attachment, bounds, and layer state.

These are design targets for Phase 2.1. Do not report them as implemented until the actual surface is exercised.

## Failure reporting

Every failed check includes action, timestamp/frame, camera, observed symptom, expected invariant, likely owning layer, and a minimal reproduction path. Separate an anchor/transform defect from an acting/timing defect. Never hide a failure by loosening a tolerance without recording why the tolerance is physically and visually justified.

## Stop condition

If the review can only inspect source numbers or a static build, report the visual limitation. Do not promote `automated visual check` or `manual visual evaluation` to passed without the corresponding evidence.