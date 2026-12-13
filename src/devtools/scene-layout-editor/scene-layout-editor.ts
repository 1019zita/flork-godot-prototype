import {
  DEFAULT_SCENE_LAYOUT,
  LAYOUT_OBJECT_LABELS,
  LayoutHistory,
  cloneSceneLayout,
  validateSceneLayout,
  type LayoutObjectId,
  type SceneLayoutConfig,
} from "../../render/workshop/scene-layout";
import type { WorkshopScene } from "../../render/workshop/workshop-scene";
import type { WindowShell } from "../../shell/window/window-shell";

export interface SceneLayoutEditorOptions {
  root: HTMLElement;
  scene: WorkshopScene;
  shell: WindowShell;
  getCharacterTransform: () => { x: number; y: number; scale: number; rotation: number };
  setCharacterTransform: (t: { x: number; y: number; scale: number; rotation: number }) => void;
  onLayoutChange: (layout: SceneLayoutConfig) => void;
  onEditModeToggle: (enabled: boolean) => void;
}

export class SceneLayoutEditor {
  private layout: SceneLayoutConfig = cloneSceneLayout(DEFAULT_SCENE_LAYOUT);
  private readonly history = new LayoutHistory();
  private baselineLayout: SceneLayoutConfig = cloneSceneLayout(DEFAULT_SCENE_LAYOUT);
  private selectedObject: LayoutObjectId = "table";
  private isEditMode = false;

  // DOM Elements
  private readonly panel: HTMLElement;
  private readonly objectSelect: HTMLSelectElement;
  private readonly inputX: HTMLInputElement;
  private readonly inputY: HTMLInputElement;
  private readonly inputScale: HTMLInputElement;
  private readonly inputRot: HTMLInputElement;
  private readonly btnResetObject: HTMLButtonElement;
  private readonly btnResetAll: HTMLButtonElement;
  private readonly btnUndo: HTMLButtonElement;
  private readonly btnRedo: HTMLButtonElement;
  private readonly btnSave: HTMLButtonElement;
  private readonly btnExport: HTMLButtonElement;
  private readonly btnClose: HTMLButtonElement;
  private readonly statusMsg: HTMLElement;

  // SVG Overlay elements
  private overlaySvg!: SVGSVGElement;
  private overlayGroup!: SVGGElement;
  private groundLine!: SVGLineElement;
  private tableTopLine!: SVGLineElement;
  private tableFrontLine!: SVGLineElement;
  private workSurfaceRect!: SVGRectElement;
  private selectionBox!: SVGRectElement;
  private anchorCircle!: SVGCircleElement;
  private scaleHandle!: SVGRectElement;

  private isDraggingObject = false;
  private isDraggingScale = false;
  private dragStartScenePoint = { x: 0, y: 0 };
  private dragStartTransform = { x: 0, y: 0, scale: 1, rotation: 0 };

  constructor(private readonly options: SceneLayoutEditorOptions) {
    this.panel = options.root;
    this.objectSelect = this.require<HTMLSelectElement>("layout-object-select");
    this.inputX = this.require<HTMLInputElement>("layout-input-x");
    this.inputY = this.require<HTMLInputElement>("layout-input-y");
    this.inputScale = this.require<HTMLInputElement>("layout-input-scale");
    this.inputRot = this.require<HTMLInputElement>("layout-input-rot");
    this.btnResetObject = this.require<HTMLButtonElement>("layout-btn-reset-obj");
    this.btnResetAll = this.require<HTMLButtonElement>("layout-btn-reset-all");
    this.btnUndo = this.require<HTMLButtonElement>("layout-btn-undo");
    this.btnRedo = this.require<HTMLButtonElement>("layout-btn-redo");
    this.btnSave = this.require<HTMLButtonElement>("layout-btn-save");
    this.btnExport = this.require<HTMLButtonElement>("layout-btn-export");
    this.btnClose = this.require<HTMLButtonElement>("layout-btn-close");
    this.statusMsg = this.require<HTMLElement>("layout-status");

    this.initUI();
    this.initOverlay();
  }

  async loadInitialLayout(initialLayout?: SceneLayoutConfig): Promise<void> {
    try {
      const persisted = await this.options.shell.loadSceneLayout();
      if (persisted) {
        this.layout = validateSceneLayout(persisted);
        this.baselineLayout = cloneSceneLayout(this.layout);
        this.applyCurrentLayout();
        this.setStatus("Loaded the latest saved layout (all six scene objects)");
        return;
      }
    } catch (e) {
      console.warn("[layout-editor] Could not load persisted layout", e);
    }

    if (initialLayout) {
      this.layout = cloneSceneLayout(initialLayout);
      this.baselineLayout = cloneSceneLayout(this.layout);
      this.applyCurrentLayout();
      this.setStatus("Loaded captured saved mother scene; disk save unchanged");
    }
  }

  getLayout(): SceneLayoutConfig {
    return cloneSceneLayout(this.layout);
  }

  isInEditMode(): boolean {
    return this.isEditMode;
  }

  setEditMode(enabled: boolean): void {
    if (this.isEditMode === enabled) return;
    this.isEditMode = enabled;
    document.body.classList.toggle("layout-edit-mode", enabled);
    this.panel.classList.toggle("is-active", enabled);
    this.overlayGroup.style.display = enabled ? "inline" : "none";
    this.options.onEditModeToggle(enabled);

    if (enabled) {
      this.syncInputsFromLayout();
      this.updateOverlay();
      this.setStatus(`Editing: ${LAYOUT_OBJECT_LABELS[this.selectedObject]}`);
    } else {
      this.setStatus("Normal interaction mode");
    }
  }

  private initUI(): void {
    // Populate object select
    this.objectSelect.replaceChildren();
    for (const [id, label] of Object.entries(LAYOUT_OBJECT_LABELS)) {
      const option = document.createElement("option");
      option.value = id;
      option.textContent = label;
      this.objectSelect.append(option);
    }
    this.objectSelect.value = this.selectedObject;

    this.objectSelect.addEventListener("change", () => {
      this.selectedObject = this.objectSelect.value as LayoutObjectId;
      this.syncInputsFromLayout();
      this.updateOverlay();
      this.setStatus(`Selected: ${LAYOUT_OBJECT_LABELS[this.selectedObject]}`);
    });

    // Input changes
    const onInputChange = () => {
      this.history.push(this.layout);
      const obj = this.layout.objects[this.selectedObject];
      obj.x = parseFloat(this.inputX.value) || 0;
      obj.y = parseFloat(this.inputY.value) || 0;
      obj.scale = Math.max(0.1, parseFloat(this.inputScale.value) || 1);
      obj.rotation = parseFloat(this.inputRot.value) || 0;
      this.applyCurrentLayout();
      this.updateOverlay();
      this.updateHistoryButtons();
    };

    this.inputX.addEventListener("input", onInputChange);
    this.inputY.addEventListener("input", onInputChange);
    this.inputScale.addEventListener("input", onInputChange);
    this.inputRot.addEventListener("input", onInputChange);

    // Reset object
    this.btnResetObject.addEventListener("click", () => {
      this.history.push(this.layout);
      this.layout.objects[this.selectedObject] = {
        ...this.baselineLayout.objects[this.selectedObject],
      };
      this.applyCurrentLayout();
      this.syncInputsFromLayout();
      this.updateOverlay();
      this.updateHistoryButtons();
      this.setStatus(`Reset ${LAYOUT_OBJECT_LABELS[this.selectedObject]}`);
    });

    // Reset all
    this.btnResetAll.addEventListener("click", () => {
      this.history.push(this.layout);
      this.layout = cloneSceneLayout(this.baselineLayout);
      this.applyCurrentLayout();
      this.syncInputsFromLayout();
      this.updateOverlay();
      this.updateHistoryButtons();
      this.setStatus("All objects restored to the saved mother layout");
    });

    // Undo / Redo
    this.btnUndo.addEventListener("click", () => {
      const prev = this.history.undo(this.layout);
      if (prev) {
        this.layout = prev;
        this.applyCurrentLayout();
        this.syncInputsFromLayout();
        this.updateOverlay();
        this.updateHistoryButtons();
        this.setStatus("Undo");
      }
    });

    this.btnRedo.addEventListener("click", () => {
      const next = this.history.redo(this.layout);
      if (next) {
        this.layout = next;
        this.applyCurrentLayout();
        this.syncInputsFromLayout();
        this.updateOverlay();
        this.updateHistoryButtons();
        this.setStatus("Redo");
      }
    });

    // Save
    // Save All
    this.btnSave.addEventListener("click", async () => {
      try {
        const path = await this.options.shell.saveSceneLayout(this.layout);
        this.setStatus(`Saved all 6 scene objects: ${path}`);
      } catch (err) {
        this.setStatus(`Save failed: ${String(err)}`);
      }
    });

    // Export JSON
    this.btnExport.addEventListener("click", () => {
      const json = JSON.stringify(this.layout, null, 2);
      const blob = new Blob([json], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "scene-layout.json";
      a.click();
      URL.revokeObjectURL(url);
      this.setStatus("Exported all 6 scene objects JSON");
    });

    // Close
    this.btnClose.addEventListener("click", () => {
      this.setEditMode(false);
    });

    this.updateHistoryButtons();
  }

  private initOverlay(): void {
    this.overlaySvg = this.options.scene.getSvgElement();

    this.overlayGroup = document.createElementNS("http://www.w3.org/2000/svg", "g");
    this.overlayGroup.id = "layout-editor-overlay-group";
    this.overlayGroup.style.display = "none";
    this.overlayGroup.setAttribute("class", "layout-editor-overlay");

    // Semantic guides
    this.groundLine = this.createSvg("line", {
      class: "layout-guide ground-guide",
      x1: "-45",
      y1: "120.8",
      x2: "185",
      y2: "120.8",
    });
    this.tableTopLine = this.createSvg("line", {
      class: "layout-guide table-guide",
      x1: "-45",
      y1: "60.73",
      x2: "185",
      y2: "60.73",
    });
    this.tableFrontLine = this.createSvg("line", {
      class: "layout-guide table-guide",
      x1: "-45",
      y1: "80.0",
      x2: "185",
      y2: "80.0",
    });
    this.workSurfaceRect = this.createSvg("rect", {
      class: "layout-guide work-surface-guide",
      x: "22",
      y: "60.73",
      width: "96",
      height: "19.27",
    });

    // Selection bbox & handles
    this.selectionBox = this.createSvg("rect", {
      class: "layout-selection-box",
      x: "0",
      y: "0",
      width: "10",
      height: "10",
    });
    this.anchorCircle = this.createSvg("circle", {
      class: "layout-anchor-marker",
      r: "1.8",
    });
    this.scaleHandle = this.createSvg("rect", {
      class: "layout-scale-handle",
      width: "3",
      height: "3",
    });

    this.overlayGroup.append(
      this.groundLine,
      this.tableTopLine,
      this.tableFrontLine,
      this.workSurfaceRect,
      this.selectionBox,
      this.anchorCircle,
      this.scaleHandle,
    );
    this.overlaySvg.append(this.overlayGroup);

    // Overlay interactive dragging
    this.selectionBox.addEventListener("pointerdown", (e) => this.onObjectPointerDown(e));
    this.scaleHandle.addEventListener("pointerdown", (e) => this.onScalePointerDown(e));
    window.addEventListener("pointermove", (e) => this.onWindowPointerMove(e));
    window.addEventListener("pointerup", () => this.onWindowPointerUp());
  }

  private onObjectPointerDown(event: PointerEvent): void {
    if (!this.isEditMode || event.button !== 0) return;
    this.isDraggingObject = true;
    this.history.push(this.layout);
    this.dragStartScenePoint = this.screenToScene(event.clientX, event.clientY);
    this.dragStartTransform = { ...this.layout.objects[this.selectedObject] };
    event.stopPropagation();
  }

  private onScalePointerDown(event: PointerEvent): void {
    if (!this.isEditMode || event.button !== 0) return;
    this.isDraggingScale = true;
    this.history.push(this.layout);
    this.dragStartScenePoint = this.screenToScene(event.clientX, event.clientY);
    this.dragStartTransform = { ...this.layout.objects[this.selectedObject] };
    event.stopPropagation();
  }

  private onWindowPointerMove(event: PointerEvent): void {
    if (!this.isEditMode) return;

    if (this.isDraggingObject) {
      const cur = this.screenToScene(event.clientX, event.clientY);
      const dx = cur.x - this.dragStartScenePoint.x;
      const dy = cur.y - this.dragStartScenePoint.y;
      const obj = this.layout.objects[this.selectedObject];
      obj.x = parseFloat((this.dragStartTransform.x + dx).toFixed(2));
      obj.y = parseFloat((this.dragStartTransform.y + dy).toFixed(2));
      this.applyCurrentLayout();
      this.syncInputsFromLayout();
      this.updateOverlay();
    } else if (this.isDraggingScale) {
      const cur = this.screenToScene(event.clientX, event.clientY);
      const obj = this.layout.objects[this.selectedObject];
      const startDist = Math.hypot(
        this.dragStartScenePoint.x - obj.x,
        this.dragStartScenePoint.y - obj.y,
      );
      const curDist = Math.hypot(cur.x - obj.x, cur.y - obj.y);
      if (startDist > 1) {
        const ratio = curDist / startDist;
        obj.scale = Math.max(0.1, parseFloat((this.dragStartTransform.scale * ratio).toFixed(2)));
        this.applyCurrentLayout();
        this.syncInputsFromLayout();
        this.updateOverlay();
      }
    }
  }

  private onWindowPointerUp(): void {
    if (this.isDraggingObject || this.isDraggingScale) {
      this.isDraggingObject = false;
      this.isDraggingScale = false;
      this.updateHistoryButtons();
    }
  }

  private screenToScene(clientX: number, clientY: number): { x: number; y: number } {
    const pt = this.overlaySvg.createSVGPoint();
    pt.x = clientX;
    pt.y = clientY;
    const ctm = this.overlaySvg.getScreenCTM();
    if (!ctm) return { x: 0, y: 0 };
    const local = pt.matrixTransform(ctm.inverse());
    return { x: local.x, y: local.y };
  }

  private applyCurrentLayout(): void {
    this.options.scene.applyLayout(this.layout);
    this.options.setCharacterTransform(this.layout.objects.character);
    this.options.onLayoutChange(cloneSceneLayout(this.layout));
  }

  private syncInputsFromLayout(): void {
    const obj = this.layout.objects[this.selectedObject];
    this.inputX.value = String(obj.x);
    this.inputY.value = String(obj.y);
    this.inputScale.value = String(obj.scale);
    this.inputRot.value = String(obj.rotation);
  }

  private updateOverlay(): void {
    const obj = this.layout.objects[this.selectedObject];
    this.anchorCircle.setAttribute("cx", String(obj.x));
    this.anchorCircle.setAttribute("cy", String(obj.y));

    // Approximate bounds for selected object
    let bw = 30;
    let bh = 30;
    if (this.selectedObject === "table") {
      bw = 146 * obj.scale;
      bh = 76 * obj.scale;
    } else if (this.selectedObject === "character") {
      // Full visible rig silhouette including hands, arms and feet; the old body-only estimate orphaned the resize box.
      bw = 94 * obj.scale;
      bh = 106 * obj.scale;
    } else if (this.selectedObject === "raw_stone") {
      bw = 30 * obj.scale;
      bh = 23 * obj.scale;
    } else if (this.selectedObject === "digital_scale") {
      bw = 35 * obj.scale;
      bh = 21 * obj.scale;
    }

    const bx = obj.x - bw / 2;
    const by = obj.y - bh / 2;

    this.selectionBox.setAttribute("x", String(bx));
    this.selectionBox.setAttribute("y", String(by));
    this.selectionBox.setAttribute("width", String(bw));
    this.selectionBox.setAttribute("height", String(bh));
    this.selectionBox.setAttribute(
      "transform",
      `rotate(${obj.rotation} ${obj.x} ${obj.y})`,
    );

    // Scale handle at bottom-right corner
    this.scaleHandle.setAttribute("x", String(bx + bw - 1.5));
    this.scaleHandle.setAttribute("y", String(by + bh - 1.5));
    this.scaleHandle.setAttribute(
      "transform",
      `rotate(${obj.rotation} ${obj.x} ${obj.y})`,
    );
  }

  private updateHistoryButtons(): void {
    this.btnUndo.disabled = !this.history.canUndo();
    this.btnRedo.disabled = !this.history.canRedo();
  }

  private setStatus(msg: string): void {
    this.statusMsg.textContent = msg;
  }

  private require<T extends Element>(id: string): T {
    const el = this.panel.querySelector(`#${id}`);
    if (!el) throw new Error(`SceneLayoutEditor missing #${id}`);
    return el as T;
  }

  private createSvg<K extends keyof SVGElementTagNameMap>(
    tag: K,
    attrs: Record<string, string>,
  ): SVGElementTagNameMap[K] {
    const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
    return el;
  }
}
