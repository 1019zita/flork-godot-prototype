import { PERFORMABLE, type Performable } from "../behavior/brain";
import { EXPRESSIONS, type ExpressionId } from "../motion/expressions";

export interface DevToggle {
  label: string;
  get(): boolean;
  set(value: boolean): void;
}

export interface DevPanelHooks {
  onExpression(id: ExpressionId): void;
  onAction(name: Performable): void;
  toggles: DevToggle[];
  readout(): string;
}

const ACTION_LABELS: Record<Performable, string> = {
  inspect: "打灯看石",
  magnifier: "放大镜",
  whistle: "吹口哨",
  lookAround: "东张西望",
  stretch: "伸懒腰",
  doze: "打瞌睡",
  wave: "挥手",
  stroll: "溜达",
};

/** 开发面板：直接驱动表情/动作、切换渲染风格与慢放，实时读出运动层状态。 */
export class DevPanel {
  private readonly readoutEl: HTMLElement;
  private readonly toggleButtons: Array<{ button: HTMLButtonElement; toggle: DevToggle }> = [];
  private lastReadout = 0;

  constructor(
    private readonly root: HTMLElement,
    private readonly hooks: DevPanelHooks,
  ) {
    root.hidden = false;
    root.replaceChildren();

    this.section("表情（同一套参数的不同取值）");
    const exprRow = this.row();
    for (const id of Object.keys(EXPRESSIONS) as ExpressionId[]) {
      exprRow.appendChild(this.button(EXPRESSIONS[id].label, () => hooks.onExpression(id), id));
    }

    this.section("动作（协程脚本，等待“到达”而非时间）");
    const actionRow = this.row();
    for (const name of PERFORMABLE) actionRow.appendChild(this.button(ACTION_LABELS[name], () => hooks.onAction(name), name));

    this.section("开关");
    const toggleRow = this.row();
    for (const toggle of hooks.toggles) {
      const button = this.button(toggle.label, () => {
        toggle.set(!toggle.get());
        this.syncToggles();
      });
      this.toggleButtons.push({ button, toggle });
      toggleRow.appendChild(button);
    }
    this.syncToggles();

    this.section("状态");
    this.readoutEl = document.createElement("div");
    this.readoutEl.className = "readout";
    root.appendChild(this.readoutEl);
  }

  rect(): DOMRect | null {
    return this.root.hidden ? null : this.root.getBoundingClientRect();
  }

  update(now: number): void {
    if (now - this.lastReadout < 200) return;
    this.lastReadout = now;
    this.readoutEl.textContent = this.hooks.readout();
  }

  private syncToggles(): void {
    for (const { button, toggle } of this.toggleButtons) button.classList.toggle("on", toggle.get());
  }

  private section(title: string): void {
    const h = document.createElement("h2");
    h.textContent = title;
    this.root.appendChild(h);
  }

  private row(): HTMLElement {
    const row = document.createElement("div");
    row.className = "row";
    this.root.appendChild(row);
    return row;
  }

  private button(label: string, onClick: () => void, title?: string): HTMLButtonElement {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    if (title) button.title = title;
    button.addEventListener("click", onClick);
    return button;
  }
}
