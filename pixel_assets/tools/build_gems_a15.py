# -*- coding: utf-8 -*-
"""
Phase A1.5 Step 3: 玉石 / 原石 / 玉石制品完整扩充与精修生成器
输出目录：
- pixel_assets/gems/rough_stones/       (22 件: 未切/开窗/半切/全开切面/手持/边角碎料)
- pixel_assets/gems/processed_stones/   (11 件: 单面切/多面切/抛光半成品/高冰/白雾/翠绿展示石)
- pixel_assets/gems/finished_products/  (16 件: 圆扁手镯/平安扣/玉牌/水滴/玉叶/福豆/蛋面/手串/戒指/瑞兽/翠玉白菜/底座展示件)
- pixel_assets/gems/previews/           (5 张总览与演变对照展板，含原大 1x 与 4x 放大)

严格遵守：
- 无抗锯齿、硬透明像素 (alpha ∈ {0, 255})
- 左上角 45 度统一主光源 + 翡翠半透次表面折射质感 + 粗细清晰造型不糊边
- 每种宝石均有独立几何剪影与内部结构特征，严禁同胚懒惰换色
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PIXEL_ROOT = Path(r"c:\Users\ASUS\Desktop\flork\pixel_assets")
GEMS_ROOT = PIXEL_ROOT / "gems"
DIR_ROUGH = GEMS_ROOT / "rough_stones"
DIR_PROC = GEMS_ROOT / "processed_stones"
DIR_PROD = GEMS_ROOT / "finished_products"
DIR_PREV = GEMS_ROOT / "previews"

RGBA = Tuple[int, int, int, int]

# -------------------- 核心调色板 --------------------
C_OUTLINE = (24, 24, 27, 255)      # #18181B 深炭黑
C_STONE_OUT = (39, 39, 42, 255)    # #27272A 石壳外框
C_STONE_HI = (168, 168, 178, 255)  # 灰石亮面
C_STONE_MID = (115, 118, 128, 255) # 灰石中调
C_STONE_DK = (82, 84, 94, 255)     # 灰石暗面
C_STONE_DP = (58, 60, 68, 255)     # 灰石深缝

# 暖沙皮 / 黑乌砂 / 苔皮变体
C_SAND_HI = (196, 178, 148, 255)
C_SAND_MID = (156, 138, 110, 255)
C_SAND_DK = (114, 98, 76, 255)
C_SAND_DP = (78, 66, 52, 255)

C_BLACKSKIN_HI = (94, 102, 112, 255)
C_BLACKSKIN_MID = (64, 70, 80, 255)
C_BLACKSKIN_DK = (44, 48, 56, 255)
C_BLACKSKIN_DP = (28, 30, 36, 255)

C_MOSS_HI = (132, 152, 128, 255)
C_MOSS_MID = (94, 112, 92, 255)
C_MOSS_DK = (66, 80, 66, 255)

# 翡翠材质谱系（严格分层高光 -> 亮 -> 鲜阳/正中 -> 胶感深 -> 精选轮廓）
JADE_IMPERIAL = {
    "spec": (240, 253, 244, 255), # #F0FDF4
    "hi":   (134, 239, 172, 255), # #86EFAC
    "mid":  (34, 197, 94, 255),   # #22C55E
    "deep": (21, 128, 61, 255),   # #15803D
    "dark": (14, 92, 46, 255),
    "out":  (6, 78, 59, 255),     # #064E3B
    "glow": (187, 247, 208, 255), # 半透内折射池
}
JADE_LIGHT = {
    "spec": (244, 255, 249, 255),
    "hi":   (187, 247, 208, 255),
    "mid":  (110, 231, 183, 255),
    "deep": (52, 211, 153, 255),
    "dark": (16, 158, 110, 255),
    "out":  (15, 96, 70, 255),
    "glow": (220, 252, 231, 255),
}
JADE_DEEP = {
    "spec": (209, 250, 229, 255),
    "hi":   (52, 211, 153, 255),
    "mid":  (16, 152, 92, 255),
    "deep": (10, 108, 62, 255),
    "dark": (6, 74, 42, 255),
    "out":  (4, 47, 30, 255),
    "glow": (110, 231, 183, 255),
}
JADE_ICY = {
    "spec": (255, 255, 255, 255),
    "hi":   (240, 249, 255, 255),
    "mid":  (204, 235, 248, 255),
    "deep": (147, 197, 226, 255),
    "dark": (100, 154, 188, 255),
    "out":  (58, 92, 118, 255),
    "glow": (224, 248, 255, 255),
}
JADE_MIST = {
    "spec": (255, 255, 255, 255),
    "hi":   (228, 246, 238, 255),
    "mid":  (162, 222, 192, 255),
    "deep": (58, 174, 118, 255),
    "dark": (22, 116, 70, 255),
    "out":  (14, 78, 52, 255),
    "glow": (240, 253, 248, 255),
}
JADE_YELLOW = {
    "spec": (254, 249, 195, 255),
    "hi":   (253, 224, 71, 255),
    "mid":  (245, 158, 11, 255),
    "deep": (217, 119, 6, 255),
    "dark": (161, 82, 8, 255),
    "out":  (92, 48, 10, 255),
    "glow": (254, 240, 138, 255),
}
JADE_LAVENDER = {
    "spec": (250, 245, 255, 255),
    "hi":   (233, 213, 255, 255),
    "mid":  (192, 132, 252, 255),
    "deep": (147, 51, 234, 255),
    "dark": (107, 33, 168, 255),
    "out":  (68, 22, 110, 255),
    "glow": (243, 232, 255, 255),
}

C_DUD_HI = (148, 152, 158, 255)
C_DUD_MID = (112, 116, 122, 255)
C_DUD_DK = (82, 86, 92, 255)

C_GOLD_HI = (254, 240, 138, 255)
C_GOLD_MID = (245, 158, 11, 255)
C_GOLD_DK = (180, 83, 9, 255)
C_GOLD_OUT = (92, 45, 8, 255)

C_CORD_HI = (248, 113, 113, 255)
C_CORD_MID = (220, 38, 38, 255)
C_CORD_DK = (153, 27, 27, 255)

C_WOOD_HI = (146, 86, 52, 255)
C_WOOD_MID = (106, 58, 36, 255)
C_WOOD_DK = (72, 36, 22, 255)
C_WOOD_OUT = (38, 20, 14, 255)


def load_ui_font(size: int, bold: bool = False):
    cands = [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"] if bold else [r"C:\Windows\Fonts\msyh.ttc"]
    for fp in cands:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


# -------------------- 通用离散像素工具 --------------------

def new_canvas(w: int, h: int) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def save_arr(arr: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # 强检硬 Alpha，零灰边
    alpha = arr[:, :, 3]
    arr[alpha < 128] = (0, 0, 0, 0)
    arr[alpha >= 128, 3] = 255
    Image.fromarray(arr, "RGBA").save(path)


def morph_erode4(m: np.ndarray) -> np.ndarray:
    p = np.pad(m, 1, constant_values=False)
    return p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]


def morph_dilate4(m: np.ndarray) -> np.ndarray:
    p = np.pad(m, 1, constant_values=False)
    return p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


def polygon_mask(w: int, h: int, pts: List[Tuple[float, float]]) -> np.ndarray:
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in pts], fill=255)
    return np.array(im) > 127


def ellipse_mask(w: int, h: int, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w]
    return ((xx - cx) / max(0.5, rx)) ** 2 + ((yy - cy) / max(0.5, ry)) ** 2 <= 1.0


def apply_selective_outline(arr: np.ndarray, mask: np.ndarray, out_top_left: RGBA, out_bot_right: RGBA) -> None:
    """选择性描边：左上外框稍微柔和、右下外框最深，增加宝石通透质感。"""
    rim = mask & (~morph_erode4(mask))
    ys, xs = np.where(mask)
    if len(ys) == 0:
        return
    cx, cy = float(xs.mean()), float(ys.mean())
    for y, x in zip(*np.where(rim)):
        diag = (x - cx) * 0.7 + (y - cy)
        arr[y, x] = out_top_left if diag < -1.0 else out_bot_right


def shade_rough_rock(
    arr: np.ndarray,
    mask: np.ndarray,
    palette: Tuple[RGBA, RGBA, RGBA, RGBA, RGBA],
    crack_lines: Optional[List[Tuple[int, int, int, int]]] = None,
    seed: int = 1,
) -> None:
    """绘制真实毛石肌理：块面明暗划分 + 风化皮壳纹理 + 裂纹 + 1px 岩石外框。"""
    hi, mid, dk, dp, out = palette
    inner = morph_erode4(mask)
    rim = mask & (~inner)
    ys, xs = np.where(inner)
    if len(ys) == 0:
        return
    x0, x1 = float(xs.min()), float(xs.max())
    y0, y1 = float(ys.min()), float(ys.max())
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    span = max(4.0, math.hypot(x1 - x0, y1 - y0))

    for y, x in zip(ys, xs):
        # 45° 左上光源平面划分 + 确定性微小肌理噪点
        nx = (x - cx) / (span * 0.5)
        ny = (y - cy) / (span * 0.5)
        h_hash = ((x * 73 + y * 139 + seed * 37) % 19)
        light = -(nx * 0.65 + ny * 0.75) + (h_hash - 9) * 0.028
        if light > 0.34:
            arr[y, x] = hi
        elif light > -0.04:
            arr[y, x] = mid
        elif light > -0.44:
            arr[y, x] = dk
        else:
            arr[y, x] = dp

    # 风化裂纹（深缝 + 亮侧伴随棱脊，造出立体岩面！）
    if crack_lines:
        h_a, w_a = arr.shape[:2]
        tmp = Image.new("RGBA", (w_a, h_a), (0, 0, 0, 0))
        dr = ImageDraw.Draw(tmp)
        for ax, ay, bx, by in crack_lines:
            dr.line([(ax, ay - 1), (bx, by - 1)], fill=hi, width=1)
            dr.line([(ax, ay), (bx, by)], fill=dp, width=1)
        t_arr = np.array(tmp)
        cr_m = (t_arr[:, :, 3] > 0) & inner
        arr[cr_m] = t_arr[cr_m]

    arr[rim] = out


def shade_jade_fill(
    arr: np.ndarray,
    mask: np.ndarray,
    pal: Dict[str, RGBA],
    draw_rim: bool = True,
    floating_flowers: int = 0,
    mist_halo: bool = False,
    seed: int = 7,
) -> None:
    """绘制真正通透有次表面散射 (SSS) 与反光弧的翡翠质地。"""
    inner = morph_erode4(mask) if draw_rim else mask
    rim = mask & (~inner) if draw_rim else np.zeros_like(mask)
    ys, xs = np.where(inner)
    if len(ys) == 0:
        return
    cx, cy = float(xs.mean()), float(ys.mean())
    x0, x1 = float(xs.min()), float(xs.max())
    y0, y1 = float(ys.min()), float(ys.max())
    rx = max(2.0, 0.5 * (x1 - x0))
    ry = max(2.0, 0.5 * (y1 - y0))

    e1 = morph_erode4(mask)
    e2 = morph_erode4(e1)
    e3 = morph_erode4(e2)

    for y, x in zip(ys, xs):
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        # 左上直接高光，右下深部形成内折射反光池（次表面透亮）
        sss = (nx + 0.25) ** 2 + (ny - 0.32) ** 2
        if nx < -0.25 and ny < -0.20 and (nx + 0.48) ** 2 + (ny + 0.45) ** 2 < 0.16:
            col = pal["hi"]
        elif mist_halo and ((not e2[y, x] and ((x * 37 + y * 53 + seed) % 5 != 0)) or (not e3[y, x] and ((x + y + seed) % 3 == 0))):
            # 自然棉絮白雾过渡圈（外圈柔和渐变掺入薄白雾，避免死板等宽白边）
            col = pal["hi"] if not e2[y, x] else pal["mid"]
        elif sss < 0.26:
            col = pal["glow"]
        elif nx + ny < -0.15:
            col = pal["mid"]
        elif nx + ny < 0.55:
            col = pal["deep"]
        else:
            col = pal["dark"]
        arr[y, x] = col

    # 飘花纹理（冰透底中的点状绿花纹）
    if floating_flowers > 0:
        for i in range(floating_flowers):
            fx = int(round(cx + math.cos(i * 2.3 + seed) * rx * 0.48))
            fy = int(round(cy + math.sin(i * 1.9 + seed) * ry * 0.44))
            for dy in (0, 1):
                for dx in (0, 1):
                    px, py = fx + dx, fy + dy
                    if 0 <= py < arr.shape[0] and 0 <= px < arr.shape[1] and inner[py, px]:
                        arr[py, px] = JADE_IMPERIAL["deep"] if (dx + dy) % 2 == 0 else JADE_IMPERIAL["mid"]

    # 锐利左上高光点
    sp_x = int(round(cx - rx * 0.45))
    sp_y = int(round(cy - ry * 0.45))
    for dx, dy in [(0, 0), (1, 0), (0, 1)]:
        px, py = sp_x + dx, sp_y + dy
        if 0 <= py < arr.shape[0] and 0 <= px < arr.shape[1] and inner[py, px]:
            arr[py, px] = pal["spec"]

    if draw_rim:
        apply_selective_outline(arr, mask, pal["deep"], pal["out"])


# -------------------- 1. 扩充原石 (rough_stones: 22 件) --------------------

def make_stone_poly(kind: str, w: int, h: int, ox: int = 0, oy: int = 0) -> List[Tuple[float, float]]:
    if kind == "small":
        base = [(8, 4), (15, 3), (20, 8), (19, 14), (12, 16), (5, 14), (4, 8)]
    elif kind == "medium":
        base = [(13, 5), (24, 6), (31, 13), (32, 22), (27, 27), (8, 27), (4, 21), (5, 13), (9, 8)]
    elif kind == "round":
        base = [(12, 4), (24, 4), (30, 9), (32, 17), (29, 25), (21, 28), (12, 28), (6, 23), (4, 15), (7, 8)]
    elif kind == "flat":
        base = [(10, 6), (32, 5), (39, 11), (40, 18), (34, 21), (9, 21), (4, 16), (5, 10)]
    elif kind == "angular":
        base = [(16, 3), (25, 6), (34, 15), (31, 27), (22, 30), (8, 28), (4, 18), (9, 9)]
    elif kind == "hold":
        base = [(11, 4), (21, 4), (27, 10), (27, 20), (22, 24), (10, 24), (5, 18), (6, 9)]
    else:
        raise ValueError(kind)
    return [(x + ox, y + oy) for x, y in base]


def draw_window_in_rock(
    arr: np.ndarray,
    rock_mask: np.ndarray,
    win_pts_or_ell: Tuple,
    pal: Dict[str, RGBA],
    crack_rim: RGBA = C_STONE_OUT,
) -> None:
    """先抠凹槽外沿，再填次表面碧玉，立体嵌入原石切窗。"""
    h, w = arr.shape[:2]
    if len(win_pts_or_ell) == 4:
        cx, cy, rx, ry = win_pts_or_ell
        wm = ellipse_mask(w, h, cx, cy, rx, ry)
    else:
        wm = polygon_mask(w, h, win_pts_or_ell)
    wm = wm & morph_erode4(rock_mask)
    cavity = morph_dilate4(wm) & (~wm) & rock_mask
    shade_jade_fill(arr, wm, pal, draw_rim=False)
    arr[cavity] = crack_rim


def generate_rough_stones() -> List[Tuple[str, str, str]]:
    records = []
    SAND_PAL = (C_SAND_HI, C_SAND_MID, C_SAND_DK, C_SAND_DP, C_STONE_OUT)
    GRAY_PAL = (C_STONE_HI, C_STONE_MID, C_STONE_DK, C_STONE_DP, C_STONE_OUT)
    BLACK_PAL = (C_BLACKSKIN_HI, C_BLACKSKIN_MID, C_BLACKSKIN_DK, C_BLACKSKIN_DP, C_OUTLINE)
    MOSS_PAL = (C_MOSS_HI, C_MOSS_MID, C_MOSS_DK, C_STONE_DP, C_STONE_OUT)

    # --- A. 未切原石 (5件) ---
    whole_specs = [
        ("raw_small_pebble.png", "手心小卵石原石", 24, 20, "small", SAND_PAL, [(9, 9, 15, 11), (12, 11, 13, 15)], 11),
        ("raw_medium_block.png", "经典中号灰皮毛石", 36, 32, "medium", GRAY_PAL, [(14, 7, 19, 16), (19, 16, 29, 18), (19, 16, 16, 26)], 21),
        ("raw_round_egg.png", "水石圆卵状苔皮原石", 36, 32, "round", MOSS_PAL, [(10, 12, 23, 14), (20, 14, 26, 21)], 31),
        ("raw_flat_elongated.png", "老坑扁长板料毛石", 44, 26, "flat", SAND_PAL, [(8, 13, 35, 13), (20, 7, 23, 13)], 41),
        ("raw_angular_crest.png", "棱角黑乌砂山料原石", 38, 34, "angular", BLACK_PAL, [(16, 4, 20, 18), (20, 18, 32, 16), (20, 18, 12, 26)], 51),
    ]
    for fn, desc, w, h, kind, pal, cracks, sd in whole_specs:
        arr = new_canvas(w, h)
        m = polygon_mask(w, h, make_stone_poly(kind, w, h))
        shade_rough_rock(arr, m, pal, cracks, seed=sd)
        save_arr(arr, DIR_ROUGH / fn)
        records.append(("whole", fn, desc))

    # --- B. 开窗原石 (4件) ---
    win_specs = [
        ("win_small_peek.png", "小口擦窗露翠", 36, 32, "medium", GRAY_PAL, [(14, 7, 17, 14)], [((20, 18, 4.2, 3.8), JADE_IMPERIAL)]),
        ("win_big_imperial.png", "腹部大开窗帝王绿", 36, 32, "medium", GRAY_PAL, [(12, 7, 14, 15)], [((21, 17, 7.6, 6.2), JADE_IMPERIAL)]),
        ("win_side_slab.png", "扁石侧面顺窗晴水绿", 44, 26, "flat", SAND_PAL, [(9, 12, 16, 12)], [((24, 13, 10.5, 4.5), JADE_LIGHT)]),
        ("win_multi_eyes.png", "棱角多点开窗赌料", 38, 34, "angular", BLACK_PAL, [(16, 4, 18, 15)], [((13, 15, 4.2, 3.8), JADE_MIST), ((25, 19, 5.2, 4.5), JADE_IMPERIAL), ((17, 25, 3.8, 2.8), JADE_DEEP)]),
    ]
    for fn, desc, w, h, kind, pal, cracks, wins in win_specs:
        arr = new_canvas(w, h)
        m = polygon_mask(w, h, make_stone_poly(kind, w, h))
        shade_rough_rock(arr, m, pal, cracks, seed=66)
        for geo, jpal in wins:
            draw_window_in_rock(arr, m, geo, jpal)
        save_arr(arr, DIR_ROUGH / fn)
        records.append(("windowed", fn, desc))

    # --- C. 切半原石 (4件: 开半刀 / V口半掀见翠 / 冰白半切 / 切垮灰芯) ---
    # 1. 开半刀 (深切缝渗微光)
    arr = new_canvas(38, 34)
    m = polygon_mask(38, 34, make_stone_poly("angular", 38, 34))
    shade_rough_rock(arr, m, BLACK_PAL, [(10, 14, 16, 20)], seed=71)
    for step in range(4, 21):
        arr[step, 18] = C_OUTLINE
        arr[step, 19] = JADE_IMPERIAL["mid"] if 8 <= step <= 18 else C_STONE_DK
        arr[step, 20] = C_OUTLINE
    save_arr(arr, DIR_ROUGH / "cut_half_wedge_dark.png")
    records.append(("half_cut", "cut_half_wedge_dark.png", "半切深锯缝微渗绿光"))

    # 2. 半掀V口帝王绿 / 3. 半切冰种白雾 / 4. 半切垮料灰心
    def draw_hinged_half(fn: str, desc: str, rock_pal, inner_pal: Optional[Dict[str, RGBA]], mist: bool = False, dud: bool = False):
        a = new_canvas(40, 32)
        left_pts = [(11, 5), (19, 5), (17, 17), (18, 27), (8, 27), (4, 21), (5, 12)]
        right_pts = [(22, 6), (29, 7), (35, 14), (35, 22), (30, 27), (20, 27), (20, 15)]
        ml = polygon_mask(40, 32, left_pts)
        mr = polygon_mask(40, 32, right_pts)
        shade_rough_rock(a, ml, rock_pal, [(8, 14, 15, 16)], seed=80)
        shade_rough_rock(a, mr, rock_pal, [(26, 12, 33, 18)], seed=82)
        # 在两片中间绘制半张开的切面芯
        wedge = polygon_mask(40, 32, [(17, 7), (25, 8), (27, 23), (17, 23)])
        if dud:
            shade_rough_rock(a, wedge, (C_DUD_HI, C_DUD_MID, C_DUD_DK, C_STONE_DP, C_STONE_OUT), [(19, 12, 24, 19)], seed=88)
        else:
            assert inner_pal is not None
            shade_jade_fill(a, wedge, inner_pal, draw_rim=True, mist_halo=mist)
        save_arr(a, DIR_ROUGH / fn)
        records.append(("half_cut", fn, desc))

    draw_hinged_half("cut_half_hinged_green.png", "半切V口展开见正阳绿", GRAY_PAL, JADE_IMPERIAL)
    draw_hinged_half("cut_half_icy_white.png", "半切冰种白雾玉芯", MOSS_PAL, JADE_ICY, mist=True)
    draw_hinged_half("cut_half_moss_broke.png", "半切失败干灰石心", BLACK_PAL, None, dud=True)

    # --- D. 完全切开原石 (5件: 两半对开3种 + 正视切面 + 手持尺寸) ---
    def draw_split_pair(fn: str, desc: str, rock_pal, j_pal: Optional[Dict[str, RGBA]], dud: bool = False, mist: bool = False):
        a = new_canvas(48, 32)
        # 左半块 (倾斜切面朝右)
        l_outer = polygon_mask(48, 32, [(7, 6), (17, 5), (21, 14), (19, 25), (8, 26), (3, 19), (4, 11)])
        shade_rough_rock(a, l_outer, rock_pal, [(6, 12, 11, 17)], seed=91)
        l_cut = polygon_mask(48, 32, [(11, 8), (19, 8), (21, 15), (18, 23), (11, 22), (9, 15)])
        # 右半块 (镜像切面朝左)
        r_outer = polygon_mask(48, 32, [(27, 6), (38, 6), (44, 13), (43, 23), (36, 27), (26, 25), (25, 14)])
        shade_rough_rock(a, r_outer, rock_pal, [(35, 11, 41, 17)], seed=93)
        r_cut = polygon_mask(48, 32, [(26, 9), (35, 9), (37, 16), (34, 24), (27, 23), (25, 16)])

        for cm in (l_cut, r_cut):
            if dud:
                shade_rough_rock(a, cm, (C_DUD_HI, C_DUD_MID, C_DUD_DK, C_STONE_DP, C_STONE_OUT), [(14, 13, 18, 17)], seed=99)
            else:
                assert j_pal is not None
                shade_jade_fill(a, cm, j_pal, draw_rim=True, mist_halo=mist)
        save_arr(a, DIR_ROUGH / fn)
        records.append(("split", fn, desc))

    draw_split_pair("split_pair_imperial_green.png", "完整对半切开帝王绿原石", GRAY_PAL, JADE_IMPERIAL)
    draw_split_pair("split_pair_light_spring.png", "水石对半切开晴水带白雾", MOSS_PAL, JADE_MIST, mist=True)
    draw_split_pair("split_pair_dud_gray.png", "完整对半切垮干石芯", BLACK_PAL, None, dud=True)

    # 切面正视大块 (桌面/近景展示用)
    a = new_canvas(36, 34)
    back = polygon_mask(36, 34, [(10, 4), (24, 4), (31, 11), (31, 25), (24, 30), (9, 29), (4, 21), (5, 10)])
    shade_rough_rock(a, back, GRAY_PAL, [(5, 13, 9, 19)], seed=103)
    face = polygon_mask(36, 34, [(12, 7), (24, 7), (29, 14), (28, 24), (21, 27), (10, 25), (8, 16)])
    shade_jade_fill(a, face, JADE_IMPERIAL, draw_rim=True, mist_halo=True)
    save_arr(a, DIR_ROUGH / "split_face_showpiece.png")
    records.append(("split", "split_face_showpiece.png", "正面切开大面积翠芯原石"))

    # Flork 手持展示半块
    a = new_canvas(32, 28)
    hm = polygon_mask(32, 28, make_stone_poly("hold", 32, 28))
    shade_rough_rock(a, hm, BLACK_PAL, [(7, 13, 12, 18)], seed=107)
    hface = ellipse_mask(32, 28, 17.5, 14.5, 7.8, 6.8) & morph_erode4(hm)
    shade_jade_fill(a, hface, JADE_IMPERIAL, draw_rim=True)
    save_arr(a, DIR_ROUGH / "split_holdable_half.png")
    records.append(("split", "split_holdable_half.png", "适配Flork双臂托持半切翡翠"))

    # --- E. 碎石边角料 (4件) ---
    # 1. 废石壳碎块
    a = new_canvas(28, 20)
    for pts, sd in [([(3, 10), (9, 5), (13, 10), (10, 16), (4, 15)], 111), ([(15, 7), (22, 4), (25, 10), (22, 16), (14, 14)], 112)]:
        shade_rough_rock(a, polygon_mask(28, 20, pts), GRAY_PAL, None, seed=sd)
    save_arr(a, DIR_ROUGH / "scrap_crust_chips.png")
    records.append(("scraps", "scrap_crust_chips.png", "风化石壳敲落碎块"))

    # 2. 切边盖子片 (石壳为主、内侧带少许绿边)
    a = new_canvas(32, 22)
    cap1 = polygon_mask(32, 22, [(4, 8), (14, 5), (16, 12), (11, 18), (4, 15)])
    shade_rough_rock(a, cap1, SAND_PAL, None, seed=115)
    ed1 = polygon_mask(32, 22, [(11, 8), (15, 9), (14, 13), (10, 13)])
    shade_jade_fill(a, ed1, JADE_LIGHT, draw_rim=False)
    cap2 = polygon_mask(32, 22, [(18, 9), (26, 6), (29, 13), (24, 18), (17, 15)])
    shade_rough_rock(a, cap2, SAND_PAL, None, seed=117)
    save_arr(a, DIR_ROUGH / "scrap_trim_slices.png")
    records.append(("scraps", "scrap_trim_slices.png", "切石剩料盖子片"))

    # 3. 翡翠小碎料（可做戒面/小珠的高绿边角料）
    a = new_canvas(28, 22)
    for pts, pal in [
        ([(4, 9), (10, 5), (14, 10), (10, 15), (5, 13)], JADE_IMPERIAL),
        ([(16, 6), (23, 8), (24, 15), (17, 17), (14, 12)], JADE_LIGHT),
        ([(9, 15), (15, 14), (16, 19), (10, 19)], JADE_DEEP),
    ]:
        shade_jade_fill(a, polygon_mask(28, 22, pts), pal, draw_rim=True)
    save_arr(a, DIR_ROUGH / "scrap_jade_splinters.png")
    records.append(("scraps", "scrap_jade_splinters.png", "高绿翡翠边角碎料"))

    # 4. 切石台面混合碎屑
    a = new_canvas(36, 20)
    chips = [
        (5, 11, 3, C_STONE_MID), (9, 14, 2, C_STONE_HI), (13, 9, 2, JADE_IMPERIAL["mid"]),
        (17, 13, 3, C_SAND_MID), (23, 10, 2, C_STONE_DK), (27, 14, 2, JADE_LIGHT["hi"]),
        (31, 11, 3, C_STONE_MID), (20, 16, 1, C_STONE_HI), (11, 16, 1, JADE_IMPERIAL["hi"]),
    ]
    for cx, cy, rr, col in chips:
        cm = ellipse_mask(36, 20, cx, cy, rr + 0.5, max(1.2, rr * 0.7))
        a[morph_dilate4(cm) & (~cm)] = C_STONE_OUT
        a[cm] = col
    save_arr(a, DIR_ROUGH / "scrap_table_debris.png")
    records.append(("scraps", "scrap_table_debris.png", "切石桌碎石绿渣混合碎屑"))

    return records


# -------------------- 2. 扩充切石与抛光玉料 (processed_stones: 11 件) --------------------

def generate_processed_stones() -> List[Tuple[str, str, str]]:
    records = []

    # 1. 单面切开方块料（保留三面石皮 + 顶斜切翡翠面）
    a = new_canvas(34, 30)
    crust = polygon_mask(34, 30, [(5, 9), (16, 4), (28, 7), (30, 19), (22, 26), (7, 25), (4, 17)])
    shade_rough_rock(a, crust, (C_SAND_HI, C_SAND_MID, C_SAND_DK, C_SAND_DP, C_STONE_OUT), None, seed=201)
    cut_top = polygon_mask(34, 30, [(7, 10), (17, 5), (27, 8), (20, 18), (8, 17)])
    shade_jade_fill(a, cut_top, JADE_IMPERIAL, draw_rim=True)
    save_arr(a, DIR_PROC / "proc_cut_single_slab.png")
    records.append(("切块玉料", "proc_cut_single_slab.png", "单面平切露出明料斜坡面"))

    # 2. 多面切工厚实四方板料（明料切角）
    a = new_canvas(36, 32)
    outer = polygon_mask(36, 32, [(8, 6), (25, 6), (30, 12), (29, 23), (23, 27), (8, 26), (5, 18), (6, 10)])
    top_f = polygon_mask(36, 32, [(9, 7), (24, 7), (28, 12), (20, 17), (7, 15)])
    side_l = polygon_mask(36, 32, [(7, 15), (20, 17), (20, 26), (9, 25), (6, 18)])
    side_r = polygon_mask(36, 32, [(20, 17), (28, 12), (28, 22), (20, 26)])
    a[outer] = JADE_DEEP["out"]
    shade_jade_fill(a, top_f, JADE_LIGHT, draw_rim=False)
    shade_jade_fill(a, side_l, JADE_IMPERIAL, draw_rim=False)
    shade_jade_fill(a, side_r, JADE_DEEP, draw_rim=False)
    hdr = Image.fromarray(a, "RGBA")
    ImageDraw.Draw(hdr).line([(8, 15), (20, 17), (27, 12)], fill=JADE_IMPERIAL["spec"], width=1)
    a = np.array(hdr)
    apply_selective_outline(a, outer, JADE_IMPERIAL["deep"], JADE_DEEP["out"])
    save_arr(a, DIR_PROC / "proc_cut_multifacet_block.png")
    records.append(("切块玉料", "proc_cut_multifacet_block.png", "多面明料切块方玉（三面光影棱分明）"))

    # 3. 抛光椭圆牌坯（半成品戒面/牌子胚）
    a = new_canvas(28, 32)
    ov = ellipse_mask(28, 32, 13.5, 15.5, 9.5, 11.5)
    shade_jade_fill(a, ov, JADE_IMPERIAL, draw_rim=True)
    save_arr(a, DIR_PROC / "proc_polished_oval_preform.png")
    records.append(("抛光半成品", "proc_polished_oval_preform.png", "厚实饱满半成品光身玉牌坯"))

    # 4. 抛光长方形靠枕条料（准备车手镯或平安扣料子）
    a = new_canvas(38, 24)
    bar = polygon_mask(38, 24, [(6, 7), (31, 7), (33, 12), (30, 18), (7, 18), (5, 12)])
    shade_jade_fill(a, bar, JADE_LIGHT, draw_rim=True, mist_halo=True)
    save_arr(a, DIR_PROC / "proc_polished_cushion_bar.png")
    records.append(("抛光半成品", "proc_polished_cushion_bar.png", "水头极佳晴水扁条半成品"))

    # 5. 高品质帝王绿六角棱柱展品
    a = new_canvas(32, 34)
    hex_m = polygon_mask(32, 34, [(15, 3), (24, 9), (24, 23), (16, 30), (7, 24), (7, 10)])
    top_p = polygon_mask(32, 34, [(15, 4), (23, 9), (16, 16), (8, 10)])
    left_p = polygon_mask(32, 34, [(8, 10), (16, 16), (16, 29), (8, 23)])
    right_p = polygon_mask(32, 34, [(16, 16), (23, 9), (23, 23), (16, 29)])
    a[hex_m] = JADE_IMPERIAL["out"]
    shade_jade_fill(a, top_p, JADE_IMPERIAL, draw_rim=False)
    shade_jade_fill(a, left_p, JADE_IMPERIAL, draw_rim=False)
    shade_jade_fill(a, right_p, JADE_DEEP, draw_rim=False)
    apply_selective_outline(a, hex_m, JADE_IMPERIAL["mid"], JADE_IMPERIAL["out"])
    im = Image.fromarray(a, "RGBA")
    ImageDraw.Draw(im).line([(16, 16), (16, 27)], fill=JADE_IMPERIAL["hi"], width=1)
    save_arr(np.array(im), DIR_PROC / "proc_showpiece_imperial_prism.png")
    records.append(("高货展示石", "proc_showpiece_imperial_prism.png", "高品质六面精抛帝王绿棱柱"))

    # 6. 高透冰白料
    a = new_canvas(30, 28)
    icy = polygon_mask(30, 28, [(9, 6), (21, 6), (24, 13), (21, 22), (9, 22), (6, 14)])
    shade_jade_fill(a, icy, JADE_ICY, draw_rim=True)
    save_arr(a, DIR_PROC / "proc_icy_clear_crystal.png")
    records.append(("冰透系列", "proc_icy_clear_crystal.png", "高冰透纯净无暇白冰切料"))

    # 7. 蓝水飘绿冰料
    a = new_canvas(30, 28)
    icy2 = polygon_mask(30, 28, [(8, 6), (21, 6), (24, 15), (19, 22), (9, 22), (6, 13)])
    shade_jade_fill(a, icy2, JADE_ICY, draw_rim=True, floating_flowers=6, seed=33)
    save_arr(a, DIR_PROC / "proc_icy_blue_flower.png")
    records.append(("冰透系列", "proc_icy_blue_flower.png", "高冰飘阳绿花切块"))

    # 8. 高饱和正绿宝玉块
    a = new_canvas(30, 26)
    ingot = polygon_mask(30, 26, [(7, 7), (22, 7), (25, 14), (21, 20), (7, 20), (5, 13)])
    shade_jade_fill(a, ingot, JADE_IMPERIAL, draw_rim=True)
    save_arr(a, DIR_PROC / "proc_vivid_emerald_ingot.png")
    records.append(("绿系细分", "proc_vivid_emerald_ingot.png", "满色高饱和正翠绿块"))

    # 9. 浅春绿小冰块
    a = new_canvas(26, 24)
    cube = polygon_mask(26, 24, [(6, 6), (18, 6), (21, 13), (18, 19), (6, 19), (4, 12)])
    shade_jade_fill(a, cube, JADE_LIGHT, draw_rim=True)
    save_arr(a, DIR_PROC / "proc_pastel_spring_cube.png")
    records.append(("绿系细分", "proc_pastel_spring_cube.png", "清爽浅豆绿/晴水冰块"))

    # 10. 深沉老坑绿块
    a = new_canvas(30, 28)
    deepm = polygon_mask(30, 28, [(9, 5), (21, 5), (25, 14), (21, 22), (8, 22), (5, 14)])
    shade_jade_fill(a, deepm, JADE_DEEP, draw_rim=True)
    save_arr(a, DIR_PROC / "proc_deep_oldmine_block.png")
    records.append(("绿系细分", "proc_deep_oldmine_block.png", "老坑油青深墨翠绿厚料"))

    # 11. 典型带白雾感切面厚料（外圈雪雾过渡内圈翠心）
    a = new_canvas(34, 30)
    mist_m = polygon_mask(34, 30, [(8, 5), (25, 5), (29, 13), (25, 24), (8, 25), (5, 15)])
    shade_jade_fill(a, mist_m, JADE_MIST, draw_rim=True, mist_halo=True)
    save_arr(a, DIR_PROC / "proc_white_mist_jade.png")
    records.append(("白雾过渡", "proc_white_mist_jade.png", "外裹白雾棉感内化浓绿展示石"))

    return records


# -------------------- 3. 扩充玉石成品 (finished_products: 16 件) --------------------

def draw_bangle(fn: str, desc: str, pal: Dict[str, RGBA], flat: bool = False, flower: int = 0, two_tone: bool = False) -> Tuple[str, str, str]:
    w, h = 34, 24
    a = new_canvas(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = 16.5, 11.5
    outer = ((xx - cx) / 13.5) ** 2 + ((yy - cy) / 8.5) ** 2 <= 1.0
    hole = ((xx - cx) / 8.0) ** 2 + ((yy - cy) / 4.2) ** 2 <= 1.0
    # 增加底壁厚度使之呈现真正 3D 立起斜视手镯而非平面甜甜圈
    wall = ((xx - cx) / 13.5) ** 2 + ((yy - (cy + (2.5 if flat else 1.8))) / 8.5) ** 2 <= 1.0
    body = (outer | (wall & (yy > cy))) & (~hole)

    shade_jade_fill(a, body, pal, draw_rim=False, floating_flowers=flower, seed=303)
    if two_tone:
        yellow_zone = body & (xx > cx + 4) & (yy < cy + 2)
        shade_jade_fill(a, yellow_zone, JADE_YELLOW, draw_rim=False)
    # 加强正面拱缘高光带
    spec_arc = body & (yy < cy - 3) & (xx < cx + 2) & (xx > cx - 8)
    for y, x in zip(*np.where(spec_arc)):
        if ((xx[y, x] - cx) / 11.0) ** 2 + ((yy[y, x] - cy) / 6.3) ** 2 <= 1.05:
            a[y, x] = pal["spec"] if (x < cx - 3) else pal["hi"]
    # 圈内侧暗壁
    inner_lip = morph_dilate4(hole) & body
    a[inner_lip] = pal["dark"]
    apply_selective_outline(a, body, pal["deep"], pal["out"])
    save_arr(a, DIR_PROD / fn)
    return ("手镯", fn, desc)


def generate_finished_products() -> List[Tuple[str, str, str]]:
    records = []

    # 1. 手镯 (4款)
    records.append(draw_bangle("prod_bangle_deep_round.png", "正宗深绿圆条福镯", JADE_DEEP, flat=False))
    records.append(draw_bangle("prod_bangle_light_flat.png", "宽边浅绿晴水扁条平安镯", JADE_LIGHT, flat=True))
    records.append(draw_bangle("prod_bangle_icy_clear.png", "高冰透底飘翠花手镯", JADE_ICY, flat=False, flower=7))
    records.append(draw_bangle("prod_bangle_two_tone.png", "春带黄翡双色巧雕镯", JADE_IMPERIAL, flat=True, two_tone=True))

    # 2. 吊坠/玉牌/平安扣 (5款)
    # 玉牌无事牌
    a = new_canvas(28, 36)
    plaque = polygon_mask(28, 36, [(7, 9), (20, 9), (21, 11), (21, 31), (19, 32), (8, 32), (6, 31), (6, 11)])
    shade_jade_fill(a, plaque, JADE_IMPERIAL, draw_rim=True)
    # 内雕凹边框 + 顶部黄金扣头和红挂绳
    in_b = polygon_mask(28, 36, [(9, 12), (18, 12), (18, 29), (9, 29)])
    rim_b = in_b & (~morph_erode4(in_b))
    a[rim_b] = JADE_IMPERIAL["glow"]
    im = Image.fromarray(a, "RGBA")
    dr = ImageDraw.Draw(im)
    dr.rectangle([12, 6, 15, 9], fill=C_GOLD_MID, outline=C_GOLD_OUT)
    dr.line([(13, 1), (13, 6)], fill=C_CORD_MID, width=2)
    save_arr(np.array(im), DIR_PROD / "prod_pendant_plaque.png")
    records.append(("玉牌吊坠", "prod_pendant_plaque.png", "金扣帝王绿平安无事玉牌"))

    # 平安扣
    a = new_canvas(28, 32)
    yy, xx = np.mgrid[0:32, 0:28]
    ring = (((xx - 13.5) / 8.5) ** 2 + ((yy - 18.5) / 8.5) ** 2 <= 1.0) & (((xx - 13.5) / 2.6) ** 2 + ((yy - 18.5) / 2.6) ** 2 > 1.0)
    shade_jade_fill(a, ring, JADE_LIGHT, draw_rim=True)
    im = Image.fromarray(a, "RGBA")
    dr = ImageDraw.Draw(im)
    dr.ellipse([11, 7, 16, 12], fill=C_CORD_MID, outline=C_STONE_OUT) # 红珠顶结
    dr.line([(13, 2), (13, 8)], fill=C_CORD_MID, width=2)
    dr.line([(13, 12), (13, 17)], fill=C_CORD_DK, width=1)
    save_arr(np.array(im), DIR_PROD / "prod_pendant_safety_buckle.png")
    records.append(("玉牌吊坠", "prod_pendant_safety_buckle.png", "红绳顶珠晴水平安扣"))

    # 水滴吊坠
    a = new_canvas(24, 34)
    drop = polygon_mask(24, 34, [(12, 10), (16, 17), (18, 24), (15, 29), (9, 29), (6, 24), (8, 17)])
    shade_jade_fill(a, drop, JADE_MIST, draw_rim=True)
    im = Image.fromarray(a, "RGBA")
    dr = ImageDraw.Draw(im)
    dr.polygon([(10, 8), (14, 8), (12, 12)], fill=C_GOLD_HI, outline=C_GOLD_OUT)
    dr.line([(12, 2), (12, 7)], fill=C_GOLD_MID, width=1)
    save_arr(np.array(im), DIR_PROD / "prod_pendant_waterdrop.png")
    records.append(("玉牌吊坠", "prod_pendant_waterdrop.png", "冰透飘绿金扣水滴吊坠"))

    # 金枝玉叶吊坠
    a = new_canvas(26, 34)
    leaf = polygon_mask(26, 34, [(13, 10), (19, 15), (17, 21), (19, 25), (12, 30), (6, 25), (8, 20), (6, 15)])
    shade_jade_fill(a, leaf, JADE_IMPERIAL, draw_rim=True)
    im = Image.fromarray(a, "RGBA")
    dr = ImageDraw.Draw(im)
    dr.line([(12, 11), (12, 27)], fill=JADE_IMPERIAL["glow"], width=1)
    dr.rectangle([11, 5, 13, 10], fill=C_GOLD_MID, outline=C_GOLD_OUT)
    save_arr(np.array(im), DIR_PROD / "prod_pendant_leaf.png")
    records.append(("玉牌吊坠", "prod_pendant_leaf.png", "雕脉金枝玉叶吊坠"))

    # 四季福豆吊坠
    a = new_canvas(24, 34)
    bean = (
        ellipse_mask(24, 34, 12.0, 13.0, 4.2, 4.2)
        | ellipse_mask(24, 34, 11.5, 19.5, 4.6, 4.6)
        | ellipse_mask(24, 34, 12.0, 26.0, 4.4, 4.4)
    )
    shade_jade_fill(a, bean, JADE_LIGHT, draw_rim=True)
    im = Image.fromarray(a, "RGBA")
    dr = ImageDraw.Draw(im)
    dr.rectangle([11, 4, 13, 9], fill=C_GOLD_MID, outline=C_GOLD_OUT)
    for py in (11, 18, 24):
        im.putpixel((10, py), JADE_LIGHT["spec"])
    save_arr(np.array(im), DIR_PROD / "prod_pendant_bean.png")
    records.append(("玉牌吊坠", "prod_pendant_bean.png", "三颗饱满水润四季福豆"))

    # 3. 蛋面/散珠/手串/戒指 (4款)
    # 大颗帝王绿蛋面
    a = new_canvas(26, 24)
    cab = ellipse_mask(26, 24, 12.5, 11.5, 8.8, 6.8)
    shade_jade_fill(a, cab, JADE_IMPERIAL, draw_rim=True)
    save_arr(a, DIR_PROD / "prod_cabochon_imperial.png")
    records.append(("戒面珠串", "prod_cabochon_imperial.png", "高鼓饱和正阳绿大蛋面"))

    # 多色散圆珠
    a = new_canvas(30, 26)
    beads = [(8, 9, 4.2, JADE_IMPERIAL), (18, 8, 4.2, JADE_ICY), (23, 17, 4.0, JADE_LIGHT), (12, 18, 4.3, JADE_LAVENDER)]
    for bx, by, br, bp in beads:
        bm = ellipse_mask(30, 26, bx, by, br, br)
        shade_jade_fill(a, bm, bp, draw_rim=True)
    save_arr(a, DIR_PROD / "prod_round_beads_set.png")
    records.append(("戒面珠串", "prod_round_beads_set.png", "多色精抛散圆珠套装"))

    # 紧密串联满绿配金珠手串
    a = new_canvas(34, 34)
    for k in range(12):
        ang = k * (2 * math.pi / 12.0) - math.pi / 2
        bx = 16.5 + math.cos(ang) * 10.2
        by = 16.5 + math.sin(ang) * 10.2
        bm = ellipse_mask(34, 34, bx, by, 3.6, 3.6)
        if k == 0:
            # 顶颗黄金路路通隔珠
            a[bm] = C_GOLD_MID
            a[morph_erode4(bm) & ((np.mgrid[0:34, 0:34][1] < bx) & (np.mgrid[0:34, 0:34][0] < by))] = C_GOLD_HI
            a[bm & (~morph_erode4(bm))] = C_GOLD_OUT
        else:
            pal = JADE_IMPERIAL if k % 2 == 1 else JADE_LIGHT
            shade_jade_fill(a, bm, pal, draw_rim=True)
    save_arr(a, DIR_PROD / "prod_bead_bracelet.png")
    records.append(("戒面珠串", "prod_bead_bracelet.png", "12颗紧连翠绿配金隔珠手串"))

    # 金镶玉戒指
    a = new_canvas(26, 28)
    yy, xx = np.mgrid[0:28, 0:26]
    band = (((xx - 12.5) / 7.5) ** 2 + ((yy - 17.5) / 7.2) ** 2 <= 1.0) & (((xx - 12.5) / 4.8) ** 2 + ((yy - 17.5) / 4.5) ** 2 > 1.0)
    a[band] = C_GOLD_MID
    a[band & (yy < 15)] = C_GOLD_HI
    a[band & (yy > 21)] = C_GOLD_DK
    apply_selective_outline(a, band, C_GOLD_DK, C_GOLD_OUT)
    stone = ellipse_mask(26, 28, 12.5, 9.0, 4.8, 4.0)
    shade_jade_fill(a, stone, JADE_IMPERIAL, draw_rim=True)
    save_arr(a, DIR_PROD / "prod_ring_inlaid.png")
    records.append(("戒面珠串", "prod_ring_inlaid.png", "18K金嵌高翠蛋面戒指"))

    # 4. 小型摆件 / 雕件 (3款)
    # 玉雕小瑞兽/貔貅印钮
    a = new_canvas(34, 30)
    base_slab = polygon_mask(34, 30, [(6, 21), (27, 21), (28, 27), (5, 27)])
    pixiu_body = (
        ellipse_mask(34, 30, 14.0, 15.0, 7.2, 5.2)
        | ellipse_mask(34, 30, 22.0, 12.0, 4.8, 4.5)  # 昂首
        | polygon_mask(34, 30, [(6, 14), (10, 10), (12, 17), (7, 18)])  # 尾卷
    )
    shade_jade_fill(a, base_slab, JADE_DEEP, draw_rim=True)
    shade_jade_fill(a, pixiu_body, JADE_LIGHT, draw_rim=True)
    # 脊骨鳞纹、耳饰轮廓与爪部
    a[9, 23] = C_OUTLINE
    a[10, 20] = JADE_LIGHT["deep"]
    a[12, 13] = JADE_LIGHT["deep"]
    a[12, 15] = JADE_LIGHT["deep"]
    a[19, 10] = JADE_DEEP["mid"]
    a[19, 18] = JADE_DEEP["mid"]
    a[10, 25] = JADE_LIGHT["spec"]
    save_arr(a, DIR_PROD / "prod_carving_pixiu.png")
    records.append(("玉雕摆件", "prod_carving_pixiu.png", "晴水翠雕瑞兽印钮小摆件"))

    # 经典翠玉白菜小摆件
    a = new_canvas(30, 34)
    stalk = polygon_mask(30, 34, [(10, 29), (19, 29), (22, 20), (18, 15), (11, 15), (8, 21)])
    leaf_top = polygon_mask(30, 34, [(8, 17), (12, 6), (17, 5), (22, 8), (24, 17), (18, 20), (11, 19)])
    shade_jade_fill(a, stalk, JADE_ICY, draw_rim=True)
    shade_jade_fill(a, leaf_top, JADE_IMPERIAL, draw_rim=True)
    im = Image.fromarray(a, "RGBA")
    ImageDraw.Draw(im).line([(14, 18), (15, 7)], fill=JADE_IMPERIAL["spec"], width=1)
    save_arr(np.array(im), DIR_PROD / "prod_carving_cabbage.png")
    records.append(("玉雕摆件", "prod_carving_cabbage.png", "冰白翠绿雕刻翡翠小白菜"))

    # 红木底座玉璧展示件
    a = new_canvas(38, 38)
    stand = polygon_mask(38, 38, [(6, 28), (31, 28), (34, 34), (3, 34)])
    stand_arms = polygon_mask(38, 38, [(9, 24), (12, 24), (12, 29), (9, 29)]) | polygon_mask(38, 38, [(25, 24), (28, 24), (28, 29), (25, 29)])
    disc = ellipse_mask(38, 38, 18.5, 16.5, 12.2, 12.2) & (~ellipse_mask(38, 38, 18.5, 16.5, 3.2, 3.2))
    shade_jade_fill(a, disc, JADE_MIST, draw_rim=True, mist_halo=True)
    # 先画底座后方与托脚
    a[stand] = C_WOOD_MID
    a[stand & (np.mgrid[0:38, 0:38][0] <= 30)] = C_WOOD_HI
    a[stand & (np.mgrid[0:38, 0:38][0] >= 33)] = C_WOOD_DK
    a[stand & (~morph_erode4(stand))] = C_WOOD_OUT
    a[stand_arms] = C_WOOD_HI
    a[stand_arms & (~morph_erode4(stand_arms))] = C_WOOD_OUT
    save_arr(a, DIR_PROD / "prod_display_stand_disc.png")
    records.append(("玉雕摆件", "prod_display_stand_disc.png", "红木底座平安大玉璧展示件"))

    return records


# -------------------- 4. 展板与演变对照预览图生成器 --------------------

def make_checker(w: int, h: int, cell: int = 8) -> Image.Image:
    im = Image.new("RGBA", (w, h), (38, 42, 52, 255))
    dr = ImageDraw.Draw(im)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 1:
                dr.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(46, 51, 63, 255))
    return im


def render_category_board(title: str, subtitle: str, items: List[Tuple[str, Path, str]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fh1 = load_ui_font(20, True)
    fh2 = load_ui_font(13, True)
    fbody = load_ui_font(12, False)

    cols = 5
    cell_w, cell_h = 316, 232
    rows = (len(items) + cols - 1) // cols
    W = cols * cell_w + 48
    H = 92 + rows * cell_h + 24

    board = Image.new("RGBA", (W, H), (22, 24, 30, 255))
    dr = ImageDraw.Draw(board)
    dr.rectangle([0, 0, W, 76], fill=(16, 18, 24, 255))
    dr.line([(0, 76), (W, 76)], fill=(52, 211, 153, 255), width=2)
    dr.text((24, 14), title, fill=(248, 250, 252, 255), font=fh1)
    dr.text((24, 44), subtitle, fill=(148, 163, 184, 255), font=fbody)

    for idx, (cat, fp, desc) in enumerate(items):
        r = idx // cols
        c = idx % cols
        ox = 24 + c * cell_w
        oy = 92 + r * cell_h
        dr.rounded_rectangle([ox, oy, ox + cell_w - 14, oy + cell_h - 14], radius=6, fill=(32, 36, 46, 255), outline=(66, 74, 90, 255))

        im = Image.open(fp).convert("RGBA")
        # Badge
        dr.rounded_rectangle([ox + 10, oy + 10, ox + 86, oy + 30], radius=3, fill=(20, 83, 45, 255))
        dr.text((ox + 14, oy + 12), cat, fill=(187, 247, 208, 255), font=fbody)
        # 1x Original top-right
        chk1 = make_checker(im.width + 8, im.height + 8, 6)
        chk1.alpha_composite(im, (4, 4))
        board.alpha_composite(chk1, (ox + cell_w - 28 - chk1.width, oy + 10))

        # 3x/4x preview center
        scale = 4 if max(im.size) <= 34 else 3
        im_z = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        chkz = make_checker(cell_w - 34, 126, 8)
        px = max(2, (chkz.width - im_z.width) // 2)
        py = max(2, (chkz.height - im_z.height) // 2)
        chkz.alpha_composite(im_z, (px, py))
        board.alpha_composite(chkz, (ox + 10, oy + 38))

        dr.text((ox + 10, oy + 170), f"{fp.name}", fill=(248, 250, 252, 255), font=fh2)
        dr.text((ox + 10, oy + 190), f"{desc}  ({im.width}x{im.height} · {scale}x)", fill=(203, 213, 225, 255), font=fbody)

    board.save(out_path)
    print("BOARD SAVED:", out_path)


def render_progression_board(out_path: Path) -> None:
    fh1 = load_ui_font(20, True)
    fh2 = load_ui_font(14, True)
    fbody = load_ui_font(12, False)

    rows_data = [
        ("主线 1 · 经典帝王绿大开赌石演变", [
            ("1. 未切毛石", DIR_ROUGH / "raw_medium_block.png"),
            ("2. 小口擦窗", DIR_ROUGH / "win_small_peek.png"),
            ("3. 开大窗见绿", DIR_ROUGH / "win_big_imperial.png"),
            ("4. 半切开V口", DIR_ROUGH / "cut_half_hinged_green.png"),
            ("5. 全剖两半", DIR_ROUGH / "split_pair_imperial_green.png"),
            ("6. 精抛成品/蛋面", DIR_PROD / "prod_cabochon_imperial.png"),
        ]),
        ("主线 2 · 扁平大料顺切与高端成品链路", [
            ("1. 扁长板毛石", DIR_ROUGH / "raw_flat_elongated.png"),
            ("2. 侧面长窗水头", DIR_ROUGH / "win_side_slab.png"),
            ("3. 单面平切明料", DIR_PROC / "proc_cut_single_slab.png"),
            ("4. 抛光条胚料", DIR_PROC / "proc_polished_cushion_bar.png"),
            ("5. 晴水扁手镯", DIR_PROD / "prod_bangle_light_flat.png"),
            ("6. 平安无事玉牌", DIR_PROD / "prod_pendant_plaque.png"),
        ]),
        ("主线 3 · 高冰/白雾料多级切片与雕件", [
            ("1. 水石苔皮毛石", DIR_ROUGH / "raw_round_egg.png"),
            ("2. 半切白雾冰芯", DIR_ROUGH / "cut_half_icy_white.png"),
            ("3. 对开晴水白雾", DIR_ROUGH / "split_pair_light_spring.png"),
            ("4. 白雾高冰展示块", DIR_PROC / "proc_white_mist_jade.png"),
            ("5. 冰飘绿花手镯", DIR_PROD / "prod_bangle_icy_clear.png"),
            ("6. 红木底座大玉璧", DIR_PROD / "prod_display_stand_disc.png"),
        ]),
        ("主线 4 · 切垮干石风险分支与碎料去向", [
            ("1. 棱角黑乌砂", DIR_ROUGH / "raw_angular_crest.png"),
            ("2. 多点开窗探石", DIR_ROUGH / "win_multi_eyes.png"),
            ("3. 半切露干灰芯", DIR_ROUGH / "cut_half_moss_broke.png"),
            ("4. 完全切垮对半", DIR_ROUGH / "split_pair_dud_gray.png"),
            ("5. 废石壳与边角盖", DIR_ROUGH / "scrap_trim_slices.png"),
            ("6. 桌台切碎残渣", DIR_ROUGH / "scrap_table_debris.png"),
        ]),
    ]

    W = 1480
    H = 96 + len(rows_data) * 204 + 20
    board = Image.new("RGBA", (W, H), (22, 24, 30, 255))
    dr = ImageDraw.Draw(board)
    dr.rectangle([0, 0, W, 76], fill=(16, 18, 24, 255))
    dr.line([(0, 76), (W, 76)], fill=(250, 204, 21, 255), width=2)
    dr.text((24, 14), "原石多状态连续性演变链验证板 (未切 -> 开窗 -> 半切 -> 全开两半 -> 半成品/成品/边角料)", fill=(248, 250, 252, 255), font=fh1)
    dr.text((24, 44), "全部状态保持同一风化皮壳特征、光源角与比例过渡，支持动画跨状态自然切换与桌面道具拾取摆放", fill=(148, 163, 184, 255), font=fbody)

    for r, (rtitle, steps) in enumerate(rows_data):
        ry = 96 + r * 204
        dr.rounded_rectangle([24, ry, W - 24, ry + 190], radius=8, fill=(30, 34, 44, 255), outline=(66, 74, 90, 255))
        dr.text((38, ry + 10), rtitle, fill=(250, 204, 21, 255), font=fh2)
        for s_idx, (st_lbl, fp) in enumerate(steps):
            sx = 40 + s_idx * 234
            sy = ry + 38
            dr.rounded_rectangle([sx, sy, sx + 194, sy + 140], radius=5, fill=(40, 44, 56, 255), outline=(80, 90, 108, 255))
            im = Image.open(fp).convert("RGBA")
            scale = 3 if (im.width >= 38 or im.height >= 34) else 4
            z = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
            px = sx + (194 - z.width) // 2
            py = sy + max(4, (110 - z.height) // 2)
            board.alpha_composite(z, (px, py))
            dr.text((sx + 10, sy + 116), st_lbl, fill=(226, 232, 240, 255), font=fbody)
            if s_idx < len(steps) - 1:
                ax = sx + 202
                ay = sy + 64
                dr.line([(ax, ay), (ax + 22, ay)], fill=(74, 222, 128, 255), width=3)
                dr.polygon([(ax + 24, ay), (ax + 16, ay - 6), (ax + 16, ay + 6)], fill=(74, 222, 128, 255))

    board.save(out_path)
    print("BOARD SAVED:", out_path)


def render_old_vs_new_board(out_path: Path) -> None:
    fh1 = load_ui_font(20, True)
    fh2 = load_ui_font(14, True)
    fbody = load_ui_font(12, False)

    pairs = [
        ("毛石原石对比", GEMS_ROOT / "gem_raw_stone_gray.png", "旧: 单调小三角灰石", DIR_ROUGH / "raw_medium_block.png", "新: 岩面分块与风化裂纹"),
        ("开窗原石对比", GEMS_ROOT / "gem_raw_stone_open_green.png", "旧: 平面贴单绿点", DIR_ROUGH / "win_big_imperial.png", "新: 凹窗石唇+透亮绿心"),
        ("切开/半切状态", GEMS_ROOT / "gem_raw_stone_marked.png", "旧: 无半切与对开", DIR_ROUGH / "split_pair_imperial_green.png", "新: 对半剖开/边角料齐全"),
        ("手镯造型对比", GEMS_ROOT / "gem_jade_bangle.png", "旧: 扁薄平面圆环", DIR_PROD / "prod_bangle_icy_clear.png", "新: 立体厚壁高冰飘花"),
        ("圆珠手串对比", GEMS_ROOT / "gem_jade_bead_bracelet.png", "旧: 散乱 8 粒浮空点", DIR_PROD / "prod_bead_bracelet.png", "新: 12颗紧连+黄金隔珠"),
        ("翡翠吊坠对比", GEMS_ROOT / "gem_jade_pendant.png", "旧: 扁矩形方块挂红杠", DIR_PROD / "prod_pendant_plaque.png", "新: 浮雕边框金扣+挂件系列"),
        ("切面宝玉质感", GEMS_ROOT / "gem_jade_imperial_green.png", "旧: 4色简单换皮小扁豆", DIR_PROC / "proc_showpiece_imperial_prism.png", "新: 多面立体棱柱+白雾冰透"),
    ]

    W = 1360
    H = 92 + len(pairs) * 124 + 20
    board = Image.new("RGBA", (W, H), (22, 24, 30, 255))
    dr = ImageDraw.Draw(board)
    dr.rectangle([0, 0, W, 76], fill=(16, 18, 24, 255))
    dr.line([(0, 76), (W, 76)], fill=(56, 189, 248, 255), width=2)
    dr.text((24, 14), "旧版 13 件平面宝石 vs Phase A1.5 扩充精修宝石 (4x 近景结构对比)", fill=(248, 250, 252, 255), font=fh1)
    dr.text((24, 44), "彻底解决旧版“同胚换色小扁豆 / 手串点散 / 缺少切石多状态链 / 无玉雕摆件与冰雾质感”等问题", fill=(148, 163, 184, 255), font=fbody)

    for idx, (label, old_p, old_d, new_p, new_d) in enumerate(pairs):
        y = 92 + idx * 124
        dr.rounded_rectangle([24, y, W - 24, y + 112], radius=6, fill=(30, 34, 44, 255), outline=(66, 74, 90, 255))
        dr.text((40, y + 42), label, fill=(250, 204, 21, 255), font=fh2)

        o_im = Image.open(old_p).convert("RGBA")
        o_z = o_im.resize((o_im.width * 3, o_im.height * 3), Image.NEAREST)
        chk1 = make_checker(150, 96, 8)
        chk1.alpha_composite(o_z, ((150 - o_z.width) // 2, (96 - o_z.height) // 2))
        board.alpha_composite(chk1, (220, y + 8))
        dr.text((386, y + 26), f"OLD · {old_p.name} ({o_im.width}x{o_im.height})", fill=(248, 113, 113, 255), font=fbody)
        dr.text((386, y + 52), old_d, fill=(148, 163, 184, 255), font=fbody)

        dr.text((645, y + 42), "-->", fill=(74, 222, 128, 255), font=fh1)

        n_im = Image.open(new_p).convert("RGBA")
        sc = 3 if max(n_im.size) >= 34 else 4
        n_z = n_im.resize((n_im.width * sc, n_im.height * sc), Image.NEAREST)
        chk2 = make_checker(180, 96, 8)
        chk2.alpha_composite(n_z, ((180 - n_z.width) // 2, max(0, (96 - n_z.height) // 2)))
        board.alpha_composite(chk2, (720, y + 8))
        dr.text((920, y + 26), f"NEW · {new_p.name} ({n_im.width}x{n_im.height})", fill=(74, 222, 128, 255), font=fh2)
        dr.text((920, y + 52), new_d, fill=(226, 232, 240, 255), font=fbody)

    board.save(out_path)
    print("BOARD SAVED:", out_path)


def main() -> None:
    rough_rec = generate_rough_stones()
    proc_rec = generate_processed_stones()
    prod_rec = generate_finished_products()

    print(f"GENERATED: rough_stones={len(rough_rec)}, processed_stones={len(proc_rec)}, finished_products={len(prod_rec)}, total={len(rough_rec)+len(proc_rec)+len(prod_rec)}")

    render_category_board(
        f"毛石与切石状态总览 (rough_stones · 共 {len(rough_rec)} 件)",
        "涵盖：未切原石 (5) / 开窗赌石 (4) / 半切锯口与V口 (4) / 全开对半与正视切面 (5) / 碎石边角料 (4)",
        [(c, DIR_ROUGH / f, d) for c, f, d in rough_rec],
        DIR_PREV / "01_rough_stones_overview.png",
    )
    render_category_board(
        f"半成品与高质玉料总览 (processed_stones · 共 {len(proc_rec)} 件)",
        "涵盖：单面/多面切工块 / 抛光牌坯与条料 / 六角展示石 / 高冰飘花 / 深绿浅绿与白雾质感细分",
        [(c, DIR_PROC / f, d) for c, f, d in proc_rec],
        DIR_PREV / "02_processed_stones_overview.png",
    )
    render_category_board(
        f"成品珠宝与雕刻摆件总览 (finished_products · 共 {len(prod_rec)} 件)",
        "涵盖：圆扁冰双色手镯 (4) / 玉牌平安扣水滴玉叶福豆 (5) / 蛋面散珠手串金镶玉戒 (4) / 瑞兽白菜玉璧底座摆件 (3)",
        [(c, DIR_PROD / f, d) for c, f, d in prod_rec],
        DIR_PREV / "03_finished_products_overview.png",
    )
    render_progression_board(DIR_PREV / "04_stone_state_progression.png")
    render_old_vs_new_board(DIR_PREV / "05_old_vs_new_gems_comparison.png")


if __name__ == "__main__":
    main()
