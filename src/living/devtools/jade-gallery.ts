/**
 * 玉料图鉴：13 个切石分支 × 各加工阶段，全部来自同一套参数化模型。
 * 地址：`living.html?jade`（可选 `&from=0&count=5` 分页、`&seed=3` 换一批石头、`&zoom=4`）。
 */
import { RECIPES, RESULTS, RESULT_IDS, TIER_VALUE, type ResultId } from "../jade/catalog";
import { JadePainter } from "../jade/jade-painter";
import { createStone } from "../jade/material";
import { JadePiece } from "../jade/piece";
import { DEFAULT_INK } from "../render/character-painter";

const COLS = ["原石", "背面·打灯", "擦窗", "切开", "成品", "成品 2"] as const;
const CELL = { w: 50, h: 40 };
const LABEL_W = 30;

export function mountJadeGallery(host: HTMLElement): void {
  const params = new URLSearchParams(location.search);
  const from = Number(params.get("from") ?? "0");
  const count = Number(params.get("count") ?? String(RESULT_IDS.length));
  const seed = Number(params.get("seed") ?? "1");
  const only = params.get("only") as ResultId | null;
  const ids = only && only in RESULTS ? [only] : RESULT_IDS.slice(from, from + count);
  const zoom = Number(params.get("zoom") ?? "0");
  // `&cols=3-5`：只看某几列（放大检查细节时用）。
  const [c0, c1] = (params.get("cols") ?? `0-${COLS.length - 1}`).split("-").map(Number);
  const shown = (col: number): boolean => col >= c0 && col <= c1;
  const colX = (col: number): number => LABEL_W + (col - c0) * CELL.w;
  const worldW = LABEL_W + (c1 - c0 + 1) * CELL.w;
  const worldH = 8 + ids.length * CELL.h;
  const scale = zoom > 0 ? zoom : Math.min(4, (window.innerWidth - 16) / worldW, (window.innerHeight - 8) / worldH);
  const dpr = window.devicePixelRatio || 1;
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(worldW * scale * dpr);
  canvas.height = Math.round(worldH * scale * dpr);
  canvas.style.width = `${worldW * scale}px`;
  canvas.style.height = `${worldH * scale}px`;
  canvas.style.background = "#fbfaf6";
  host.appendChild(canvas);
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const painter = new JadePainter(() => ({ ...DEFAULT_INK, boil: 0 }));
  ctx.setTransform(scale * dpr, 0, 0, scale * dpr, 0, 0);
  ctx.font = "3px sans-serif";
  ctx.fillStyle = "#555";
  COLS.forEach((c, i) => {
    if (shown(i)) ctx.fillText(c, colX(i) + 2, 5);
  });

  ids.forEach((id, row) => {
    const def = RESULTS[id];
    const stone = createStone(seed * 7919 + row * 104729 + TIER_VALUE[def.tier], id);
    const y0 = 8 + row * CELL.h;
    const base = (col: number): { x: number; y: number } => ({ x: colX(col) + CELL.w / 2, y: y0 + CELL.h - 7 });
    // 不显示的列画到画布外（逻辑照常跑，保证各列用同一块料）。
    const draw = (col: number, piece: JadePiece): void => {
      if (shown(col)) painter.draw(ctx, piece, 0);
    };
    ctx.fillStyle = "#222";
    ctx.font = "3.2px sans-serif";
    ctx.fillText(def.name, 1, y0 + 12);
    ctx.font = "2.6px sans-serif";
    ctx.fillStyle = "#777";
    ctx.fillText(`${def.tier} · ${def.skin.name}`, 1, y0 + 16);
    ctx.fillText(id, 1, y0 + 20);

    // 原石。
    const raw = JadePiece.raw(stone, base(0));
    draw(0, raw);

    // 背面 + 打灯。
    const back = JadePiece.raw(stone, base(1));
    back.back = true;
    back.glow.reset(1);
    draw(1, back);

    // 擦窗：浅窗 + 深窗，喷了水。
    const win = JadePiece.raw(stone, base(2));
    const { width: w, height: h } = stone.shape;
    win.addWindow({ x: w * 0.12, y: -h * 0.62 }, Math.min(w, h) * 0.26, 3).open = 1;
    const deep = win.addWindow({ x: -w * 0.24, y: -h * 0.36 }, Math.min(w, h) * 0.2, 7);
    deep.open = 1;
    deep.depth = 0.3;
    win.wet.reset(0.8);
    draw(2, win);

    // 切开：两半转正露出切面（互为镜像）。
    const whole = JadePiece.raw(stone, base(3));
    const [left, right] = whole.split({ x: 0.6, y: -h / 2 }, { x: -1, y: 0.06 });
    left.teleport({ x: base(3).x - 15, y: base(3).y });
    right.teleport({ x: base(3).x + 15, y: base(3).y });
    left.turn.reset(1);
    right.turn.reset(1);
    draw(3, left);
    draw(3, right);

    // 成品。
    def.recipes.slice(0, 2).forEach((rid, k) => {
      const recipe = RECIPES[rid];
      const at = base(4 + k);
      if (!shown(4 + k)) return;
      if (!recipe.product) {
        // 废料：只剩碎屑。
        for (let i = 0; i < 5; i += 1) {
          const chip = JadePiece.chip(stone, { x: at.x - 10 + i * 5, y: at.y - (i % 2) * 3 }, 2.2 + (i % 3) * 0.6, i + 1);
          painter.draw(ctx, chip, 0);
        }
        ctx.fillStyle = "#777";
        ctx.fillText(recipe.name, at.x - 12, at.y + 5);
        return;
      }
      const product = left.carveProduct(recipe.product);
      product.teleport(at);
      const P = product.product!;
      P.frosted = 0;
      P.carve = 1;
      P.drilled = 1;
      P.cord = 1;
      P.setting = 1;
      P.stand = 1;
      product.polish = 1;
      painter.draw(ctx, product, 0);
      ctx.fillStyle = "#777";
      ctx.fillText(recipe.name, at.x - 12, at.y + 5);
    });
  });
}
