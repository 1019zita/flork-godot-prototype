export interface FrameInfo {
  fps: number;
  physicsSteps: number;
}

export class FixedStepLoop {
  private readonly fixedDt = 1 / 120;
  private readonly maxSteps = 6;
  private previousTime = 0;
  private accumulator = 0;
  private frameHandle = 0;
  private running = false;
  private smoothedFps = 60;

  constructor(
    private readonly timeScale: () => number,
    private readonly shouldStep: () => boolean,
    private readonly onStep: (dt: number) => void,
    private readonly onFrame: (frame: FrameInfo) => void,
  ) {}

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

    const realDelta = Math.min((now - this.previousTime) / 1000, 0.05);
    this.previousTime = now;
    this.smoothedFps =
      this.smoothedFps * 0.9 + (realDelta > 0 ? 1 / realDelta : 60) * 0.1;

    let steps = 0;
    if (this.shouldStep()) {
      this.accumulator += realDelta * this.timeScale();
      while (this.accumulator >= this.fixedDt && steps < this.maxSteps) {
        this.onStep(this.fixedDt);
        this.accumulator -= this.fixedDt;
        steps += 1;
      }
      if (steps === this.maxSteps && this.accumulator >= this.fixedDt) {
        this.accumulator %= this.fixedDt;
      }
    } else {
      this.accumulator = 0;
    }

    this.onFrame({ fps: this.smoothedFps, physicsSteps: steps });
    this.frameHandle = requestAnimationFrame(this.tick);
  };
}
