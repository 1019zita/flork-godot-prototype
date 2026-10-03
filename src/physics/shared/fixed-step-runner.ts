import type { FixedStepConfig } from "./types";

export interface FrameInfo {
  fps: number;
  physicsSteps: number;
}

export class FixedStepRunner {
  private previousTime = 0;
  private accumulator = 0;
  private frameHandle = 0;
  private running = false;
  private smoothedFps = 60;

  constructor(
    private readonly config: FixedStepConfig,
    private readonly timeScale: () => number,
    private readonly shouldStep: () => boolean,
    private readonly onStep: (dt: number) => void,
    private readonly onFrame: (frame: FrameInfo) => void = () => undefined,
  ) {}

  advance(realDeltaSeconds: number): FrameInfo {
    const realDelta = Math.min(
      Math.max(realDeltaSeconds, 0),
      this.config.maxFrameDeltaSeconds,
    );
    this.smoothedFps =
      this.smoothedFps * 0.9 + (realDelta > 0 ? 1 / realDelta : 60) * 0.1;

    let steps = 0;
    if (this.shouldStep()) {
      this.accumulator += realDelta * this.timeScale();
      while (
        this.accumulator >= this.config.seconds &&
        steps < this.config.maxStepsPerFrame
      ) {
        this.onStep(this.config.seconds);
        this.accumulator -= this.config.seconds;
        steps += 1;
      }
      if (
        steps === this.config.maxStepsPerFrame &&
        this.accumulator >= this.config.seconds
      ) {
        this.accumulator %= this.config.seconds;
      }
    } else {
      this.accumulator = 0;
    }

    return { fps: this.smoothedFps, physicsSteps: steps };
  }

  start(): void {
    if (this.running) return;
    this.running = true;
    this.previousTime = performance.now();
    this.frameHandle = requestAnimationFrame(this.tick);
  }

  stop(): void {
    this.running = false;
    cancelAnimationFrame(this.frameHandle);
  }

  private tick = (now: number): void => {
    if (!this.running) return;
    const frame = this.advance((now - this.previousTime) / 1000);
    this.previousTime = now;
    this.onFrame(frame);
    this.frameHandle = requestAnimationFrame(this.tick);
  };
}
