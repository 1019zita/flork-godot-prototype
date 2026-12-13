import type { BossStateController } from "../../animation/boss-states/boss-state-controller";
import type { AnimationSnapshot, AnimationDirector } from "../../animation/animation-director";
import type { AnimationName } from "../../animation/animation-registry";

const ANIMATION_NAMES: AnimationName[] = [
  "idle",
  "reach",
  "pickup",
  "place",
  "chain_inspect_flashlight",
  "chain_cutting_stone",
  "chain_mark_then_cut",
];

export class AnimationPlayground {
  private readonly state: HTMLElement;
  private readonly action: HTMLElement;
  private readonly propState: HTMLElement;
  private readonly progress: HTMLElement;
  private readonly binding: HTMLElement;
  private readonly timeDisplay: HTMLElement;
  private readonly scrubber: HTMLInputElement;
  private readonly speedButtons: HTMLButtonElement[];
  private readonly anchorToggle: HTMLInputElement;
  private isScrubbing = false;
  private lastTime = 0;

  constructor(
    private readonly root: HTMLElement,
    private readonly director: AnimationDirector,
    options?: {
      onToggleLayoutEditor?: () => void;
      bossStateController?: BossStateController;
    },
  ) {
    this.state = this.requireElement("animation-state");
    this.action = this.requireElement("animation-action");
    this.propState = this.requireElement("animation-prop-state");
    this.progress = this.requireElement("animation-progress");
    this.binding = this.requireElement("animation-binding");
    this.timeDisplay = this.requireElement("animation-time");
    this.scrubber = this.requireElement<HTMLInputElement>("animation-scrubber");
    this.anchorToggle = this.requireElement<HTMLInputElement>("toggle-anchor-overlay");

    // Action buttons
    for (const button of root.querySelectorAll<HTMLButtonElement>("[data-animation]")) {
      const name = button.dataset.animation;
      if (name === "reset") {
        button.addEventListener("click", () => {
          if (options?.bossStateController) {
            options.bossStateController.reset();
          } else {
            this.director.reset();
          }
        });
      } else if (this.isAnimationName(name)) {
        button.addEventListener("click", () => {
          if (options?.bossStateController && options.bossStateController.currentState !== "custom") {
            options.bossStateController.reset();
          }
          this.director.play(name);
        });
      }
    }

    // Scrubber
    this.scrubber.addEventListener("input", () => {
      this.isScrubbing = true;
      const val = parseFloat(this.scrubber.value);
      this.director.seek(val);
    });

    this.scrubber.addEventListener("change", () => {
      this.isScrubbing = false;
    });

    // Speed controls
    this.speedButtons = Array.from(root.querySelectorAll<HTMLButtonElement>("[data-speed]"));
    for (const button of this.speedButtons) {
      button.addEventListener("click", () => {
        const speed = parseFloat(button.dataset.speed ?? "1");
        this.director.setSpeed(speed);
        for (const b of this.speedButtons) {
          b.classList.toggle("is-active", b === button);
        }
      });
    }

    // Anchor overlay toggle
    this.anchorToggle.addEventListener("change", () => {
      document.body.classList.toggle("show-anchors", this.anchorToggle.checked);
    });

    // Chain controls: play/pause, loop toggle, key-pose stepping
    const btnPause = root.querySelector<HTMLButtonElement>("#chain-pause");
    const btnLoop = root.querySelector<HTMLButtonElement>("#chain-loop");
    const btnStepPrev = root.querySelector<HTMLButtonElement>("#chain-step-prev");
    const btnStepNext = root.querySelector<HTMLButtonElement>("#chain-step-next");

    btnPause?.addEventListener("click", () => this.director.togglePause());
    btnLoop?.addEventListener("click", () => {
      const on = !this.director.isLooping();
      this.director.setLoop(on);
      if (btnLoop) {
        btnLoop.textContent = on ? "循环：开" : "循环：关";
        btnLoop.classList.toggle("is-active", on);
      }
    });
    const stepTo = (dir: 1 | -1) => {
      const labels = this.director.getTimelineLabels();
      if (labels.length === 0) return;
      const t = this.lastTime;
      const next =
        dir === 1
          ? labels.find((l) => l.time > t + 0.01)?.time ?? labels[0].time
          : [...labels].reverse().find((l) => l.time < t - 0.01)?.time ?? labels[labels.length - 1].time;
      this.director.seekTime(next);
    };
    btnStepPrev?.addEventListener("click", () => stepTo(-1));
    btnStepNext?.addEventListener("click", () => stepTo(1));

    // Layout Editor toggle
    const btnLayout = root.querySelector<HTMLButtonElement>("#btn-toggle-layout-editor");
    if (btnLayout && options?.onToggleLayoutEditor) {
      btnLayout.addEventListener("click", () => options.onToggleLayoutEditor!());
    }

    // Boss state selector & actions
    const stateSelect = root.querySelector<HTMLSelectElement>("#boss-state-select");
    const btnSave = root.querySelector<HTMLButtonElement>("#boss-state-save");
    const btnRestore = root.querySelector<HTMLButtonElement>("#boss-state-restore");
    const btnExport = root.querySelector<HTMLButtonElement>("#boss-state-export");
    const descEl = root.querySelector<HTMLElement>("#boss-state-description");
    const statusEl = root.querySelector<HTMLElement>("#boss-state-status");

    if (stateSelect && options?.bossStateController) {
      const controller = options.bossStateController;

      const setStatus = (msg: string, isError = false) => {
        if (!statusEl) return;
        statusEl.textContent = msg;
        statusEl.classList.toggle("has-error", isError);
      };

      stateSelect.replaceChildren();
      const customOption = document.createElement("option");
      customOption.value = "custom";
      customOption.textContent = "— Custom —";
      stateSelect.append(customOption);
      for (const s of controller.listStates()) {
        const opt = document.createElement("option");
        opt.value = s.id;
        opt.textContent = s.label;
        stateSelect.append(opt);
      }

      stateSelect.addEventListener("change", () => {
        try {
          if (stateSelect.value === "custom") {
            controller.reset();
            setStatus("已重置为基准状态");
          } else {
            controller.apply(stateSelect.value);
            setStatus(`已应用状态: ${stateSelect.value}`);
          }
        } catch (err) {
          setStatus(`应用失败: ${err instanceof Error ? err.message : String(err)}`, true);
        }
      });

      if (btnSave) {
        btnSave.addEventListener("click", () => {
          try {
            controller.save();
            setStatus(`已保存当前状态 (${controller.currentState})`);
          } catch (err) {
            setStatus(`保存失败: ${err instanceof Error ? err.message : String(err)}`, true);
          }
        });
      }

      if (btnRestore) {
        btnRestore.addEventListener("click", () => {
          try {
            const ok = controller.restore();
            if (ok) {
              setStatus(`已恢复保存的状态 (${controller.currentState})`);
            } else {
              setStatus("未找到已保存的状态数据", true);
            }
          } catch (err) {
            setStatus(`恢复失败: ${err instanceof Error ? err.message : String(err)}`, true);
          }
        });
      }

      if (btnExport) {
        btnExport.addEventListener("click", () => {
          try {
            const scene = controller.exportScene();
            const stateId = controller.currentState;
            const json = JSON.stringify(scene, null, 2);
            const blob = new Blob([json], { type: "application/json" });
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `${stateId}.scene.json`;
            a.click();
            URL.revokeObjectURL(url);
            setStatus(`已导出 ${stateId}.scene.json`);
          } catch (err) {
            setStatus(`导出失败: ${err instanceof Error ? err.message : String(err)}`, true);
          }
        });
      }

      controller.subscribe((snap) => {
        const cur = snap.stateId;
        stateSelect.value = cur;
        const isCustom = cur === "custom";

        if (btnSave) btnSave.disabled = isCustom;
        if (btnRestore) btnRestore.disabled = isCustom;
        if (btnExport) btnExport.disabled = isCustom;

        if (descEl) {
          descEl.textContent = snap.description ?? (isCustom ? "用户自定义基准场景" : "");
        }
      });
    }

    director.subscribe((snapshot) => this.update(snapshot));
  }

  update(snapshot: AnimationSnapshot): void {
    this.state.textContent = snapshot.state.toUpperCase();
    this.action.textContent = snapshot.action.toUpperCase();
    this.propState.textContent = snapshot.propState.replace(/_/g, " ");
    this.progress.textContent = `${Math.round(snapshot.progress * 100)}%`;
    this.timeDisplay.textContent = `${snapshot.time.toFixed(2)}s / ${snapshot.duration.toFixed(2)}s`;
    this.binding.textContent = snapshot.binding;
    this.lastTime = snapshot.time;

    const btnPause = this.root.querySelector<HTMLButtonElement>("#chain-pause");
    if (btnPause) btnPause.textContent = snapshot.isPaused ? "▶ 播放" : "⏸ 暂停";
    const btnLoop = this.root.querySelector<HTMLButtonElement>("#chain-loop");
    if (btnLoop) {
      const label = snapshot.looping ? "循环：开" : "循环：关";
      if (btnLoop.textContent !== label) {
        btnLoop.textContent = label;
        btnLoop.classList.toggle("is-active", snapshot.looping);
      }
    }

    if (!this.isScrubbing) {
      this.scrubber.value = String(snapshot.progress);
    }
  }

  private isAnimationName(value: string | undefined): value is AnimationName {
    return value !== undefined && ANIMATION_NAMES.includes(value as AnimationName);
  }

  private requireElement<T extends HTMLElement = HTMLElement>(id: string): T {
    const element = this.root.querySelector<HTMLElement>(`#${id}`);
    if (!element) throw new Error(`Animation Playground is missing #${id}`);
    return element as T;
  }
}
