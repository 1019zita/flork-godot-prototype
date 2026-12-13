# Flork Motion Design Principles

## 1. Use principles as decisions, not decoration

The animation principles are a decision checklist. Apply only the principles that clarify the action; mechanical application of every principle makes a small hand-drawn character noisy.

| Principle | Flork application | Failure signal |
|---|---|---|
| Anticipation | Small task-specific preparation before reach, lift, impact, or turn | Main motion starts without cause |
| Staging | Keep action line, contact, prop, and attention readable in the current camera | Reviewer needs labels to understand the beat |
| Timing | Contrast preparation, action, contact hold, and settle | Everything moves at one speed |
| Slow in / slow out | Ease around load/contact/release; preserve intentional holds | Contact is rushed or motion floats |
| Arcs | Use continuous hand/head/prop trajectories | Axis-aligned corners or sudden direction changes |
| Follow through | Let body/head/free hand finish when inertia or attention warrants it | All parts stop on the same frame |
| Overlapping action | Offset related body/prop responses | Synchronized robotic motion |
| Secondary action | One or two contextual cues after the main read | Constant ambient wiggle competes with intent |
| Squash and stretch | Limited stylization after support/contact are correct | Deformation hides a spatial defect |

## 2. Timing grammar

Plan duration by phase rather than by one arbitrary total:

```text
prepare → commit → contact/hold → release → settle
```

A heavy action generally needs more preparation and settle than a light one. The exact numbers are action-specific and must be recorded in `ACTION_SPEC.md`; do not copy a timing constant from another clip without a reason.

Use GSAP labels for semantic beats and position parameters for overlap. Use core eases unless a custom curve is justified. A timeline can be numerically well-formed and still feel wrong; visual review is required.

## 3. Readability hierarchy

When choices conflict, prioritize:

1. spatial/contact correctness;
2. clear action intent and staging;
3. support and weight response;
4. style preservation and contour continuity;
5. secondary motion and polish.

Do not trade a correct grip or support plane for a more decorative arc.

## 4. A/B correction loop

1. Freeze the action spec, source asset, camera, and timing context.
2. Watch the initial version at original speed without relying on debug labels.
3. Record exact frames/timestamps and separate technical defects from taste judgments.
4. Make the smallest correction that addresses the cause.
5. Watch initial and revision side by side or in synchronized playback.
6. Promote only reusable, evidence-backed lessons into the relevant Skill or reference.

Keep the initial and revised artifacts separate. A revision is not accepted because it is newer or smoother; it must improve a named criterion without adding a regression.

## 5. Boundaries for this phase

This knowledge layer does not modify the existing Workshop Scene, split the original SVG, or add new runtime actions. It defines the design gate for Phase 2.1: scene anchors and depth, continuous prop ownership, a reviewed elbow strategy, and a visual QA surface.