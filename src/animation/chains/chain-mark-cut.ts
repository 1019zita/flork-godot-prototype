import type { AnimationContext } from "../animation-registry";
import { MARKING_TIMING, buildMarkingSegments } from "./marking-stone-chain";
import { CUTTING_TIMING, buildCuttingSegments } from "./cutting-stone-chain";
import { WAIT_POSE } from "./chain-kit";

/**
 * Phase 3.1B combined preview: draw the cut line, then take the stone to the
 * cutter — one continuous timeline composed from the two segment builders.
 * The marking machine owns local time before `markEnd`; the cutting machine
 * after the bridge.
 */

export const MARK_CUT_TIMING = {
  markStart: 0,
  markEnd: MARKING_TIMING.settleEnd,
  bridgeEnd: MARKING_TIMING.settleEnd + 0.7,
  cutEnd: MARKING_TIMING.settleEnd + 0.7 + CUTTING_TIMING.settleEnd,
} as const;

export function buildMarkThenCutChain(
  timeline: gsap.core.Timeline,
  context: AnimationContext,
): void {
  const { character } = context;
  timeline.repeat(-1);

  const markMachine = buildMarkingSegments(timeline, context, MARK_CUT_TIMING.markStart, "mark_");
  const bridge = MARK_CUT_TIMING.bridgeEnd - MARK_CUT_TIMING.markEnd;
  const pose: typeof WAIT_POSE = { ...WAIT_POSE };
  const applyPose = () => character.applyCurvePose(pose);

  // Bridge: a calm beat between the two jobs (both segments start/end on WAIT_POSE).
  timeline.addLabel("bridge", MARK_CUT_TIMING.markEnd);
  timeline.set(pose, { ...WAIT_POSE }, MARK_CUT_TIMING.markEnd);
  timeline.to(pose, {
    duration: bridge / 2, torsoBend: 1.3, ease: "sine.inOut", onUpdate: applyPose,
  }, MARK_CUT_TIMING.markEnd);
  timeline.to(pose, {
    duration: bridge / 2, torsoBend: 0.6, ease: "sine.inOut", onUpdate: applyPose,
  }, MARK_CUT_TIMING.markEnd + bridge / 2);

  const cutOffset = MARK_CUT_TIMING.bridgeEnd;
  const cutMachine = buildCuttingSegments(timeline, context, cutOffset, "cut_");

  const directorUpdate = timeline.eventCallback("onUpdate") as (() => void) | undefined;
  timeline.eventCallback("onUpdate", () => {
    const t = timeline.time();
    if (t < MARK_CUT_TIMING.markEnd) markMachine(t);
    else cutMachine(t - cutOffset);
    if (directorUpdate) directorUpdate();
  });
}
