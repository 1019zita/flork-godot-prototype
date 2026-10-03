import type { PhysicsParameters, Vec2 } from "../../physics/shared/types";
import { PARAMETER_RANGES } from "./physics-parameter-ranges";
import type { PresetName } from "./physics-presets";

export interface PhysicsMetrics {
  pointerVelocity: Vec2;
  bodyVelocity: Vec2;
  fps: number;
  physicsState: "ACTIVE" | "SLEEP";
  physicsSteps: number;
  maxLimbLength: number;
  maxTipSpeed: number;
  torsoBendDegrees: number;
}

interface TuningCallbacks {
  onParameters(parameters: PhysicsParameters): void;
  onReset(parameters: PhysicsParameters): void;
  onCalibration(enabled: boolean): void;
  onSaveAnchors(): Promise<string>;
}

type ParameterKey = keyof PhysicsParameters;

export class PhysicsTuningPanel {
  private values: PhysicsParameters;
  private readonly inputs = {} as Record<ParameterKey, HTMLInputElement>;
  private readonly outputs = {} as Record<ParameterKey, HTMLOutputElement>;
  private readonly status: HTMLElement;

  constructor(
    root: HTMLElement,
    initial: PhysicsParameters,
    private readonly presets: Record<PresetName, PhysicsParameters>,
    private readonly callbacks: TuningCallbacks,
  ) {
    this.values = { ...initial };
    this.status = this.requireElement(root, "panel-status");

    for (const key of Object.keys(initial) as ParameterKey[]) {
      const input = this.requireElement<HTMLInputElement>(root, `param-${key}`);
      const output = this.requireElement<HTMLOutputElement>(root, `value-${key}`);
      const range = PARAMETER_RANGES[key];
      input.min = String(range.min);
      input.max = String(range.max);
      input.step = String(range.step);
      input.addEventListener("input", () => {
        this.values = { ...this.values, [key]: Number(input.value) };
        this.writeValue(key);
        this.callbacks.onParameters({ ...this.values });
        this.setStatus("Custom parameters active");
      });
      this.inputs[key] = input;
      this.outputs[key] = output;
    }

    root.querySelectorAll<HTMLButtonElement>("[data-preset]").forEach((button) => {
      button.addEventListener("click", () => {
        const name = button.dataset.preset as PresetName;
        this.applyPreset(name);
      });
    });

    this.requireElement<HTMLButtonElement>(root, "reset-physics").addEventListener(
      "click",
      () => {
        this.setValues(this.presets.Soft);
        this.callbacks.onReset({ ...this.values });
        this.setStatus("Pose and parameters reset to Soft");
      },
    );

    this.requireElement<HTMLInputElement>(root, "calibration-mode").addEventListener(
      "change",
      (event) => {
        const enabled = (event.currentTarget as HTMLInputElement).checked;
        this.callbacks.onCalibration(enabled);
        this.setStatus(enabled ? "Calibration: drag cyan anchors" : "Body drag mode");
      },
    );

    this.requireElement<HTMLButtonElement>(root, "save-anchors").addEventListener(
      "click",
      async () => {
        try {
          const path = await this.callbacks.onSaveAnchors();
          this.setStatus(`Anchors saved: ${path}`);
        } catch (error) {
          this.setStatus(`Save failed: ${String(error)}`);
        }
      },
    );

    this.setValues(initial);
  }

  private requireElement<T extends HTMLElement>(root: HTMLElement, id: string): T {
    const element = root.querySelector(`#${id}`);
    if (!element) throw new Error(`Tuning panel is missing #${id}`);
    return element as T;
  }

  private applyPreset(name: PresetName): void {
    this.setValues(this.presets[name]);
    this.callbacks.onParameters({ ...this.values });
    this.setStatus(`${name} preset active`);
  }

  private setValues(parameters: PhysicsParameters): void {
    this.values = { ...parameters };
    for (const key of Object.keys(parameters) as ParameterKey[]) {
      this.inputs[key].value = String(parameters[key]);
      this.writeValue(key);
    }
  }

  private writeValue(key: ParameterKey): void {
    const precision = key === "gravity" || key === "maxSpeed" ? 0 : 2;
    this.outputs[key].value = this.values[key].toFixed(precision);
  }

  currentParameters(): PhysicsParameters {
    return { ...this.values };
  }

  setStatus(message: string): void {
    this.status.textContent = message;
  }

  updateMetrics(metrics: PhysicsMetrics): void {
    this.setMetric("metric-pointer", this.formatVector(metrics.pointerVelocity));
    this.setMetric("metric-body", this.formatVector(metrics.bodyVelocity));
    this.setMetric("metric-fps", metrics.fps.toFixed(0));
    this.setMetric("metric-state", metrics.physicsState);
    this.setMetric("metric-steps", String(metrics.physicsSteps));
    this.setMetric("metric-length", metrics.maxLimbLength.toFixed(1));
    this.setMetric("metric-tip-speed", metrics.maxTipSpeed.toFixed(1));
    this.setMetric("metric-torso-bend", `${metrics.torsoBendDegrees.toFixed(2)}°`);
  }

  private setMetric(id: string, value: string): void {
    const element = document.querySelector(`#${id}`);
    if (element) element.textContent = value;
  }

  private formatVector(value: Vec2): string {
    return `${value.x.toFixed(0)}, ${value.y.toFixed(0)} u/s`;
  }
}
