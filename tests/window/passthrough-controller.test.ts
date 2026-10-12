import { describe, expect, it } from "vitest";
import {
  PassthroughController,
  type InteractiveHitTest,
} from "../../src/shell/window/passthrough-controller";
import type { CursorPosition } from "../../src/shell/window/window-shell";

/** 命中区：圆心 (100, 100)、半径 30 的圆，`padding` 为外扩像素。 */
const circleHitTest: InteractiveHitTest = (x, y, padding) =>
  Math.hypot(x - 100, y - 100) <= 30 + padding;

interface Harness {
  toggles: boolean[];
  move(x: number, y: number): void;
  setDragging(dragging: boolean): void;
  advance(ms: number): void;
}

async function createHarness(isInteractive: InteractiveHitTest): Promise<Harness> {
  let time = 0;
  const timers: Array<{ dueAt: number; callback: () => void }> = [];
  const toggles: boolean[] = [];
  let handler: ((position: CursorPosition) => void) | null = null;

  const controller = new PassthroughController({
    shell: {
      setPassthrough: (ignore) => {
        toggles.push(ignore);
        return Promise.resolve();
      },
      onCursorMoved: (next) => {
        handler = next;
        return Promise.resolve(() => {});
      },
    },
    isInteractive,
    now: () => time,
    schedule: (callback, delayMs) => {
      timers.push({ dueAt: time + delayMs, callback });
      return timers.length;
    },
  });

  await controller.start();

  return {
    toggles,
    move: (x, y) => handler?.({ x, y }),
    setDragging: (dragging) => controller.setDragging(dragging),
    advance: (ms) => {
      time += ms;
      for (const timer of timers.splice(0, timers.length)) {
        if (timer.dueAt <= time) timer.callback();
        else timers.push(timer);
      }
    },
  };
}

describe("PassthroughController", () => {
  it("starts passthrough and becomes interactive once the cursor enters the hit region", async () => {
    const harness = await createHarness(circleHitTest);
    expect(harness.toggles).toEqual([true]);

    harness.move(100, 100);
    expect(harness.toggles).toEqual([true, false]);
  });

  it("recovers interactivity after the cursor left the window region", async () => {
    const harness = await createHarness(circleHitTest);

    harness.move(100, 100);
    harness.move(400, 400);
    harness.advance(31);
    harness.move(100, 100);
    harness.advance(31);

    expect(harness.toggles).toEqual([true, false, true, false]);
  });

  it("keeps interactivity inside the hysteresis band around the hit region", async () => {
    const harness = await createHarness(circleHitTest);

    harness.move(100, 100);
    harness.move(100, 135);
    expect(harness.toggles).toEqual([true, false]);

    harness.move(100, 145);
    harness.advance(31);
    expect(harness.toggles).toEqual([true, false, true]);
  });

  it("stays interactive while dragging even when the cursor leaves the hit region", async () => {
    const harness = await createHarness(circleHitTest);

    harness.move(100, 100);
    harness.setDragging(true);
    harness.advance(50);
    harness.move(500, 500);
    harness.advance(50);
    expect(harness.toggles).toEqual([true, false]);

    harness.setDragging(false);
    expect(harness.toggles).toEqual([true, false, true]);
  });

  it("limits toggling to one per settle interval when the cursor jitters at the boundary", async () => {
    const harness = await createHarness(circleHitTest);

    for (let index = 0; index < 40; index += 1) {
      harness.move(index % 2 === 0 ? 100 : 400, 100);
      harness.advance(5);
    }

    expect(harness.toggles.length).toBeLessThanOrEqual(Math.ceil(200 / 30) + 1);
  });
});
