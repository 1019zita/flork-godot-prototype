# Phase 2.1 Animation Repair Plan

> Planning only. This phase is not started by the knowledge-infrastructure delivery.

## Goal

Repair the current Workshop Scene interaction defects without adding new action families: establish correct scene space, eliminate stone teleport/occlusion errors, and make the arm/hand contact visually credible.

## Ordered work

### 2.1.1 Measure the scene contract

- Inspect the visible table top, front edge, work surface, stone bottom, and character foot contacts in the shared `-45 -30 230 205` frame.
- Add explicit semantic anchors to a versioned manifest or scene contract.
- Verify object home transforms against visible contacts, not image padding.
- Define the render layer for resting, held, released, and foreground-edge phases.

**Acceptance:** feet and resting stone land on measured support; no coordinate-space mixing; clean preview shows intended depth.

### 2.1.2 Make prop ownership continuous

- Extend the prop model with the declared states and action tokens.
- At bind/detach, preserve the prop's scene/world matrix and solve the grip offset/orientation from measured anchors.
- Keep one owner of a held prop; guard stale timeline callbacks after cancellation.
- Move a held prop to an explicit held layer or another reviewed depth solution.

**Acceptance:** scene-space grip error stays within the action spec at attach/detach; no table penetration, floating, stale binding, or held-prop occlusion failure; reset is deterministic after rapid replacement.

### 2.1.3 Resolve the elbow strategy

- Decide whether to separate the original arm contour into visually safe upper/forearm/hand paths or keep a pose-level transform with a documented limitation.
- If using two-bone IK, declare segment lengths, pole side, limits, target space, and fallback behavior.
- Review the rendered contour at rest, reach, grasp, and hold before expanding the rig.

**Acceptance:** elbow/wrist targets are reachable without contour gaps or impossible bends; the result is not described as complete IK until the visual gate passes.

### 2.1.4 Extend Playground QA surface

- Add progress drag, current-time display, `0.25×/0.5×/1×`, and frame-step.
- Add opt-in anchor/joint/support/grip/path overlays.
- Capture deterministic key-pose screenshots and numerical constraint output.
- Add A/B synchronized scrub only after single-action sampling is stable.

**Acceptance:** the actual dev surface can reproduce every evidence item in `ANIMATION_QA_PROTOCOL.md`; production preview remains free of debug UI.

### 2.1.5 Review and close

- Run numeric tests and automated sampled-frame checks.
- Inspect original speed, `0.5×`, `0.25×`, and frame-step around contacts.
- Compare the initial and corrected interaction without overwriting the initial artifact.
- Record what is technically correct, what is visually accepted, and what remains unverified.

## Explicit non-goals

No walking, stall, cut, grind, particles, AI, PixiJS, Blender MCP, new physics engine, PNG edits, or large runtime refactor is included in Phase 2.1.