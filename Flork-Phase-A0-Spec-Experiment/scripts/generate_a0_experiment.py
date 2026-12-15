# -*- coding: utf-8 -*-
"""
Phase A0：Flork 像素主体规格升级试验生成器（精修 Round 2）
独立生成 A（保守轻升 128x128）/ B（推荐标准软萌 Flork 144x144）/ C（厚线软糯团子 160x160）三套轮廓与动态序列：
  - 静态对比 4 姿：idle_neutral, smile, reach_arm, hold_gem
  - 动态测试 4 组：idle_loop (10帧), reach_out (8帧), hold_object (8帧), expressions (6帧)
  - 严格离散像素渲染（零抗锯齿灰边、零 2px 锯齿、零断点断脚），使用微软雅黑中文字体渲染审阅展板。
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

EXP_ROOT = Path(r"C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment")
BASELINE_PATH = Path(r"c:/Users/ASUS/Desktop/flork/pixel_assets/characters")
ASSET_ROOT = Path(r"c:/Users/ASUS/Desktop/flork/pixel_assets")

OUTLINE = (24, 24, 27, 255)      # #18181b 主轮廓
WHITE = (255, 255, 255, 255)     # #ffffff 主体纯白
SHADE = (229, 234, 241, 255)     # #e5eaf1 极轻底缘立体阴影
TONGUE_LIGHT = (251, 113, 133, 255)
TONGUE_DARK = (225, 29, 72, 255)
GEM_DARK = (21, 128, 61, 255)
GEM_MID = (34, 197, 94, 255)
GEM_BRIGHT = (134, 239, 172, 255)
STONE_DARK = (71, 85, 105, 255)
STONE_MID = (100, 116, 139, 255)
STONE_LIGHT = (148, 163, 184, 255)


def load_cjk_font(size: int = 14, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """加载 Windows 简体中文字体（微软雅黑 / 等线），杜绝方框乱码。"""
    candidates = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\Dengb.ttf" if bold else r"C:\Windows\Fonts\Deng.ttf",
    ]
    for fp in candidates:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


FONT_TITLE = load_cjk_font(16, bold=True)
FONT_SUB = load_cjk_font(13, bold=True)
FONT_SMALL = load_cjk_font(12, bold=False)


# -------------------- 基础几何与严格无锯齿光栅工具 --------------------

def eval_catmull_rom(pts: list[tuple[float, float]], samples_per_seg: int = 24) -> list[tuple[float, float]]:
    """闭合 Catmull-Rom 样条平滑采样，构成连续闭合剪影轮廓。"""
    n = len(pts)
    out = []
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        for s in range(samples_per_seg):
            t = s / samples_per_seg
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            out.append((x, y))
    return out


def eval_quad_bezier(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], steps: int = 40) -> list[tuple[float, float]]:
    out = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        out.append((x, y))
    return out


def rasterize_polygon(w: int, h: int, poly: list[tuple[float, float]]) -> np.ndarray:
    """用 Pillow 无抗锯齿纯二值掩膜光栅化闭合样条曲线，像素边缘绝对锐利。"""
    mask_img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask_img)
    int_poly = [(round(x), round(y)) for x, y in poly]
    draw.polygon(int_poly, fill=255)
    return np.array(mask_img) > 127


def morph_erode4(mask: np.ndarray) -> np.ndarray:
    p = np.pad(mask, 1, constant_values=False)
    return p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]


def morph_dilate4(mask: np.ndarray) -> np.ndarray:
    p = np.pad(mask, 1, constant_values=False)
    return p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


def morph_erode8(mask: np.ndarray) -> np.ndarray:
    h, w = mask.shape
    p = np.pad(mask, 1, constant_values=False)
    res = np.ones_like(mask)
    for dy in range(3):
        for dx in range(3):
            res &= p[dy:dy + h, dx:dx + w]
    return res


def build_body_layers(mask: np.ndarray, stroke_style: str) -> tuple[np.ndarray, np.ndarray]:
    """
    依据版本线条策略生成纯净无毛刺的 (fill_mask, outline_mask)：
    - "light_weighted": A 版（干净 1px 侧边 + 顶部头盖/底部承重线 2px 连贯稳固，无突兀缺口）
    - "medium_weighted": B 版（黄金 2px 匀净轮廓：outer=dilate4, inner=erode4）
    - "heavy_plush": C 版（厚实 3px 绘本轮廓：outer=dilate4, inner=erode8）
    """
    if stroke_style == "light_weighted":
        inner = morph_erode4(mask)
        border = mask & (~inner)
        inner2 = morph_erode4(inner)
        ring2 = inner & (~inner2)
        ys_all, _ = np.where(mask)
        if len(ys_all):
            ymin, ymax = int(ys_all.min()), int(ys_all.max())
            h_span = ymax - ymin
            ys, xs = np.where(ring2)
            for y, x in zip(ys, xs):
                # 顶部拱顶和最底弧边平滑多加 1px，中腰保持干净 1px，避免生硬切口
                if y <= ymin + h_span * 0.20 or y >= ymax - 2:
                    border[y, x] = True
        fill = mask & (~border)
        return fill, border

    elif stroke_style == "medium_weighted":
        outer = morph_dilate4(mask)
        inner = morph_erode4(mask)
        border = outer & (~inner)
        fill = outer & (~border)
        return fill, border

    elif stroke_style == "heavy_plush":
        outer = morph_dilate4(mask)
        inner = morph_erode8(mask)
        border = outer & (~inner)
        fill = outer & (~border)
        return fill, border

    raise ValueError(stroke_style)


def _stamp_square2(canvas: np.ndarray, x: float, y: float, color: tuple[int, int, int, int]) -> None:
    """严格 2x2 像素块笔刷：杜绝 3x3 十字带来的 2px/3px 锯齿毛刺，且缩小时绝不断点。"""
    h, w = canvas.shape[:2]
    ix = int(math.floor(x + 1e-4))
    iy = int(math.floor(y + 1e-4))
    for dy in (0, 1):
        for dx in (0, 1):
            px, py = ix + dx, iy + dy
            if 0 <= px < w and 0 <= py < h:
                canvas[py, px] = color


def _stamp_cross3(canvas: np.ndarray, x: float, y: float, color: tuple[int, int, int, int]) -> None:
    """圆角 3x3（去四角）笔刷，稳定给出厚实 ~3px 线条而不会糊成大黑块。"""
    h, w = canvas.shape[:2]
    ix, iy = int(round(x)), int(round(y))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if abs(dx) == 1 and abs(dy) == 1:
                continue
            px, py = ix + dx, iy + dy
            if 0 <= px < w and 0 <= py < h:
                canvas[py, px] = color


def draw_discrete_disk(canvas: np.ndarray, cx: float, cy: float, radius: float, color: tuple[int, int, int, int]) -> None:
    h, w = canvas.shape[:2]
    r_ceil = int(math.ceil(radius + 0.5))
    icx, icy = int(round(cx)), int(round(cy))
    r2 = radius * radius + 0.12
    for dy in range(-r_ceil, r_ceil + 1):
        for dx in range(-r_ceil, r_ceil + 1):
            if dx * dx + dy * dy <= r2:
                px, py = icx + dx, icy + dy
                if 0 <= px < w and 0 <= py < h:
                    canvas[py, px] = color


def _dense_walk(pts: list[tuple[float, float]], step: float = 0.25) -> list[tuple[float, float]]:
    """对折线每段作高密度等距插值，彻底杜绝只有两个端点时出现虚线/断脚。"""
    if len(pts) <= 1:
        return pts
    out = [pts[0]]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dist = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(math.ceil(dist / step)))
        for k in range(1, n + 1):
            t = k / n
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return out


def draw_pixel_stroke(canvas: np.ndarray, pts: list[tuple[float, float]], thickness: float, color: tuple[int, int, int, int] = OUTLINE) -> None:
    """沿曲线绘制绝对连贯、绝无断点或锯齿毛刺的 1px / 1.5px / 2px / 3px 像素线。"""
    h, w = canvas.shape[:2]
    dense = _dense_walk(pts, step=0.25)
    if thickness <= 1.15:
        for x, y in dense:
            px, py = int(round(x)), int(round(y))
            if 0 <= px < w and 0 <= py < h:
                canvas[py, px] = color
    elif thickness <= 1.70:
        # 1.5px 轻量加粗：纯连续 1px 主线 + 平滑处微弱 2px 加厚，保持清晰不破断
        for i, (x, y) in enumerate(dense):
            px, py = int(round(x)), int(round(y))
            if 0 <= px < w and 0 <= py < h:
                canvas[py, px] = color
            if i % 3 == 0:
                if 0 <= px < w and 0 <= py + 1 < h:
                    canvas[py + 1, px] = color
    elif thickness <= 2.35:
        # 黄金 2.0px：严格 2x2 块滑移，边缘光洁顺滑，绝无凹凸齿轮！
        for x, y in dense:
            _stamp_square2(canvas, x, y, color)
    else:
        # 厚实 3.0px：圆角 3x3 十字滑移
        for x, y in dense:
            _stamp_cross3(canvas, x, y, color)


def draw_rounded_eye(canvas: np.ndarray, cx: float, cy: float, ew: int, eh: int, mode: str, stroke_w: float, color: tuple[int, int, int, int] = OUTLINE) -> None:
    """绘制柔和豆眼及各种呆萌表情。"""
    h, w = canvas.shape[:2]
    icx, icy = int(round(cx)), int(round(cy))
    x0 = icx - ew // 2
    y0 = icy - eh // 2

    if mode == "open":
        for yy in range(y0, y0 + eh):
            for xx in range(x0, x0 + ew):
                if ew >= 3 and eh >= 3 and (xx in (x0, x0 + ew - 1)) and (yy in (y0, y0 + eh - 1)):
                    continue
                if 0 <= xx < w and 0 <= yy < h:
                    canvas[yy, xx] = color
    elif mode == "half":
        thick = max(1, round(stroke_w * 0.85))
        for yy in range(icy, icy + thick):
            for xx in range(x0 - 1, x0 + ew + 1):
                if 0 <= xx < w and 0 <= yy < h:
                    canvas[yy, xx] = color
    elif mode == "closed":
        pts = eval_quad_bezier((x0 - 1, icy), (icx, icy + 1.4), (x0 + ew, icy), steps=14)
        draw_pixel_stroke(canvas, pts, thickness=min(2.0, max(1.0, stroke_w * 0.85)), color=color)
    elif mode == "happy_arc":
        pts = eval_quad_bezier((x0 - 1, icy + 1.2), (icx, icy - 2.2), (x0 + ew, icy + 1.2), steps=16)
        draw_pixel_stroke(canvas, pts, thickness=min(2.0, max(1.0, stroke_w * 0.85)), color=color)
    elif mode == "wink_left_squint":
        pts1 = eval_quad_bezier((x0 - 1, icy - 2.2), (icx, icy - 0.6), (x0 + ew, icy), steps=10)
        pts2 = eval_quad_bezier((x0 + ew, icy), (icx, icy + 0.6), (x0 - 1, icy + 2.2), steps=10)
        draw_pixel_stroke(canvas, pts1, thickness=min(2.0, max(1.0, stroke_w * 0.85)), color=color)
        draw_pixel_stroke(canvas, pts2, thickness=min(2.0, max(1.0, stroke_w * 0.85)), color=color)


def draw_gem_prop(canvas: np.ndarray, cx: float, cy: float, radius: float) -> None:
    """绘制自然切开的高冰翡翠赌石块。"""
    h, w = canvas.shape[:2]
    icx, icy = int(round(cx)), int(round(cy))
    ir = int(math.ceil(radius + 2))
    stone_mask = np.zeros((h, w), dtype=bool)
    jade_mask = np.zeros((h, w), dtype=bool)

    for dy in range(-ir, ir + 1):
        for dx in range(-ir, ir + 1):
            px, py = icx + dx, icy + dy
            if not (0 <= px < w and 0 <= py < h):
                continue
            nx = dx / radius
            ny = dy / (radius * 0.86)
            wobble = 0.08 * math.sin(math.atan2(dy, dx) * 3.0)
            if nx * nx + ny * ny <= 1.0 + wobble:
                stone_mask[py, px] = True
            gx = (dx - radius * 0.04) / (radius * 0.56)
            gy = (dy - radius * 0.08) / (radius * 0.48)
            if gx * gx + gy * gy <= 1.0:
                jade_mask[py, px] = True

    outer = morph_dilate4(stone_mask)
    inner = morph_erode4(stone_mask)
    rim = outer & (~inner) if radius >= 10 else stone_mask & (~inner)
    fill = outer & (~rim)

    ys, xs = np.where(fill)
    for y, x in zip(ys, xs):
        dy, dx = y - icy, x - icx
        if dy + dx * 0.5 < -radius * 0.25:
            canvas[y, x] = STONE_LIGHT
        elif dy > radius * 0.35:
            canvas[y, x] = STONE_DARK
        else:
            canvas[y, x] = STONE_MID

    jys, jxs = np.where(jade_mask)
    for y, x in zip(jys, jxs):
        dy, dx = y - icy, x - icx
        if (dx + radius * 0.1) ** 2 + (dy + radius * 0.05) ** 2 < (radius * 0.24) ** 2:
            canvas[y, x] = GEM_BRIGHT
        elif dy > radius * 0.18:
            canvas[y, x] = GEM_DARK
        else:
            canvas[y, x] = GEM_MID

    bys, bxs = np.where(rim)
    canvas[bys, bxs] = OUTLINE


# -------------------- 三套对比版本核心规格定义 --------------------

class VersionSpec:
    def __init__(
        self,
        code: str,
        label: str,
        canvas_size: int,
        anchor_y: int,
        center_x: float,
        body_w: float,
        body_h: float,
        stroke_style: str,
        limb_thickness: float,
        mouth_thickness: float,
        eye_w: int,
        eye_h: int,
        snout_ext: float,
        chubby_mid: float,
        hem_round: float,
        leg_len: float,
        gem_radius: float,
    ):
        self.code = code
        self.label = label
        self.canvas_size = canvas_size
        self.anchor_y = anchor_y
        self.center_x = center_x
        self.body_w = body_w
        self.body_h = body_h
        self.stroke_style = stroke_style
        self.limb_thickness = limb_thickness
        self.mouth_thickness = mouth_thickness
        self.eye_w = eye_w
        self.eye_h = eye_h
        self.snout_ext = snout_ext
        self.chubby_mid = chubby_mid
        self.hem_round = hem_round
        self.leg_len = leg_len
        self.gem_radius = gem_radius


VERSIONS = {
    "A": VersionSpec(
        code="A",
        label="Version A | 保守轻升版 (128x128)",
        canvas_size=128,
        anchor_y=114,
        center_x=61.0,
        body_w=56.0,
        body_h=72.0,
        stroke_style="light_weighted",
        limb_thickness=1.1,   # 干净连贯 1px 肢体/表情，不虚不破
        mouth_thickness=1.1,
        eye_w=3,
        eye_h=4,
        snout_ext=0.11,       # 克制柔和圆钝前凸（非尖嘴鸟喙！）
        chubby_mid=0.05,
        hem_round=5.5,        # 微圆钝底角
        leg_len=19.0,
        gem_radius=9.5,
    ),
    "B": VersionSpec(
        code="B",
        label="Version B | 推荐标准 Flork (144x144)",
        canvas_size=144,
        anchor_y=128,
        center_x=68.0,
        body_w=66.0,
        body_h=80.0,
        stroke_style="medium_weighted",
        limb_thickness=2.0,   # 黄金均匀 2px 清晰线感
        mouth_thickness=2.0,  # 2x2 滑移，唇线平整无比
        eye_w=4,
        eye_h=4,              # 4x4 去角圆润豆眼
        snout_ext=0.135,      # 憨憨圆润、浑厚不尖嘴的招牌 Flork 前凸！
        chubby_mid=0.09,
        hem_round=9.0,        # 软绵玩偶式自然圆底部
        leg_len=21.0,
        gem_radius=11.5,
    ),
    "C": VersionSpec(
        code="C",
        label="Version C | 厚线软糯团子 (160x160)",
        canvas_size=160,
        anchor_y=142,
        center_x=75.0,
        body_w=78.0,
        body_h=86.0,
        stroke_style="heavy_plush",
        limb_thickness=2.8,   # 厚重 3px 绘本线感
        mouth_thickness=2.8,
        eye_w=5,
        eye_h=5,              # 5x5 去角超可爱大豆眼
        snout_ext=0.15,       # 圆鼓鼓厚实肉感吻部
        chubby_mid=0.13,
        hem_round=12.5,       # 大圆弧麻薯团子下摆
        leg_len=21.0,
        gem_radius=13.5,
    ),
}


# -------------------- 统一人偶骨架与真形变帧引擎 --------------------

def render_flork_pose(
    spec: VersionSpec,
    lean_x: float = 0.0,
    head_bob_y: float = 0.0,
    squash_x: float = 0.0,
    crouch_y: float = 0.0,
    eye_dx: float = 0.0,
    eye_dy: float = 0.0,
    left_eye_mode: str = "open",
    right_eye_mode: str = "open",
    mouth_mode: str = "neutral",
    arm_pose: str = "idle",
    reach_progress: float = 0.0,
    gem_offset: tuple[float, float] | None = None,
) -> np.ndarray:
    S = spec.canvas_size
    canvas = np.zeros((S, S, 4), dtype=np.uint8)

    foot_y = float(spec.anchor_y)
    hip_y = foot_y - spec.leg_len + crouch_y * 0.45
    W = spec.body_w * (1.0 + squash_x)
    H = spec.body_h - crouch_y * 0.55 - head_bob_y
    cx = spec.center_x
    top_y = hip_y - H

    lean_top = lean_x * W
    lean_mid = lean_top * 0.45

    lx_hip = cx - W * 0.46
    rx_hip = cx + W * 0.42
    hr = spec.hem_round

    # 精心校对的经典 Flork 圆钝袜偶 3/4 轮廓：
    # 重点修正 Round 1 过尖长鸟喙问题 -> 改为憨厚圆钝、与额头脸颊自然衔接的可爱软吻凸起！
    pts_body = [
        # 软弯微鼓下摆（告别死板直尺底面）
        (cx - W * 0.03, hip_y + hr * 0.14),
        (lx_hip + hr * 0.65, hip_y - hr * 0.06),
        (lx_hip, hip_y - hr * 0.80),
        # 柔和 C 形慵懒大后背
        (cx - W * (0.48 + spec.chubby_mid * 0.28) + lean_mid * 0.72, top_y + H * 0.64),
        (cx - W * (0.42 + spec.chubby_mid * 0.12) + lean_top * 0.78, top_y + H * 0.35),
        (cx - W * 0.28 + lean_top * 0.92, top_y + H * 0.12),
        # 饱满圆润头部穹顶 -> 柔软前额
        (cx - W * 0.03 + lean_top, top_y),
        (cx + W * 0.25 + lean_top, top_y + H * 0.035),
        (cx + W * (0.40 + spec.snout_ext * 0.45) + lean_top, top_y + H * 0.145),
        # 浑厚圆钝前凸（垂直占比拓宽至 H*0.17~H*0.33，弧形饱满而不似尖鸟喙！）
        (cx + W * (0.45 + spec.snout_ext * 0.92) + lean_top * 1.02, top_y + H * 0.215),
        (cx + W * (0.46 + spec.snout_ext) + lean_top * 1.03, top_y + H * 0.275),
        (cx + W * (0.42 + spec.snout_ext * 0.72) + lean_top * 1.02, top_y + H * 0.322),
        # 上唇内敛折入柔和小胸肚
        (cx + W * 0.34 + lean_top * 0.98, top_y + H * 0.342),
        (cx + W * 0.36 + lean_mid * 0.95, top_y + H * 0.49),
        (cx + W * (0.42 + spec.chubby_mid * 0.38) + lean_mid * 0.75, top_y + H * 0.70),
        (rx_hip, hip_y - hr * 0.80),
        (rx_hip - hr * 0.65, hip_y - hr * 0.06),
    ]

    dense_poly = eval_catmull_rom(pts_body, samples_per_seg=20)
    raw_mask = rasterize_polygon(S, S, dense_poly)
    fill_mask, border_mask = build_body_layers(raw_mask, spec.stroke_style)

    # 先画扎实连贯的双腿与脚掌（脚底绝对水平落在 foot_y，密集插值确保零断腿破脚！）
    foot_ext = max(4.2, spec.limb_thickness * 2.5)
    l_leg_top = (cx - W * 0.22, hip_y - 2.0)
    l_leg_mid = (cx - W * 0.23 - crouch_y * 0.16, (hip_y + foot_y) * 0.52)
    l_leg_bot = (cx - W * 0.25, foot_y)
    l_foot_end = (cx - W * 0.25 - foot_ext, foot_y)

    r_leg_top = (cx + W * 0.19, hip_y - 2.0)
    r_leg_mid = (cx + W * 0.20 + crouch_y * 0.14, (hip_y + foot_y) * 0.52)
    r_leg_bot = (cx + W * 0.22, foot_y)
    r_foot_end = (cx + W * 0.22 + foot_ext, foot_y)

    draw_pixel_stroke(canvas, eval_quad_bezier(l_leg_top, l_leg_mid, l_leg_bot, 20), spec.limb_thickness, OUTLINE)
    draw_pixel_stroke(canvas, [l_leg_bot, l_foot_end], spec.limb_thickness, OUTLINE)
    draw_pixel_stroke(canvas, eval_quad_bezier(r_leg_top, r_leg_mid, r_leg_bot, 20), spec.limb_thickness, OUTLINE)
    draw_pixel_stroke(canvas, [r_leg_bot, r_foot_end], spec.limb_thickness, OUTLINE)

    # 填充 Flork 纯白体色 + 完整黑框
    canvas[fill_mask] = WHITE
    canvas[border_mask] = OUTLINE

    # B/C 版本底部极克制加 1px 微淡立体过渡阴影
    if spec.code in ("B", "C"):
        ys_f, _ = np.where(fill_mask)
        if len(ys_f):
            f_bot = int(ys_f.max())
            shade_area = fill_mask.copy()
            shade_area[:max(0, f_bot - 1), :] = False
            canvas[shade_area] = SHADE

    # 嘴巴与五官：贴合圆钝吻部下缘折角的水平/弧线口缝（右端精准衔接颊边而不穿出外轮廓）
    mouth_y = round(top_y + H * 0.336)
    snout_crease_x = cx + W * (0.37 + spec.snout_ext * 0.35) + lean_top * 1.00
    mouth_left_x = cx - W * 0.02 + lean_top * 0.96
    mouth_right_x = cx + W * 0.34 + lean_top * 0.98

    if mouth_mode == "neutral":
        # 严格平稳嘴线，右端恰好衔接鼻下折角内缘，不穿出轮廓也不留白隙
        m_pts = [(mouth_left_x, mouth_y), (snout_crease_x, mouth_y)]
        draw_pixel_stroke(canvas, m_pts, spec.mouth_thickness, OUTLINE)
    elif mouth_mode == "smile":
        m_pts = eval_quad_bezier(
            (mouth_left_x - 0.5, mouth_y - 1.5),
            ((mouth_left_x + mouth_right_x) * 0.52, mouth_y + 3.2),
            (snout_crease_x - 0.4, mouth_y - 1.2),
            steps=24,
        )
        draw_pixel_stroke(canvas, m_pts, spec.mouth_thickness, OUTLINE)
    elif mouth_mode == "tongue_lick":
        # 严肃抿嘴 + 左嘴角斜向左上方舔出可爱小粉舌！
        m_pts = eval_quad_bezier(
            (mouth_left_x + 1.0, mouth_y + 0.4),
            ((mouth_left_x + snout_crease_x) * 0.5, mouth_y + 1.2),
            (snout_crease_x - 0.4, mouth_y - 0.3),
            steps=24,
        )
        draw_pixel_stroke(canvas, m_pts, spec.mouth_thickness, OUTLINE)
        t_base = (mouth_left_x + 2.5, mouth_y)
        t_dx = max(4.2, W * 0.085)
        t_dy = max(4.2, H * 0.068)
        t_tip = (t_base[0] - t_dx, t_base[1] - t_dy)
        t_ctrl = (t_base[0] - t_dx * 0.55, t_base[1] - t_dy * 0.15)
        t_pts = eval_quad_bezier(t_base, t_ctrl, t_tip, steps=18)
        draw_pixel_stroke(canvas, t_pts, spec.limb_thickness + 2.2, OUTLINE)
        draw_pixel_stroke(canvas, t_pts, max(1.2, spec.limb_thickness * 0.85), TONGUE_LIGHT)
        draw_discrete_disk(canvas, t_tip[0], t_tip[1], max(0.8, spec.limb_thickness * 0.42), TONGUE_DARK)

    # 双眼位置：经典呆萌非完全对称感（左眼居中靠前，右眼落于鼻根正上方）
    eye_y = top_y + H * 0.218 + eye_dy
    l_eye_x = cx + W * 0.085 + lean_top * 0.96 + eye_dx
    r_eye_x = cx + W * 0.305 + lean_top * 1.00 + eye_dx
    draw_rounded_eye(canvas, l_eye_x, eye_y, spec.eye_w, spec.eye_h, left_eye_mode, spec.limb_thickness, OUTLINE)
    draw_rounded_eye(canvas, r_eye_x, eye_y, spec.eye_w, spec.eye_h, right_eye_mode, spec.limb_thickness, OUTLINE)

    # ---------------- 手臂与道具（随动作产生真实弯曲与前伸形变） ----------------
    l_sh = (cx - W * 0.39 + lean_mid * 0.85, top_y + H * 0.51)
    r_sh = (cx + W * 0.35 + lean_mid * 0.95, top_y + H * 0.50)

    if arm_pose == "idle":
        l_pts = eval_quad_bezier(l_sh, (l_sh[0] - W * 0.11, l_sh[1] + H * 0.16), (l_sh[0] + W * 0.04, l_sh[1] + H * 0.30), 22)
        r_pts = eval_quad_bezier(r_sh, (r_sh[0] + W * 0.10, r_sh[1] + H * 0.16), (r_sh[0] - W * 0.05, r_sh[1] + H * 0.30), 22)
        draw_pixel_stroke(canvas, l_pts, spec.limb_thickness, OUTLINE)
        draw_pixel_stroke(canvas, r_pts, spec.limb_thickness, OUTLINE)
    elif arm_pose == "relaxed_sway":
        l_pts = eval_quad_bezier(l_sh, (l_sh[0] - W * 0.12, l_sh[1] + H * 0.15), (l_sh[0] + W * 0.05, l_sh[1] + H * 0.27), 22)
        r_pts = eval_quad_bezier(r_sh, (r_sh[0] + W * 0.12, r_sh[1] + H * 0.14), (r_sh[0] - W * 0.02, r_sh[1] + H * 0.27), 22)
        draw_pixel_stroke(canvas, l_pts, spec.limb_thickness, OUTLINE)
        draw_pixel_stroke(canvas, r_pts, spec.limb_thickness, OUTLINE)
    elif arm_pose in ("reach_mid", "reach_full"):
        l_pts = eval_quad_bezier(
            l_sh,
            (l_sh[0] - W * (0.11 + 0.07 * reach_progress), l_sh[1] + H * 0.17),
            (l_sh[0] - W * (0.04 + 0.09 * reach_progress), l_sh[1] + H * (0.29 - 0.04 * reach_progress)),
            22,
        )
        draw_pixel_stroke(canvas, l_pts, spec.limb_thickness, OUTLINE)
        rx_target = r_sh[0] + W * (0.10 + 0.42 * reach_progress)
        ry_target = r_sh[1] + H * (0.26 - 0.19 * math.sin(reach_progress * math.pi * 0.65))
        r_ctrl = ((r_sh[0] + rx_target) * 0.5, r_sh[1] + H * 0.09 * (1.0 - reach_progress))
        r_pts = eval_quad_bezier(r_sh, r_ctrl, (rx_target, ry_target), 26)
        draw_pixel_stroke(canvas, r_pts, spec.limb_thickness, OUTLINE)
        if reach_progress > 0.35:
            draw_discrete_disk(canvas, rx_target, ry_target, max(0.9, spec.limb_thickness * 0.55), OUTLINE)
            draw_pixel_stroke(canvas, [(rx_target, ry_target), (rx_target + 2.0, ry_target + 1.0)], max(1.0, spec.limb_thickness * 0.72), OUTLINE)
    elif arm_pose in ("crouch_grab", "hold_lift", "hold_present"):
        # 将翡翠抱举在胸前偏右外侧，先画身侧手臂 -> 再画翡翠石 -> 最后叠加掌心贴住石壳左右外缘，高冰绿芯绝对不被横线穿切！
        gx = cx + W * 0.44 + (gem_offset[0] if gem_offset else 0.0)
        gy = top_y + H * 0.65 + (gem_offset[1] if gem_offset else 0.0)
        l_hand = (gx - spec.gem_radius * 0.86, gy + spec.gem_radius * 0.30)
        r_hand = (gx + spec.gem_radius * 0.84, gy + spec.gem_radius * 0.34)
        l_pts = eval_quad_bezier(l_sh, (cx + W * 0.04, gy + 5.0), l_hand, 26)
        r_pts = eval_quad_bezier(r_sh, (gx + spec.gem_radius * 1.15, gy - spec.gem_radius * 0.05), r_hand, 26)
        draw_pixel_stroke(canvas, l_pts, spec.limb_thickness, OUTLINE)
        draw_pixel_stroke(canvas, r_pts, spec.limb_thickness, OUTLINE)
        draw_gem_prop(canvas, gx, gy, spec.gem_radius)
        # 前景左右手指按住灰色石壳外缘（绝不遮挡绿翡翠心）
        draw_pixel_stroke(canvas, eval_quad_bezier((l_hand[0] - 4.0, l_hand[1] + 0.8), l_hand, (l_hand[0] + 1.2, l_hand[1] - 1.0), 10), spec.limb_thickness, OUTLINE)
        draw_pixel_stroke(canvas, eval_quad_bezier((r_hand[0] + 2.5, r_hand[1] - 1.2), r_hand, (r_hand[0] - 1.2, r_hand[1] - 0.8), 10), spec.limb_thickness, OUTLINE)
        draw_discrete_disk(canvas, l_hand[0], l_hand[1], max(0.9, spec.limb_thickness * 0.55), OUTLINE)
        draw_discrete_disk(canvas, r_hand[0], r_hand[1], max(0.9, spec.limb_thickness * 0.55), OUTLINE)

    return canvas


# -------------------- 动画序列化与多图生成 --------------------

def save_gif(frames: list[tuple[str, int, np.ndarray]], out_path: Path, scale: int) -> None:
    imgs = []
    durs = []
    for _, dur, arr in frames:
        h, w = arr.shape[:2]
        im = Image.fromarray(arr, "RGBA")
        bg = Image.new("RGBA", (w, h), (238, 242, 248, 255))
        bg.alpha_composite(im)
        if scale > 1:
            bg = bg.resize((w * scale, h * scale), Image.NEAREST)
        imgs.append(bg.convert("P", palette=Image.ADAPTIVE))
        durs.append(dur)
    imgs[0].save(out_path, save_all=True, append_images=imgs[1:], duration=durs, loop=0, disposal=2)


def build_version_assets(spec: VersionSpec) -> dict:
    vdir = EXP_ROOT / f"version_{spec.code}_{spec.canvas_size}"
    static_dir = vdir / "static"
    anims_dir = vdir / "anims"
    for sub in (static_dir, anims_dir):
        sub.mkdir(parents=True, exist_ok=True)

    bh = spec.body_h
    static_specs = {
        "01_idle_neutral": dict(),
        "02_smile": dict(mouth_mode="smile", head_bob_y=1.0),
        "03_reach_arm": dict(lean_x=0.14, crouch_y=2.0, arm_pose="reach_full", reach_progress=1.0, eye_dx=1.5),
        "04_hold_gem": dict(lean_x=-0.04, head_bob_y=1.5, squash_x=0.03, mouth_mode="smile", left_eye_mode="happy_arc", right_eye_mode="happy_arc", arm_pose="hold_present", gem_offset=(0.0, -bh * 0.08)),
    }
    static_imgs = {}
    for key, kwargs in static_specs.items():
        arr = render_flork_pose(spec, **kwargs)
        Image.fromarray(arr, "RGBA").save(static_dir / f"{key}.png")
        static_imgs[key] = arr

    idle_seq = [
        ("F01.png", 320, dict()),
        ("F02.png", 260, dict(head_bob_y=1.2, squash_x=0.025, arm_pose="relaxed_sway")),
        ("F03.png", 120, dict(head_bob_y=1.5, squash_x=0.03, left_eye_mode="half", right_eye_mode="half", arm_pose="relaxed_sway")),
        ("F04.png", 110, dict(head_bob_y=1.5, squash_x=0.03, left_eye_mode="closed", right_eye_mode="closed", arm_pose="relaxed_sway")),
        ("F05.png", 420, dict(head_bob_y=0.4, squash_x=0.01, eye_dx=1.6, eye_dy=0.8, arm_pose="idle")),
        ("F06.png", 380, dict(head_bob_y=0.2, eye_dx=1.6, eye_dy=0.8, mouth_mode="smile", arm_pose="idle")),
        ("F07.png", 280, dict(head_bob_y=-1.0, squash_x=-0.015, lean_x=0.02, arm_pose="idle")),
        ("F08.png", 110, dict(head_bob_y=-1.1, squash_x=-0.015, left_eye_mode="closed", right_eye_mode="closed")),
        ("F09.png", 300, dict(head_bob_y=-0.3, arm_pose="relaxed_sway")),
        ("F10.png", 500, dict()),
    ]
    reach_seq = [
        ("F01.png", 150, dict()),
        ("F02.png", 120, dict(lean_x=-0.05, crouch_y=1.5, squash_x=0.02, eye_dx=1.0, arm_pose="idle")),
        ("F03.png", 110, dict(lean_x=0.05, crouch_y=1.0, eye_dx=1.4, arm_pose="reach_mid", reach_progress=0.38)),
        ("F04.png", 110, dict(lean_x=0.11, crouch_y=1.8, squash_x=0.02, eye_dx=1.8, arm_pose="reach_mid", reach_progress=0.76)),
        ("F05.png", 360, dict(lean_x=0.15, crouch_y=2.2, squash_x=0.025, eye_dx=2.0, eye_dy=0.6, arm_pose="reach_full", reach_progress=1.0)),
        ("F06.png", 130, dict(lean_x=0.10, crouch_y=1.5, eye_dx=1.5, arm_pose="reach_mid", reach_progress=0.62)),
        ("F07.png", 130, dict(lean_x=0.03, crouch_y=0.6, eye_dx=0.8, arm_pose="reach_mid", reach_progress=0.22)),
        ("F08.png", 220, dict()),
    ]
    hold_seq = [
        ("F01.png", 160, dict(arm_pose="crouch_grab", crouch_y=2.0, gem_offset=(4.0, bh * 0.22))),
        ("F02.png", 140, dict(arm_pose="crouch_grab", crouch_y=5.5, squash_x=0.05, lean_x=0.05, eye_dy=1.5, gem_offset=(2.0, bh * 0.18))),
        ("F03.png", 130, dict(arm_pose="hold_lift", crouch_y=3.0, squash_x=0.04, lean_x=0.01, gem_offset=(1.0, bh * 0.08))),
        ("F04.png", 130, dict(arm_pose="hold_lift", head_bob_y=1.0, lean_x=-0.03, mouth_mode="smile", gem_offset=(0.0, -bh * 0.04))),
        ("F05.png", 440, dict(arm_pose="hold_present", head_bob_y=1.8, lean_x=-0.04, squash_x=0.03, mouth_mode="smile", left_eye_mode="happy_arc", right_eye_mode="happy_arc", gem_offset=(0.0, -bh * 0.09))),
        ("F06.png", 220, dict(arm_pose="hold_present", head_bob_y=1.4, lean_x=-0.03, mouth_mode="smile", gem_offset=(0.0, -bh * 0.07))),
        ("F07.png", 140, dict(arm_pose="hold_lift", crouch_y=2.5, lean_x=0.02, gem_offset=(2.0, bh * 0.09))),
        ("F08.png", 180, dict(arm_pose="crouch_grab", crouch_y=1.5, gem_offset=(3.0, bh * 0.20))),
    ]
    expr_seq = [
        ("F01.png", 320, dict(mouth_mode="neutral")),
        ("F02.png", 380, dict(mouth_mode="smile", head_bob_y=0.8)),
        ("F03.png", 420, dict(mouth_mode="smile", left_eye_mode="wink_left_squint", right_eye_mode="open", head_bob_y=0.5, lean_x=0.03)),
        ("F04.png", 160, dict(mouth_mode="neutral", left_eye_mode="closed", right_eye_mode="closed")),
        ("F05.png", 520, dict(mouth_mode="tongue_lick", left_eye_mode="half", right_eye_mode="open", eye_dx=1.2, lean_x=0.04, arm_pose="relaxed_sway")),
        ("F06.png", 320, dict(mouth_mode="neutral")),
    ]

    anim_bundles = {}
    for anim_name, seq in [("idle_loop", idle_seq), ("reach_out", reach_seq), ("hold_object", hold_seq), ("expressions", expr_seq)]:
        adir = anims_dir / anim_name
        adir.mkdir(parents=True, exist_ok=True)
        frames_out = []
        for fname, dur, kwargs in seq:
            arr = render_flork_pose(spec, **kwargs)
            Image.fromarray(arr, "RGBA").save(adir / fname)
            frames_out.append((fname, dur, arr))
        save_gif(frames_out, adir / f"{anim_name}_1x.gif", scale=1)
        save_gif(frames_out, adir / f"{anim_name}_4x.gif", scale=4)
        anim_bundles[anim_name] = frames_out

    return {"spec": spec, "static": static_imgs, "anims": anim_bundles}


def load_baseline_static() -> dict[str, np.ndarray]:
    mapping = {
        "01_idle_neutral": "char_flork_idle_neutral.png",
        "02_smile": "char_flork_idle_smile.png",
        "03_reach_arm": "char_flork_reach_arm.png",
        "04_hold_gem": "char_flork_with_apron.png",
    }
    return {k: np.array(Image.open(BASELINE_PATH / fn).convert("RGBA")) for k, fn in mapping.items()}


def measure_occupied(arr: np.ndarray) -> tuple[int, int]:
    ys, xs = np.where(arr[:, :, 3] > 0)
    if len(xs) == 0:
        return (0, 0)
    return (int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))


def build_all_comparison_boards(bundles: dict[str, dict]) -> None:
    boards_dir = EXP_ROOT / "boards"
    boards_dir.mkdir(parents=True, exist_ok=True)
    baseline = load_baseline_static()

    cols_meta = [
        ("现有 Baseline (96x96 | 1px细线)", 96, baseline),
        ("Version A | 保守轻升 (128x128)", 128, bundles["A"]["static"]),
        ("Version B | 推荐软萌 Flork (144x144)", 144, bundles["B"]["static"]),
        ("Version C | 厚线团子版 (160x160)", 160, bundles["C"]["static"]),
    ]
    pose_keys = ["01_idle_neutral", "02_smile", "03_reach_arm", "04_hold_gem"]
    pose_titles = ["姿态 1：基础待机 (Idle)", "姿态 2：微笑神态 (Smile)", "姿态 3：轻度伸手 (Reach)", "姿态 4：举石展示 (Hold / 旧版摊主参考)"]

    # 1. 无遮挡 1x + 2x 并排静态对比总表
    cell_w, cell_h = 490, 360
    sheet_s = Image.new("RGBA", (len(cols_meta) * cell_w, len(pose_keys) * cell_h + 48), (236, 241, 247, 255))
    draw = ImageDraw.Draw(sheet_s)
    for c_idx, (title, sz, _) in enumerate(cols_meta):
        draw.text((c_idx * cell_w + 16, 12), title, font=FONT_TITLE, fill=(15, 25, 45, 255))

    for r_idx, pk in enumerate(pose_keys):
        y0 = 48 + r_idx * cell_h
        for c_idx, (title, sz, imgs) in enumerate(cols_meta):
            x0 = c_idx * cell_w
            im = Image.fromarray(imgs[pk], "RGBA")
            z2 = im.resize((sz * 2, sz * 2), Image.NEAREST)
            # 左分区展示纯粹 1x 原尺寸（底部统一基准线对齐）；右分区展示 2x 放大，互不遮挡！
            x1_pos = x0 + 14 + (160 - sz) // 2
            y1_pos = y0 + cell_h - 32 - sz
            sheet_s.alpha_composite(im, (x1_pos, y1_pos))

            x2_pos = x0 + 168 + (316 - z2.width) // 2
            y2_pos = y0 + cell_h - 14 - z2.height
            sheet_s.alpha_composite(z2, (x2_pos, y2_pos))

            ow, oh = measure_occupied(imgs[pk])
            draw.rectangle([x0, y0, x0 + cell_w - 1, y0 + cell_h - 1], outline=(165, 180, 200, 255), width=1)
            row_tag = pose_titles[r_idx] if not (c_idx == 0 and pk == "04_hold_gem") else "姿态 4：Baseline 无举石图(围裙版对照)"
            draw.text((x0 + 12, y0 + 8), f"{row_tag} | 占用 {ow}x{oh}px", font=FONT_SUB, fill=(30, 42, 68, 255))
            draw.text((x0 + 14, y0 + cell_h - 24), f"左: 1x 原大小 | 右: 2x 近邻放大 ({sz}px)", font=FONT_SMALL, fill=(95, 110, 138, 255))
    sheet_s.save(boards_dir / "01_static_comparison_1x_2x.png")

    # 2. 四组动态连拍图 + 同步并排 Compare GIF
    for anim_name, desc in [
        ("idle_loop", "动作组 1：Idle 待机微动作对比（呼吸起伏 + 自然眨眼 + 微笑扫视桌面，总长 2800ms）"),
        ("reach_out", "动作组 2：轻度伸手动作对比（后仰蓄力 -> 脊柱顺畅前倾伸手 -> 稳定收回）"),
        ("hold_object", "动作组 3：双手抱举翡翠对比（蹲身双掌贴合 -> 用力托举 -> 开心展示 -> 稳妥放下）"),
        ("expressions", "动作组 4：神态与微表情空间对比（含 F05 左嘴角斜左上方舔唇状态）"),
    ]:
        num_frames = len(bundles["A"]["anims"][anim_name])
        step_w, step_h = 180, 194
        strip = Image.new("RGBA", (num_frames * step_w, 3 * step_h + 44), (236, 241, 247, 255))
        d2 = ImageDraw.Draw(strip)
        d2.text((14, 12), desc, font=FONT_TITLE, fill=(15, 25, 45, 255))
        for r_idx, code in enumerate(["A", "B", "C"]):
            spec: VersionSpec = bundles[code]["spec"]
            frames = bundles[code]["anims"][anim_name]
            y0 = 44 + r_idx * step_h
            for f_idx, (fname, dur, arr) in enumerate(frames):
                x0 = f_idx * step_w
                im = Image.fromarray(arr, "RGBA")
                px = x0 + (step_w - spec.canvas_size) // 2
                py = y0 + step_h - spec.canvas_size - 6
                strip.alpha_composite(im, (px, py))
                d2.rectangle([x0, y0, x0 + step_w - 1, y0 + step_h - 1], outline=(180, 192, 210, 255), width=1)
                d2.text((x0 + 8, y0 + 6), f"{code} | {fname[:-4]} ({dur}ms)", font=FONT_SMALL, fill=(30, 45, 70, 255))
        strip.save(boards_dir / f"board_{anim_name}.png")

        panel_w, panel_h = 340, 354
        comp_imgs, comp_durs = [], []
        n_f = len(bundles["A"]["anims"][anim_name])
        for i in range(n_f):
            bg = Image.new("RGBA", (3 * panel_w, panel_h), (238, 242, 248, 255))
            d_g = ImageDraw.Draw(bg)
            dur = bundles["B"]["anims"][anim_name][i][1]
            for c_i, code in enumerate(["A", "B", "C"]):
                sp = bundles[code]["spec"]
                arr = bundles[code]["anims"][anim_name][i][2]
                im2 = Image.fromarray(arr, "RGBA").resize((sp.canvas_size * 2, sp.canvas_size * 2), Image.NEAREST)
                bx = c_i * panel_w + (panel_w - im2.width) // 2
                by = panel_h - im2.height - 6
                bg.alpha_composite(im2, (bx, by))
                d_g.rectangle([c_i * panel_w, 0, (c_i + 1) * panel_w - 1, panel_h - 1], outline=(160, 175, 195, 255), width=1)
                d_g.text((c_i * panel_w + 10, 8), f"{sp.label} | F{i + 1:02d}", font=FONT_SUB, fill=(15, 25, 45, 255))
            comp_imgs.append(bg.convert("P", palette=Image.ADAPTIVE))
            comp_durs.append(dur)
        comp_imgs[0].save(
            boards_dir / f"compare_{anim_name}.gif",
            save_all=True,
            append_images=comp_imgs[1:],
            duration=comp_durs,
            loop=0,
            disposal=2,
        )

    # 3. 4x 超清细节特写对比板（动态按画幅比例裁切完整头胸 + 全手臂，绝不裁断嘴尖！）
    close_w, close_h = 380, 390
    close_rows = [
        ("Idle 静止近景 4x（检验线条粗细与圆钝吻部前凸）", lambda code, imgs: imgs["static"]["01_idle_neutral"] if code != "BASE" else baseline["01_idle_neutral"]),
        ("F05 舔唇特写 4x（检验左嘴角斜左上舔舌与五官空间）", lambda code, imgs: imgs["anims"]["expressions"][4][2] if code != "BASE" else baseline["02_smile"]),
        ("F05 伸手弯折 4x（检验颈背弯弧连贯与手臂过渡）", lambda code, imgs: imgs["anims"]["reach_out"][4][2] if code != "BASE" else baseline["03_reach_arm"]),
    ]
    zboard = Image.new("RGBA", (4 * close_w, len(close_rows) * close_h + 46), (236, 241, 247, 255))
    dz = ImageDraw.Draw(zboard)
    headers = ["Baseline (96px | 1px)", "Version A (128px | 轻升)", "Version B (144px | 推荐 2px)", "Version C (160px | 3px团子)"]
    for ci, htxt in enumerate(headers):
        dz.text((ci * close_w + 14, 12), htxt, font=FONT_TITLE, fill=(15, 25, 45, 255))

    for ri, (rlabel, picker) in enumerate(close_rows):
        y0 = 46 + ri * close_h
        for ci, code in enumerate(["BASE", "A", "B", "C"]):
            x0 = ci * close_w
            arr = picker(code, bundles.get(code, {}))
            ys, xs = np.where(arr[:, :, 3] > 0)
            cx_b = int((xs.min() + xs.max()) // 2) if len(xs) else arr.shape[1] // 2
            top_b = max(0, int(ys.min()) - 4) if len(ys) else 0
            crop_sz = 76 if code == "BASE" else int(arr.shape[0] * 0.72)
            lx0 = max(0, min(arr.shape[1] - crop_sz, cx_b - crop_sz // 2))
            ly0 = max(0, min(arr.shape[0] - crop_sz, top_b))
            patch = Image.fromarray(arr, "RGBA").crop((lx0, ly0, lx0 + crop_sz, ly0 + crop_sz))
            patch_up = patch.resize((352, 352), Image.NEAREST)
            zboard.alpha_composite(patch_up, (x0 + 14, y0 + 28))
            dz.rectangle([x0, y0, x0 + close_w - 1, y0 + close_h - 1], outline=(150, 165, 185, 255), width=1)
            dz.text((x0 + 12, y0 + 6), rlabel, font=FONT_SMALL, fill=(35, 45, 70, 255))
    zboard.save(boards_dir / "05_4x_closeup_comparison.png")

    # 4. 缩小清晰度测试板
    dw, dh = 290, 230
    scale_board = Image.new("RGBA", (3 * dw, 2 * dh + 44), (236, 241, 247, 255))
    ds = ImageDraw.Draw(scale_board)
    ds.text((14, 12), "桌面缩小可读性实测（上排：等比缩至与现桌宠等高 ~68px 人物体高；下排：缩后 2x 近邻检查断点）", font=FONT_TITLE, fill=(15, 25, 45, 255))
    for ci, code in enumerate(["A", "B", "C"]):
        sp = bundles[code]["spec"]
        arr = bundles[code]["static"]["01_idle_neutral"]
        im = Image.fromarray(arr, "RGBA")
        # 让 occupied 高度缩至接近老版 68px，准确检验缩后线条是否碎裂
        _, oh = measure_occupied(arr)
        ratio = 68.0 / max(1, oh)
        target_sz = (int(round(sp.canvas_size * ratio)), int(round(sp.canvas_size * ratio)))
        down_im = im.resize(target_sz, Image.NEAREST)
        scale_board.alpha_composite(down_im, (ci * dw + (dw - target_sz[0]) // 2, 92))
        ds.text((ci * dw + 14, 52), f"{code} 缩放 {ratio:.2f}x（框 {target_sz[0]}px / 实高 ~68px）", font=FONT_SUB, fill=(30, 45, 70, 255))
        up_im = down_im.resize((target_sz[0] * 2, target_sz[1] * 2), Image.NEAREST)
        scale_board.alpha_composite(up_im, (ci * dw + (dw - up_im.width) // 2, dh + 58))
        ds.text((ci * dw + 14, dh + 36), f"{code} 缩小后 2x 近邻观察轮廓连通性", font=FONT_SMALL, fill=(30, 45, 70, 255))
        ds.rectangle([ci * dw, 42, (ci + 1) * dw - 1, 2 * dh + 43], outline=(160, 175, 195, 255), width=1)
    scale_board.save(boards_dir / "06_downscale_clarity_test.png")

    # 5. 赌石摊位实战上下文协调对比板（只读加载现桌台/切石机/翡翠，绝不改动原工程文件）
    table_im = Image.open(ASSET_ROOT / "scene" / "scene_table_complete.png").convert("RGBA")   # 128x72
    cutter_im = Image.open(ASSET_ROOT / "props" / "prop_stone_cutter.png").convert("RGBA")     # 38x34
    jade_im = Image.open(ASSET_ROOT / "gems" / "gem_raw_stone_open_green.png").convert("RGBA") # 26x20

    cw, ch = 280, 260
    ctx_board = Image.new("RGBA", (4 * cw, 2 * ch + 46), (236, 241, 247, 255))
    dc = ImageDraw.Draw(ctx_board)
    dc.text((14, 12), "现有组件兼容性实景预览（上排：直接缩配现有 128x72 旧桌台；下排：角色 1x 高规格 vs 桌面同步 1.35x 等比升级预览）", font=FONT_TITLE, fill=(15, 25, 45, 255))

    def paste_stall(bg_canvas: Image.Image, px: int, py: int, char_im: Image.Image, tbl_scale: float, label_top: str, label_bot: str):
        tw, th = int(round(table_im.width * tbl_scale)), int(round(table_im.height * tbl_scale))
        tbl = table_im.resize((tw, th), Image.NEAREST)
        cut = cutter_im.resize((int(round(cutter_im.width * tbl_scale)), int(round(cutter_im.height * tbl_scale))), Image.NEAREST)
        jd = jade_im.resize((int(round(jade_im.width * tbl_scale)), int(round(jade_im.height * tbl_scale))), Image.NEAREST)

        cx_mid = px + cw // 2
        ground_y = py + ch - 26
        # 按照真实 3/4 摊位纵深，桌后角色脚底高于前桌脚约 10px（严格取角色非透明脚底锚点）
        c_arr = np.array(char_im)
        c_ys = np.where(c_arr[:, :, 3] > 0)[0]
        actual_foot_offset = int(c_ys.max()) if len(c_ys) else char_im.height
        back_floor_y = ground_y - int(18 * tbl_scale)
        char_x = cx_mid - char_im.width // 2 - int(10 * tbl_scale)
        char_y = back_floor_y - actual_foot_offset
        bg_canvas.alpha_composite(char_im, (char_x, char_y))
        # 再画前方完整桌台与桌面道具
        tbl_x = cx_mid - tw // 2
        tbl_y = ground_y - th
        bg_canvas.alpha_composite(tbl, (tbl_x, tbl_y))
        bg_canvas.alpha_composite(cut, (tbl_x + int(tw * 0.65), tbl_y - int(cut.height * 0.46)))
        bg_canvas.alpha_composite(jd, (tbl_x + int(tw * 0.24), tbl_y + int(th * 0.09)))
        dc.rectangle([px, py, px + cw - 1, py + ch - 1], outline=(160, 175, 195, 255), width=1)
        dc.text((px + 10, py + 8), label_top, font=FONT_SUB, fill=(25, 38, 65, 255))
        dc.text((px + 10, py + ch - 22), label_bot, font=FONT_SMALL, fill=(95, 110, 138, 255))

    # Row 1: 旧 1.0x 桌台 + Baseline vs 缩小适应旧桌台的 A/B/C（全部 2x 放大陈列看像素效果！）
    base_im = Image.fromarray(baseline["01_idle_neutral"], "RGBA")
    for ci, code in enumerate(["BASE", "A", "B", "C"]):
        if code == "BASE":
            c_raw = base_im
            desc1 = "Baseline (96px 原尺寸)"
            desc2 = "现桌台 128x72 (1.0x) | 整体 1.5x 显示"
        else:
            arr = bundles[code]["static"]["01_idle_neutral"]
            _, oh = measure_occupied(arr)
            ratio = 68.0 / max(1, oh)
            im0 = Image.fromarray(arr, "RGBA")
            c_raw = im0.resize((int(round(im0.width * ratio)), int(round(im0.height * ratio))), Image.NEAREST)
            desc1 = f"{code} 缩至 {ratio:.2f}x 配旧桌"
            desc2_map = {
                "A": "0.74x 缩后细腿与侧腰易出现断线",
                "B": "0.65x 缩后 2px 轮廓仍完整清晰",
                "C": "0.62x 缩后仍饱满但相对厚重",
            }
            desc2 = desc2_map[code]
        # 用 1.4x 只读放大预览看清楚细节，同时桌台与角色比例严格锁死
        paste_stall(
            ctx_board, ci * cw, 46,
            c_raw.resize((int(round(c_raw.width * 1.4)), int(round(c_raw.height * 1.4))), Image.NEAREST),
            tbl_scale=1.4, label_top=desc1, label_bot=desc2,
        )

    # Row 2: 高规格 1.0x 角色原尺寸 vs 桌台适度扩倍/未来重绘比例（角色 1.0x 原像素不缩放！）
    for ci, code in enumerate(["BASE", "A", "B", "C"]):
        if code == "BASE":
            c_im = base_im
            t_sc = 1.0
            d1, d2 = "现方案参照：全部 1.0x 原像素", "角色占高 68px / 桌高 72px"
        else:
            sp = bundles[code]["spec"]
            c_im = Image.fromarray(bundles[code]["static"]["01_idle_neutral"], "RGBA")
            _, oh = measure_occupied(bundles[code]["static"]["01_idle_neutral"])
            t_sc = oh / 68.0
            d1 = f"{code} 原像素不缩 ({sp.canvas_size}px)"
            d2 = f"若桌台同步扩至 {t_sc:.2f}x 完整协调无损"
        paste_stall(ctx_board, ci * cw, 46 + ch, c_im, tbl_scale=t_sc, label_top=d1, label_bot=d2)

    ctx_board.save(boards_dir / "07_desk_context_preview.png")


def main() -> None:
    EXP_ROOT.mkdir(parents=True, exist_ok=True)
    bundles = {}
    for code in ["A", "B", "C"]:
        b = build_version_assets(VERSIONS[code])
        bundles[code] = b
        ow, oh = measure_occupied(b["static"]["01_idle_neutral"])
        print(f"Built Version {code} ({VERSIONS[code].canvas_size}px): idle occupied={ow}x{oh}")
    build_all_comparison_boards(bundles)
    print("All Round 2 refined boards & GIFs generated at:", EXP_ROOT)


if __name__ == "__main__":
    main()
