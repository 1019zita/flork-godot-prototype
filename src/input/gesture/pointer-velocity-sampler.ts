import { clampMagnitude } from "../../physics/shared/vector";
import type { PointerSamplingConfig, Vec2 } from "../../physics/shared/types";

interface PointerSample {
  point: Vec2;
  time: number;
}

export class PointerVelocitySampler {
  private samples: PointerSample[] = [];

  constructor(private readonly config: PointerSamplingConfig) {}

  reset(): void {
    this.samples = [];
  }

  add(point: Vec2, time: number): void {
    if (!Number.isFinite(point.x) || !Number.isFinite(point.y) || !Number.isFinite(time)) {
      return;
    }
    this.samples.push({ point: { ...point }, time });
    const cutoff = time - this.config.windowMs;
    this.samples = this.samples
      .filter((sample) => sample.time >= cutoff)
      .slice(-this.config.maxSamples);
  }

  estimate(): Vec2 {
    if (this.samples.length < 2) return { x: 0, y: 0 };
    const newest = this.samples[this.samples.length - 1];
    const origin = this.samples[0].time;
    let weightSum = 0;
    let timeMean = 0;
    let xMean = 0;
    let yMean = 0;

    this.samples.forEach((sample, index) => {
      const weight = 1 + index / Math.max(1, this.samples.length - 1);
      const time = (sample.time - origin) / 1000;
      weightSum += weight;
      timeMean += weight * time;
      xMean += weight * sample.point.x;
      yMean += weight * sample.point.y;
    });
    timeMean /= weightSum;
    xMean /= weightSum;
    yMean /= weightSum;

    let denominator = 0;
    let xNumerator = 0;
    let yNumerator = 0;
    for (let index = 0; index < this.samples.length; index += 1) {
      const sample = this.samples[index];
      const weight = 1 + index / Math.max(1, this.samples.length - 1);
      const time = (sample.time - origin) / 1000;
      const centered = time - timeMean;
      denominator += weight * centered * centered;
      xNumerator += weight * centered * (sample.point.x - xMean);
      yNumerator += weight * centered * (sample.point.y - yMean);
    }

    if (denominator < 1e-7 || newest.time === origin) return { x: 0, y: 0 };
    return clampMagnitude(
      { x: xNumerator / denominator, y: yNumerator / denominator },
      this.config.maxReleaseSpeed,
    );
  }
}
