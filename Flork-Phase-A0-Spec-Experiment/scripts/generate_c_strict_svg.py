# -*- coding: utf-8 -*-
"""
Phase A0 返修验证：严格依照 C:\\Users\\ASUS\\Desktop\\flork\\老板本体\\flork.svg 形象重绘 C 版（160x160 | 3px 粗线表现力）
核心原则：
  1. 完整固定原 C 版的 160x160 画幅、约 86~90px 躯干实体尺寸与饱满 3px 粗线像素表现力（#18181b 零灰边离散轮廓）。
  2. 严格还原 flork.svg 几何设计语言：
     - 柔和拱顶 + 左侧长斜弧后背
     - 右侧紧凑小巧的前额唇檐台阶（不再过度前伸成尖鸭嘴/食蚁兽鼻）
     - 几乎笔直微微外扩的右侧躯干壁与平直/微钝底缘（去除臃肿蛋肚形变）
     - 超长水平死鱼眼口缝 + 较高宽距呆萌豆眼（~5x5 去角圆豆）
     - 置于身体外侧自然斜垂的细巧双臂 + 清晰三指小手
     - 略微外撇站立的细长双腿 + 向外撇出的平实鞋尖
  3. 所有动态帧（待机/伸手/举石/表情）只在合理肢体与微脊柱幅度内运动，严格维持原设计造型不走样。
"""
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

EXP_ROOT = Path(r"C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment")
SVG_PATH = Path(r"c:/Users/ASUS/Desktop/flork/老板本体/flork.svg")
ASSET_ROOT = Path(r"c:/Users/ASUS/Desktop/flork/pixel_assets")
OLD_C_DIR = EXP_ROOT / "version_C_160"
OUT_DIR = EXP_ROOT / "version_C_strict_svg_160"

OUTLINE = (24, 24, 27, 255)      # #18181b 纯粹主轮廓
WHITE = (255, 255, 255, 255)
SHADE = (229, 234, 241, 255)
TONGUE_LIGHT = (251, 113, 133, 255)
TONGUE_DARK = (225, 29, 72, 255)
GEM_DARK = (21, 128, 61, 255)
GEM_MID = (34, 197, 94, 255)
GEM_BRIGHT = (134, 239, 172, 255)
STONE_DARK = (71, 85, 105, 255)
STONE_MID = (100, 116, 139, 255)
STONE_LIGHT = (148, 163, 184, 255)


def load_cjk_font(size: int = 14, bold: bool = False):
    for fp in [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\Deng.ttf",
    ]:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


FONT_TITLE = load_cjk_font(16, bold=True)
FONT_SUB = load_cjk_font(13, bold=True)
FONT_SMALL = load_cjk_font(12, bold=False)


# -------------------- 几何与严格离散像素光栅化 --------------------

def cubic_bezier(p0, p1, p2, p3, n: int = 44):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1.0 - t
        x = (mt**3)*p0[0] + 3*(mt**2)*t*p1[0] + 3*mt*(t**2)*p2[0] + (t**3)*p3[0]
        y = (mt**3)*p0[1] + 3*(mt**2)*t*p1[1] + 3*mt*(t**2)*p2[1] + (t**3)*p3[1]
        pts.append((x, y))
    return pts


def quad_bezier(p0, p1, p2, n: int = 24):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1.0 - t
        pts.append((mt*mt*p0[0] + 2*mt*t*p1[0] + t*t*p2[0], mt*mt*p0[1] + 2*mt*t*p1[1] + t*t*p2[1]))
    return pts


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


def dense_walk(pts: list[tuple[float, float]], step: float = 0.25) -> list[tuple[float, float]]:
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


def draw_stroke_bold(canvas: np.ndarray, pts: list[tuple[float, float]], width_mode: str = "3px", color=OUTLINE) -> None:
    """
    严格无抗锯齿像素画线：
    - "3px": 圆角 3x3（去四角形成稳定 3px 线，用于主肢体、双腿和嘴线，完美对齐 C 版量感）
    - "2px": 严格 2x2 块滑移（用于精细三指手指分叉，清晰分开不粘连成黑团）
    - "3bar_flat": 严格等高 3px 水平直条（用于中性平嘴，绝对齐整无毛刺）
    """
    h, w = canvas.shape[:2]
    dense = dense_walk(pts, step=0.25)
    if width_mode == "3bar_flat":
        iy_fixed = int(round(pts[0][1]))
        x0 = int(round(min(p[0] for p in pts)))
        x1 = int(round(max(p[0] for p in pts)))
        for px in range(max(0, x0), min(w, x1 + 1)):
            for py in (iy_fixed - 1, iy_fixed, iy_fixed + 1):
                if 0 <= py < h:
                    canvas[py, px] = color
        return
    elif width_mode == "2px":
        for x, y in dense:
            ix = int(math.floor(x + 1e-4))
            iy = int(math.floor(y + 1e-4))
            for dy in (0, 1):
                for dx in (0, 1):
                    px, py = ix + dx, iy + dy
                    if 0 <= px < w and 0 <= py < h:
                        canvas[py, px] = color
        return
    elif width_mode == "1px":
        for x, y in dense:
            px, py = int(round(x)), int(round(y))
            if 0 <= px < w and 0 <= py < h:
                canvas[py, px] = color
        return
    else:  # "3px"
        for x, y in dense:
            ix, iy = int(round(x)), int(round(y))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if abs(dx) == 1 and abs(dy) == 1:
                        continue
                    px, py = ix + dx, iy + dy
                    if 0 <= px < w and 0 <= py < h:
                        canvas[py, px] = color


def draw_disk(canvas: np.ndarray, cx: float, cy: float, radius: float, color=OUTLINE) -> None:
    h, w = canvas.shape[:2]
    r_c = int(math.ceil(radius + 0.5))
    icx, icy = int(round(cx)), int(round(cy))
    r2 = radius * radius + 0.12
    for dy in range(-r_c, r_c + 1):
        for dx in range(-r_c, r_c + 1):
            if dx*dx + dy*dy <= r2:
                px, py = icx + dx, icy + dy
                if 0 <= px < w and 0 <= py < h:
                    canvas[py, px] = color


def draw_eye_c(canvas: np.ndarray, cx: float, cy: float, mode: str = "open") -> None:
    """5x5 去四角圆润大豆眼，对齐 C 版视觉张力与 flork.svg 位置特征。"""
    h, w = canvas.shape[:2]
    icx, icy = int(round(cx)), int(round(cy))
    if mode == "open":
        x0, y0 = icx - 2, icy - 2
        for yy in range(y0, y0 + 5):
            for xx in range(x0, x0 + 5):
                if (xx in (x0, x0 + 4)) and (yy in (y0, y0 + 4)):
                    continue
                if 0 <= xx < w and 0 <= yy < h:
                    canvas[yy, xx] = OUTLINE
    elif mode == "half":
        for yy in range(icy, icy + 2):
            for xx in range(icx - 3, icx + 4):
                if 0 <= xx < w and 0 <= yy < h:
                    canvas[yy, xx] = OUTLINE
    elif mode == "closed":
        pts = quad_bezier((icx - 3, icy), (icx, icy + 1.5), (icx + 3, icy), 14)
        draw_stroke_bold(canvas, pts, "2px", OUTLINE)
    elif mode == "happy_arc":
        pts = quad_bezier((icx - 3.5, icy + 1.5), (icx, icy - 2.8), (icx + 3.5, icy + 1.5), 16)
        draw_stroke_bold(canvas, pts, "2px", OUTLINE)
    elif mode == "wink_left_squint":
        p1 = quad_bezier((icx - 3.5, icy - 2.6), (icx, icy - 0.5), (icx + 3, icy), 10)
        p2 = quad_bezier((icx + 3, icy), (icx, icy + 0.5), (icx - 3.5, icy + 2.6), 10)
        draw_stroke_bold(canvas, p1, "2px", OUTLINE)
        draw_stroke_bold(canvas, p2, "2px", OUTLINE)


def draw_gem_prop(canvas: np.ndarray, cx: float, cy: float, radius: float = 13.5) -> None:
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
            nx, ny = dx / radius, dy / (radius * 0.86)
            if nx*nx + ny*ny <= 1.0 + 0.08 * math.sin(math.atan2(dy, dx) * 3.0):
                stone_mask[py, px] = True
            gx, gy = (dx - radius*0.04) / (radius*0.56), (dy - radius*0.08) / (radius*0.48)
            if gx*gx + gy*gy <= 1.0:
                jade_mask[py, px] = True
    outer = morph_dilate4(stone_mask)
    inner = morph_erode4(stone_mask)
    rim = outer & (~inner)
    fill = outer & (~rim)
    for y, x in zip(*np.where(fill)):
        dy, dx = y - icy, x - icx
        canvas[y, x] = STONE_LIGHT if dy + dx*0.5 < -radius*0.25 else (STONE_DARK if dy > radius*0.35 else STONE_MID)
    for y, x in zip(*np.where(jade_mask)):
        dy, dx = y - icy, x - icx
        if (dx + radius*0.1)**2 + (dy + radius*0.05)**2 < (radius*0.24)**2:
            canvas[y, x] = GEM_BRIGHT
        elif dy > radius*0.18:
            canvas[y, x] = GEM_DARK
        else:
            canvas[y, x] = GEM_MID
    canvas[rim] = OUTLINE


# -------------------- 严格映射 flork.svg 矢量核心参数至 160x160 --------------------

SVG_SCALE = 1.15
SVG_OX = 80.0 - 69.0 * SVG_SCALE      # ~ 0.65 (使 01_BODY 水平自然居中)
SVG_FOOT_Y = 142.0                     # 固定对齐原 C 版 anchor_y = 142
SVG_OY = SVG_FOOT_Y - 119.23 * SVG_SCALE


def svg_pt(sx: float, sy: float) -> tuple[float, float]:
    return (SVG_OX + sx * SVG_SCALE, SVG_OY + sy * SVG_SCALE)


def render_strict_svg_c(
    lean_top_x: float = 0.0,     # 头部顺畅前倾 px（仅轻微前探，严守原造型不走样）
    breath_y: float = 0.0,       # 轻呼吸顶部起伏 px（+往上抬）
    squash_w: float = 0.0,       # 极轻微弹性微宽 px
    crouch_y: float = 0.0,       # 抱物蹲身臀线下沉 px（双脚锚点 y=142 不动）
    eye_dx: float = 0.0,
    eye_dy: float = 0.0,
    left_eye: str = "open",
    right_eye: str = "open",
    mouth_mode: str = "neutral", # neutral / smile / tongue_lick
    arm_pose: str = "svg_rest",  # svg_rest / sway / reach_mid / reach_full / hold_grab / hold_present
    reach_t: float = 0.0,
    gem_dy: float = 0.0,
) -> np.ndarray:
    """
    严格按 C:\\Users\\ASUS\\Desktop\\flork\\老板本体\\flork.svg 几何设计重绘 160x160 像素序列（固定 C 版 3px 风格线条与体量）。
    """
    S = 160
    canvas = np.zeros((S, S, 4), dtype=np.uint8)

    def deform(sx: float, sy: float) -> tuple[float, float]:
        # y=92.8 是躯干下摆（靠近髋根），y=16.8 是头顶；按高度归一化算柔性位移
        u = max(0.0, min(1.0, (92.8 - sy) / 76.0))
        x, y = svg_pt(sx, sy)
        # 蹲身下沉 & 轻微横向挤宽
        x += squash_w * (1.0 - 0.6 * u) * (1.0 if sx > 69.0 else -1.0)
        x += lean_top_x * (u ** 1.35)
        y += crouch_y * (0.85 - 0.25 * u) - breath_y * (u ** 1.1)
        return (x, y)

    # 1. 严格还原 flork.svg 01_BODY 三段 Cubic Bezier + 右侧直壁 + 平整微钝底缘！
    # SVG 原始 path6 绝对坐标：
    # P0 = (40.633664, 92.227724)
    # C1: P0 -> C(40.408425, 53.222156), (43.3, 45.0? -> 实际 d 参数 C 40.408425,53.222156  44.378093,43.530879  47.316833,36.356436)
    # 等等！严格复用 SVG 原 path6 精确贝塞尔控制点：
    # seg1: (40.6337, 92.2277) .. (40.4084, 53.2222) .. (44.3781, 43.5309) .. (47.3168, 36.3564)
    # seg2: (47.3168, 36.3564) .. (50.2556, 29.1820) .. (57.2052, 22.5220) .. (64.6931, 19.5149)
    # seg3: (64.6931, 19.5149) .. (73.2932, 16.0610) .. (83.8652, 15.8686) .. (92.4951, 19.2475)
    # seg4: (92.4951, 19.2475) .. (96.4865, 20.8103) .. (99.2966, 24.3182) .. (100.7822, 28.0693)
    # seg5: (100.7822, 28.0693) .. (101.9634, 31.0519) .. (100.7822, 37.6931) .. (100.7822, 37.6931)
    # jaw_step: -> (94.9010, 37.4257)
    # right_wall: -> (97.5743, 93.0297) -> bottom hem back to (40.6337, 92.2277)
    poly_pts = []
    segs_c = [
        ((40.6337, 92.2277), (40.4084, 53.2222), (44.3781, 43.5309), (47.3168, 36.3564)),
        ((47.3168, 36.3564), (50.2556, 29.1820), (57.2052, 22.5220), (64.6931, 19.5149)),
        ((64.6931, 19.5149), (73.2932, 16.0610), (83.8652, 15.8686), (92.4951, 19.2475)),
        ((92.4951, 19.2475), (96.4865, 20.8103), (99.2966, 24.3182), (100.7822, 28.0693)),
        ((100.7822, 28.0693), (101.9634, 31.0519), (101.40, 35.80), (100.7822, 37.6931)),
    ]
    for p0, p1, p2, p3 in segs_c:
        for sx, sy in cubic_bezier(p0, p1, p2, p3, n=36):
            poly_pts.append(deform(sx, sy))

    # 小唇檐向内水平收进 (100.78, 37.69) -> (94.90, 37.43) -> 笔直略外扩右体壁 -> (97.57, 92.8)
    for k in range(1, 12):
        t = k / 12.0
        poly_pts.append(deform(100.7822 + (94.9010 - 100.7822)*t, 37.6931 + (37.4257 - 37.6931)*t))
    for k in range(1, 36):
        t = k / 36.0
        poly_pts.append(deform(94.9010 + (97.5743 - 94.9010)*t, 37.4257 + (92.80 - 37.4257)*t))
    # 平直清晰下摆（带极微 1px 像素友好柔和度，保留原 SVG 平底盒感特色，绝不做成丸子圆弧）
    for k in range(1, 36):
        t = k / 36.0
        poly_pts.append(deform(97.5743 + (40.6337 - 97.5743)*t, 92.80 + (92.2277 - 92.80)*t))

    mask_im = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask_im).polygon([(round(x), round(y)) for x, y in poly_pts], fill=255)
    raw_mask = np.array(mask_im) > 127

    # 固定 C 版黄金厚实 3px 外轮廓规则：outer=dilate4 & ~erode8
    outer = morph_dilate4(raw_mask)
    inner = morph_erode8(raw_mask)
    border_mask = outer & (~inner)
    fill_mask = outer & (~border_mask)

    # 2. 先绘制双脚（严格还原 flork.svg 微外撇斜细腿 + 外向脚掌，脚底锁死 y=142）
    l_hip = deform(56.14, 92.6)
    l_knee = (l_hip[0] - 3.2 - crouch_y * 0.25, (l_hip[1] + SVG_FOOT_Y) * 0.52)
    l_ank = svg_pt(50.79, 119.23)
    l_toe = (l_ank[0] + 6.5, l_ank[1])  # 原 flork.svg 左脚向右外？看图 scratch/flork_svg_exact.png! 留意方向！
    # 检查 flork.svg path11：50.79,119.23 h 5.61 -> 左脚脚尖向 RIGHT(内/前)! 右脚 87.95,118.69 h 7.22 -> 右脚脚尖也向 RIGHT(与人物 45°/3/4 朝向右一致!)
    # 这才是 flork.svg 双脚同朝右看的经典设计细节!!
    r_hip = deform(83.67, 92.6)
    r_knee = (r_hip[0] + 2.4 + crouch_y * 0.20, (r_hip[1] + SVG_FOOT_Y) * 0.52)
    r_ank = svg_pt(87.95, 118.69)
    r_toe = (r_ank[0] + 7.6, r_ank[1])

    draw_stroke_bold(canvas, quad_bezier(l_hip, l_knee, l_ank, 18), "3px", OUTLINE)
    draw_stroke_bold(canvas, [l_ank, l_toe], "2px", OUTLINE)
    # 把脚掌竖直厚加 1px 成实心小鞋尖，与 svg 一致
    draw_stroke_bold(canvas, [(l_ank[0], l_ank[1] + 1), (l_toe[0] - 1, l_toe[1] + 1)], "2px", OUTLINE)

    draw_stroke_bold(canvas, quad_bezier(r_hip, r_knee, r_ank, 18), "3px", OUTLINE)
    draw_stroke_bold(canvas, [r_ank, r_toe], "2px", OUTLINE)
    draw_stroke_bold(canvas, [(r_ank[0], r_ank[1] + 1), (r_toe[0] - 1, r_toe[1] + 1)], "2px", OUTLINE)

    # 3. 确定肩部关节坐标（双臂将在第6步统一依前后层逻辑精绘，确保动作可读性与零穿模）
    l_sh = deform(43.84, 44.64)
    r_sh = deform(96.24, 45.71)

    # 4. 填充躯干纯白主色 + 3px 黑框（完美盖住腿根与臂根接缝）
    canvas[fill_mask] = WHITE
    canvas[border_mask] = OUTLINE
    # 极克制底缘 1px 微淡阴影承重感（保留 C 版表现力但不抢白色质感）
    ys_f, _ = np.where(fill_mask)
    if len(ys_f):
        fb = int(ys_f.max())
        sh = fill_mask.copy()
        sh[:max(0, fb - 1), :] = False
        canvas[sh] = SHADE

    # 5. 绘制严格匹配 flork.svg 比例的超长水平死鱼嘴 & 高位宽距双眼！
    # 原 SVG: 嘴 (56.94, 36.89) -> 顺滑接入右侧唇檐内侧 (98.8, 37.3)
    m_l = deform(56.94, 37.0)
    m_r = deform(98.80, 37.2)
    if mouth_mode == "neutral":
        draw_stroke_bold(canvas, [m_l, m_r], "3bar_flat", OUTLINE)
    elif mouth_mode == "smile":
        pts_m = quad_bezier((m_l[0], m_l[1] - 1.5), ((m_l[0] + m_r[0]) * 0.52, m_l[1] + 4.8), (m_r[0] - 1.8, m_r[1] - 1.2), 26)
        draw_stroke_bold(canvas, pts_m, "3px", OUTLINE)
    elif mouth_mode == "tongue_lick":
        # 认真时嘴微抿 + 左嘴角斜左上方舔唇（舌尖与左侧面框之间保留清晰白色脸颊间隙！）
        pts_m = quad_bezier((m_l[0] + 1.5, m_l[1] + 0.5), ((m_l[0] + m_r[0]) * 0.52, m_l[1] + 1.8), (m_r[0] - 2.0, m_r[1] - 0.4), 24)
        draw_stroke_bold(canvas, pts_m, "3px", OUTLINE)
        t_base = (m_l[0] + 5.2, m_l[1] + 0.2)
        t_tip = (t_base[0] - 5.2, t_base[1] - 5.4)
        t_pts = quad_bezier(t_base, (t_base[0] - 2.8, t_base[1] - 0.6), t_tip, 18)
        for px_o, py_o in t_pts:
            draw_disk(canvas, px_o, py_o, 2.2, OUTLINE)
        for px_o, py_o in t_pts:
            draw_disk(canvas, px_o, py_o, 1.35, TONGUE_LIGHT)
        draw_disk(canvas, t_tip[0], t_tip[1], 1.1, TONGUE_DARK)

    # 双眼：原 SVG cx=69.24/cy=31.68 与 cx=91.56/cy=31.41
    el = deform(69.24, 31.55)
    er = deform(91.56, 31.40)
    draw_eye_c(canvas, el[0] + eye_dx, el[1] + eye_dy, left_eye)
    draw_eye_c(canvas, er[0] + eye_dx, er[1] + eye_dy, right_eye)

    # 6. 绘制标志性身体外侧细棒双臂与清晰三指小手！
    def draw_hand_3fingers(wrist: tuple[float, float], dir_angle_deg: float, spread_deg: float = 28.0, flen: float = 6.2):
        for off in (-spread_deg, 0.0, spread_deg):
            ang = math.radians(dir_angle_deg + off)
            tip = (wrist[0] + math.cos(ang) * flen, wrist[1] + math.sin(ang) * flen)
            draw_stroke_bold(canvas, [wrist, tip], "2px", OUTLINE)

    if arm_pose == "svg_rest":
        # 严格还原 flork.svg 两侧斜向下伸出的棒臂与朝外下三指手！
        l_hand = deform(28.34, 76.19)
        r_hand = deform(110.67, 72.18)
        draw_stroke_bold(canvas, [l_sh, l_hand], "3px", OUTLINE)
        draw_hand_3fingers(l_hand, dir_angle_deg=110.0, spread_deg=34.0, flen=6.4)
        draw_stroke_bold(canvas, [r_sh, r_hand], "3px", OUTLINE)
        draw_hand_3fingers(r_hand, dir_angle_deg=55.0, spread_deg=35.0, flen=6.2)
    elif arm_pose == "sway":
        l_hand = deform(27.0, 74.5)
        r_hand = deform(112.2, 70.5)
        draw_stroke_bold(canvas, quad_bezier(l_sh, ((l_sh[0]+l_hand[0])*0.5 - 1.5, (l_sh[1]+l_hand[1])*0.5), l_hand, 16), "3px", OUTLINE)
        draw_hand_3fingers(l_hand, dir_angle_deg=105.0, spread_deg=34.0, flen=6.4)
        draw_stroke_bold(canvas, quad_bezier(r_sh, ((r_sh[0]+r_hand[0])*0.5 + 1.5, (r_sh[1]+r_hand[1])*0.5), r_hand, 16), "3px", OUTLINE)
        draw_hand_3fingers(r_hand, dir_angle_deg=50.0, spread_deg=35.0, flen=6.2)
    elif arm_pose in ("reach_mid", "reach_full"):
        # 左臂微向后平衡，右臂向右前高抬伸展并清晰张开三指！
        l_hand = deform(25.5 - 3.5 * reach_t, 76.0 - 2.0 * reach_t)
        draw_stroke_bold(canvas, quad_bezier(l_sh, ((l_sh[0]+l_hand[0])*0.5, (l_sh[1]+l_hand[1])*0.5), l_hand, 16), "3px", OUTLINE)
        draw_hand_3fingers(l_hand, dir_angle_deg=118.0, spread_deg=34.0, flen=6.2)

        r_target_x = r_sh[0] + 15.0 + 21.0 * reach_t
        r_target_y = r_sh[1] + 24.0 * (1.0 - reach_t) - 6.0 * reach_t
        r_ctrl = ((r_sh[0] + r_target_x)*0.5, r_sh[1] + 8.0 * (1.0 - reach_t))
        draw_stroke_bold(canvas, quad_bezier(r_sh, r_ctrl, (r_target_x, r_target_y), 20), "3px", OUTLINE)
        draw_hand_3fingers((r_target_x, r_target_y), dir_angle_deg=52.0 - 54.0 * reach_t, spread_deg=30.0, flen=6.4)
    elif arm_pose in ("hold_grab", "hold_present"):
        # 先在右胸外侧绘制完整切石翡翠，再用标志性双长臂从胸前和右肩绕弧稳稳托住左右石壳（左臂自左肩绕过肚子清晰托石）
        body_mid_right = deform(96.2, 58.0)
        gx = body_mid_right[0] + 13.0
        gy = body_mid_right[1] + 8.5 + gem_dy
        l_hand = (gx - 11.2, gy + 3.2)
        r_hand = (gx + 10.5, gy + 4.2)

        l_arm_pts = quad_bezier(l_sh, (l_sh[0] + 12.0, gy + 8.5), l_hand, 26)
        r_arm_pts = quad_bezier(r_sh, (gx + 15.5, gy - 1.5), r_hand, 22)
        draw_gem_prop(canvas, gx, gy, radius=13.0)
        draw_stroke_bold(canvas, l_arm_pts, "3px", OUTLINE)
        draw_stroke_bold(canvas, r_arm_pts, "3px", OUTLINE)
        draw_disk(canvas, l_hand[0], l_hand[1], 1.7, OUTLINE)
        draw_disk(canvas, r_hand[0], r_hand[1], 1.7, OUTLINE)

    return canvas


def build_svg_exact_ref_160() -> np.ndarray:
    """将原始 C:\\Users\\ASUS\\Desktop\\flork\\老板本体\\flork.svg 直接按比例栅格化成 160x160 对照图（无风格改写）。"""
    tree = ET.parse(SVG_PATH)
    root = tree.getroot()
    ns = {"svg": "http://www.w3.org/2000/svg"}
    import re

    W = H = 640
    scale_big = W / 135.46667

    def parse_d(d):
        tokens = re.findall(r"[a-zA-Z]|[-+]?[0-9]*\.?[0-9]+", d)
        i = 0; cmd = ""; cx = cy = sx = sy = 0.0; pts = []
        def nf():
            nonlocal i; v = float(tokens[i]); i += 1; return v
        while i < len(tokens):
            if tokens[i].isalpha():
                cmd = tokens[i]; i += 1
                if cmd in "zZ": pts.append((sx, sy)); cx, cy = sx, sy; continue
            if cmd == "m": cx += nf(); cy += nf(); sx, sy = cx, cy; pts.append((cx, cy)); cmd = "l"
            elif cmd == "M": cx = nf(); cy = nf(); sx, sy = cx, cy; pts.append((cx, cy)); cmd = "L"
            elif cmd == "l": cx += nf(); cy += nf(); pts.append((cx, cy))
            elif cmd == "L": cx = nf(); cy = nf(); pts.append((cx, cy))
            elif cmd == "h": cx += nf(); pts.append((cx, cy))
            elif cmd == "H": cx = nf(); pts.append((cx, cy))
            elif cmd == "v": cy += nf(); pts.append((cx, cy))
            elif cmd == "V": cy = nf(); pts.append((cx, cy))
            elif cmd in ("c", "C"):
                rel = (cmd == "c")
                x1, y1 = nf(), nf(); x2, y2 = nf(), nf(); x3, y3 = nf(), nf()
                if rel: x1 += cx; y1 += cy; x2 += cx; y2 += cy; x3 += cx; y3 += cy
                p0 = (cx, cy)
                for k in range(1, 36):
                    t = k / 36.0; mt = 1 - t
                    pts.append((mt**3*p0[0] + 3*mt**2*t*x1 + 3*mt*t**2*x2 + t**3*x3, mt**3*p0[1] + 3*mt**2*t*y1 + 3*mt*t**2*y2 + t**3*y3))
                cx, cy = x3, y3
            else:
                raise ValueError(f"Unsupported SVG path command: {cmd!r}")
        return [(SVG_OX*4 + x*SVG_SCALE*4, SVG_OY*4 + y*SVG_SCALE*4) for x, y in pts]

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for gid in ["layer7", "layer6", "layer4", "layer5", "layer2", "layer3"]:
        for g in root.findall(".//svg:g", ns):
            if g.attrib.get("id") == gid:
                for el in g:
                    tag = el.tag.split("}")[-1]
                    st = el.attrib.get("style", "")
                    if tag == "path":
                        pts = parse_d(el.attrib["d"])
                        if "fill:#ffffff" in st:
                            dr.polygon(pts, fill=(255, 255, 255, 255))
                        elif "fill:#000000" in st and gid != "layer3":
                            dr.polygon(pts, fill=(24, 24, 27, 255))
                        dr.line(pts, fill=(24, 24, 27, 255), width=max(4, round(1.5875 * SVG_SCALE * 4)))
                    elif tag == "ellipse":
                        cx = SVG_OX*4 + float(el.attrib["cx"])*SVG_SCALE*4
                        cy = SVG_OY*4 + float(el.attrib["cy"])*SVG_SCALE*4
                        rx = (float(el.attrib["rx"]) + 0.8)*SVG_SCALE*4
                        ry = (float(el.attrib["ry"]) + 0.8)*SVG_SCALE*4
                        dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(24, 24, 27, 255))
    return np.array(im.resize((160, 160), Image.LANCZOS))


def save_gif(frames, out_path: Path, scale: int):
    imgs, durs = [], []
    for _, dur, arr in frames:
        h, w = arr.shape[:2]
        bg = Image.new("RGBA", (w, h), (238, 242, 248, 255))
        bg.alpha_composite(Image.fromarray(arr, "RGBA"))
        if scale > 1:
            bg = bg.resize((w * scale, h * scale), Image.NEAREST)
        imgs.append(bg.convert("P", palette=Image.ADAPTIVE))
        durs.append(dur)
    imgs[0].save(out_path, save_all=True, append_images=imgs[1:], duration=durs, loop=0, disposal=2)


def measure_occ(arr: np.ndarray) -> tuple[int, int]:
    ys, xs = np.where(arr[:, :, 3] > 0)
    return (int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)) if len(xs) else (0, 0)


def main():
    (OUT_DIR / "static").mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "anims").mkdir(parents=True, exist_ok=True)
    boards_dir = EXP_ROOT / "boards"
    boards_dir.mkdir(parents=True, exist_ok=True)

    svg_ref_160 = build_svg_exact_ref_160()
    Image.fromarray(svg_ref_160, "RGBA").save(OUT_DIR / "static" / "00_svg_vector_reference_160.png")

    # 1. 静态 4 姿
    static_cfg = {
        "01_idle_neutral": dict(),
        "02_smile": dict(mouth_mode="smile", breath_y=0.6),
        "03_reach_arm": dict(lean_top_x=5.0, arm_pose="reach_full", reach_t=1.0, eye_dx=1.5),
        "04_hold_gem": dict(crouch_y=1.5, mouth_mode="smile", left_eye="happy_arc", right_eye="happy_arc", arm_pose="hold_present", gem_dy=-6.0),
    }
    strict_statics = {}
    for k, kw in static_cfg.items():
        arr = render_strict_svg_c(**kw)
        Image.fromarray(arr, "RGBA").save(OUT_DIR / "static" / f"{k}.png")
        strict_statics[k] = arr

    # 2. 四组严格保形动态序列
    seqs = {
        "idle_loop": [
            ("F01.png", 320, dict()),
            ("F02.png", 260, dict(breath_y=1.2, squash_w=0.6, arm_pose="sway")),
            ("F03.png", 120, dict(breath_y=1.4, squash_w=0.8, left_eye="half", right_eye="half", arm_pose="sway")),
            ("F04.png", 110, dict(breath_y=1.4, squash_w=0.8, left_eye="closed", right_eye="closed", arm_pose="sway")),
            ("F05.png", 420, dict(breath_y=0.4, eye_dx=1.8, eye_dy=0.8)),
            ("F06.png", 380, dict(breath_y=0.2, eye_dx=1.8, eye_dy=0.8, mouth_mode="smile")),
            ("F07.png", 280, dict(breath_y=-0.8, lean_top_x=1.5)),
            ("F08.png", 110, dict(breath_y=-0.9, left_eye="closed", right_eye="closed")),
            ("F09.png", 300, dict(breath_y=-0.3, arm_pose="sway")),
            ("F10.png", 500, dict()),
        ],
        "reach_out": [
            ("F01.png", 150, dict()),
            ("F02.png", 120, dict(lean_top_x=-2.2, arm_pose="svg_rest", eye_dx=0.8)),
            ("F03.png", 110, dict(lean_top_x=1.8, arm_pose="reach_mid", reach_t=0.35, eye_dx=1.2)),
            ("F04.png", 110, dict(lean_top_x=3.8, arm_pose="reach_mid", reach_t=0.72, eye_dx=1.5)),
            ("F05.png", 360, dict(lean_top_x=5.2, arm_pose="reach_full", reach_t=1.0, eye_dx=1.8, eye_dy=0.5)),
            ("F06.png", 130, dict(lean_top_x=3.2, arm_pose="reach_mid", reach_t=0.60, eye_dx=1.2)),
            ("F07.png", 130, dict(lean_top_x=1.2, arm_pose="reach_mid", reach_t=0.22, eye_dx=0.6)),
            ("F08.png", 220, dict()),
        ],
        "hold_object": [
            ("F01.png", 160, dict(crouch_y=2.0, arm_pose="hold_grab", gem_dy=12.0)),
            ("F02.png", 140, dict(crouch_y=3.5, squash_w=1.2, lean_top_x=2.0, eye_dy=1.2, arm_pose="hold_grab", gem_dy=9.0)),
            ("F03.png", 130, dict(crouch_y=2.0, squash_w=0.8, arm_pose="hold_grab", gem_dy=2.0)),
            ("F04.png", 130, dict(crouch_y=0.5, mouth_mode="smile", arm_pose="hold_present", gem_dy=-3.0)),
            ("F05.png", 440, dict(breath_y=1.0, mouth_mode="smile", left_eye="happy_arc", right_eye="happy_arc", arm_pose="hold_present", gem_dy=-6.5)),
            ("F06.png", 220, dict(breath_y=0.8, mouth_mode="smile", arm_pose="hold_present", gem_dy=-5.0)),
            ("F07.png", 140, dict(crouch_y=1.5, arm_pose="hold_grab", gem_dy=3.5)),
            ("F08.png", 180, dict(crouch_y=1.2, arm_pose="hold_grab", gem_dy=10.0)),
        ],
        "expressions": [
            ("F01.png", 320, dict(mouth_mode="neutral")),
            ("F02.png", 380, dict(mouth_mode="smile", breath_y=0.6)),
            ("F03.png", 420, dict(mouth_mode="smile", left_eye="wink_left_squint", right_eye="open", lean_top_x=1.5)),
            ("F04.png", 160, dict(mouth_mode="neutral", left_eye="closed", right_eye="closed")),
            ("F05.png", 520, dict(mouth_mode="tongue_lick", left_eye="half", right_eye="open", eye_dx=1.2, arm_pose="sway")),
            ("F06.png", 320, dict(mouth_mode="neutral")),
        ],
    }

    strict_anims = {}
    for sname, sseq in seqs.items():
        sdir = OUT_DIR / "anims" / sname
        sdir.mkdir(parents=True, exist_ok=True)
        out_frames = []
        for fn, dur, kw in sseq:
            arr = render_strict_svg_c(**kw)
            Image.fromarray(arr, "RGBA").save(sdir / fn)
            out_frames.append((fn, dur, arr))
        save_gif(out_frames, sdir / f"{sname}_1x.gif", scale=1)
        save_gif(out_frames, sdir / f"{sname}_4x.gif", scale=4)
        strict_anims[sname] = out_frames

    # 3. 展板 08：flork.svg 原型 vs 上轮形变版 C vs 严格依 SVG 重绘版 C-SVG (全 4 姿态 1x + 2x 并排比较)
    old_c_statics = {
        k: np.array(Image.open(OLD_C_DIR / "static" / f"{k}.png").convert("RGBA"))
        for k in ["01_idle_neutral", "02_smile", "03_reach_arm", "04_hold_gem"]
    }
    cols = [
        ("原型参考：flork.svg 直接栅格化 (160px)", {k: svg_ref_160 for k in static_cfg}),
        ("上轮试验 C（形变过多对照：圆鼓肚/无外臂）", old_c_statics),
        ("本次严格重绘：C-SVG 版（固定 C 3px 线感 + 忠实 SVG 造型）", strict_statics),
    ]
    cw, ch = 530, 368
    b8 = Image.new("RGBA", (3 * cw, 4 * ch + 48), (236, 241, 247, 255))
    d8 = ImageDraw.Draw(b8)
    for ci, (ctitle, _) in enumerate(cols):
        d8.text((ci * cw + 14, 12), ctitle, font=FONT_TITLE, fill=(15, 25, 45, 255))

    pose_titles = ["姿态 1：基础待机（直壁/小唇檐/外斜三指手）", "姿态 2：微笑神态", "姿态 3：向右前方伸手（三指张开）", "姿态 4：胸前抱举切石翡翠"]
    for ri, pk in enumerate(["01_idle_neutral", "02_smile", "03_reach_arm", "04_hold_gem"]):
        y0 = 48 + ri * ch
        for ci, (_, cdict) in enumerate(cols):
            x0 = ci * cw
            arr = cdict[pk]
            im1 = Image.fromarray(arr, "RGBA")
            im2 = im1.resize((320, 320), Image.NEAREST)
            b8.alpha_composite(im1, (x0 + 16, y0 + ch - 30 - 160))
            b8.alpha_composite(im2, (x0 + 194, y0 + ch - 12 - 320))
            ow, oh = measure_occ(arr)
            d8.rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], outline=(165, 180, 200, 255), width=1)
            tag = pose_titles[ri] if ci != 0 else "flork.svg 原形轮廓基准对照"
            d8.text((x0 + 14, y0 + 8), f"{tag} | 占用 {ow}x{oh}px", font=FONT_SUB, fill=(30, 42, 68, 255))
            d8.text((x0 + 16, y0 + ch - 24), "左: 1x 原像素 | 右: 2x 近邻", font=FONT_SMALL, fill=(95, 110, 138, 255))
    b8.save(boards_dir / "08_c_strict_svg_comparison.png")

    # 4. 展板 09：4x 超清细节特写对照（验证：原 SVG、上轮 C、新 C-SVG 在静态、F05 舔唇、伸手三指、抱玉手部）
    zw, zh = 390, 400
    rows9 = [
        ("Idle 静止 4x：比对头顶弧线、小唇檐与长水平嘴缝", svg_ref_160, old_c_statics["01_idle_neutral"], strict_statics["01_idle_neutral"]),
        ("表情 F05 4x：左嘴角斜左上舔舌 + 5x5 豆眼", svg_ref_160, np.array(Image.open(OLD_C_DIR / "anims" / "expressions" / "F05.png")), strict_anims["expressions"][4][2]),
        ("伸手 F05 4x：外侧三指手掌伸展 + 忠实躯干不歪肚", svg_ref_160, np.array(Image.open(OLD_C_DIR / "anims" / "reach_out" / "F05.png")), strict_anims["reach_out"][4][2]),
        ("抱玉 F05 4x：胸前抱石手部贴合与绿芯清晰度", svg_ref_160, np.array(Image.open(OLD_C_DIR / "anims" / "hold_object" / "F05.png")), strict_anims["hold_object"][4][2]),
    ]
    b9 = Image.new("RGBA", (3 * zw, len(rows9) * zh + 46), (236, 241, 247, 255))
    d9 = ImageDraw.Draw(b9)
    for ci, htxt in enumerate(["flork.svg 原设计轮廓对照", "上轮试验 C（形变较多版）", "严格依 SVG 重绘 C-SVG（160x160 | 3px）"]):
        d9.text((ci * zw + 14, 12), htxt, font=FONT_TITLE, fill=(15, 25, 45, 255))
    for ri, (rdesc, a0, a1, a2) in enumerate(rows9):
        y0 = 46 + ri * zh
        for ci, arr in enumerate([a0, a1, a2]):
            x0 = ci * zw
            ys, xs = np.where(arr[:, :, 3] > 0)
            cx_b = int((xs.min() + xs.max()) // 2) if len(xs) else 80
            top_b = max(0, int(ys.min()) - 4) if len(ys) else 0
            csz = 114
            lx0 = max(0, min(160 - csz, cx_b - csz // 2))
            ly0 = max(0, min(160 - csz, top_b))
            patch = Image.fromarray(arr, "RGBA").crop((lx0, ly0, lx0 + csz, ly0 + csz)).resize((356, 356), Image.NEAREST)
            b9.alpha_composite(patch, (x0 + 17, y0 + 30))
            d9.rectangle([x0, y0, x0 + zw - 1, y0 + zh - 1], outline=(150, 165, 185, 255), width=1)
            d9.text((x0 + 12, y0 + 6), rdesc, font=FONT_SMALL, fill=(30, 42, 68, 255))
    b9.save(boards_dir / "09_c_strict_svg_closeup_4x.png")

    # 5. 四组严格重绘动画：逐帧图 + 上轮 C vs 新 C-SVG 并排动态 Compare GIF
    for sname, desc in [
        ("idle_loop", "严格重绘 C-SVG 动作 1：Idle 呼吸眨眼（忠实 flork.svg 外斜手与直壁轮廓，2800ms）"),
        ("reach_out", "严格重绘 C-SVG 动作 2：轻度前伸动作（微倾斜身，右外臂平滑抬起张开三指）"),
        ("hold_object", "严格重绘 C-SVG 动作 3：胸前抱举翡翠（浅蹲双外臂环托高冰石块，零穿模）"),
        ("expressions", "严格重绘 C-SVG 动作 4：微表情组（含 F05 左嘴角斜左上舔舌）"),
    ]:
        old_frames = [(p.name, 0, np.array(Image.open(p).convert("RGBA"))) for p in sorted((OLD_C_DIR / "anims" / sname).glob("F*.png"))]
        new_frames = strict_anims[sname]
        nf = len(new_frames)
        sw, sh = 180, 198
        strip = Image.new("RGBA", (nf * sw, 2 * sh + 44), (236, 241, 247, 255))
        ds = ImageDraw.Draw(strip)
        ds.text((14, 12), desc, font=FONT_TITLE, fill=(15, 25, 45, 255))
        for r_i, (rname, flist) in enumerate([("上轮形变 C", old_frames), ("严格 SVG 重绘 C", new_frames)]):
            y0 = 44 + r_i * sh
            for f_i, (fn, dur, arr) in enumerate(flist):
                x0 = f_i * sw
                strip.alpha_composite(Image.fromarray(arr, "RGBA"), (x0 + 10, y0 + 30))
                ds.rectangle([x0, y0, x0 + sw - 1, y0 + sh - 1], outline=(180, 192, 210, 255), width=1)
                dur_str = f" ({new_frames[f_i][1]}ms)"
                ds.text((x0 + 8, y0 + 6), f"{rname} | {fn[:-4]}{dur_str}", font=FONT_SMALL, fill=(30, 45, 70, 255))
        strip.save(boards_dir / f"board_c_strict_{sname}.png")

        # 2x 放大并排 GIF: 左=上轮形变 C, 右=本次严格按 flork.svg 重绘 C-SVG
        pw, ph = 350, 360
        c_imgs, c_durs = [], []
        for i in range(nf):
            bg = Image.new("RGBA", (2 * pw, ph), (238, 242, 248, 255))
            dg = ImageDraw.Draw(bg)
            im_old = Image.fromarray(old_frames[i][2], "RGBA").resize((320, 320), Image.NEAREST)
            im_new = Image.fromarray(new_frames[i][2], "RGBA").resize((320, 320), Image.NEAREST)
            bg.alpha_composite(im_old, (15, ph - 328))
            bg.alpha_composite(im_new, (pw + 15, ph - 328))
            dg.rectangle([0, 0, pw - 1, ph - 1], outline=(160, 175, 195, 255), width=1)
            dg.rectangle([pw, 0, 2 * pw - 1, ph - 1], outline=(160, 175, 195, 255), width=1)
            dg.text((12, 8), f"对照：上轮形变 C (160px) | F{i + 1:02d}", font=FONT_SUB, fill=(85, 95, 115, 255))
            dg.text((pw + 12, 8), f"重绘：严格依 flork.svg C-SVG (3px) | F{i + 1:02d}", font=FONT_SUB, fill=(15, 25, 45, 255))
            c_imgs.append(bg.convert("P", palette=Image.ADAPTIVE))
            c_durs.append(new_frames[i][1])
        c_imgs[0].save(boards_dir / f"compare_c_strict_{sname}.gif", save_all=True, append_images=c_imgs[1:], duration=c_durs, loop=0, disposal=2)

    # 6. 展板 10：严格重绘版 C-SVG 缩小稳定性与赌石摊实景对比
    table_im = Image.open(ASSET_ROOT / "scene" / "scene_table_complete.png").convert("RGBA")
    cutter_im = Image.open(ASSET_ROOT / "props" / "prop_stone_cutter.png").convert("RGBA")
    jade_im = Image.open(ASSET_ROOT / "gems" / "gem_raw_stone_open_green.png").convert("RGBA")

    b10 = Image.new("RGBA", (960, 310), (236, 241, 247, 255))
    d10 = ImageDraw.Draw(b10)
    d10.text((14, 10), "C-SVG 重绘版实测：桌面缩小可读性 & 摊位实景匹配对比（固定 C 版 3px 线感 + 忠实 SVG 体型）", font=FONT_TITLE, fill=(15, 25, 45, 255))

    c_idle = Image.fromarray(strict_statics["01_idle_neutral"], "RGBA")
    _, oh_c = measure_occ(strict_statics["01_idle_neutral"])
    ratio = 68.0 / oh_c
    down_im = c_idle.resize((round(160 * ratio), round(160 * ratio)), Image.NEAREST)
    up2_im = down_im.resize((down_im.width * 2, down_im.height * 2), Image.NEAREST)

    # 左：缩后 1x + 2x（验证外侧三指手与 3px 框缩到桌面小尺寸时的清晰度）
    d10.rectangle([0, 44, 319, 309], outline=(165, 180, 200, 255), width=1)
    d10.text((14, 52), f"缩比实测 {ratio:.2f}x（实高~68px | 左1x / 右2x）", font=FONT_SUB, fill=(25, 38, 65, 255))
    b10.alpha_composite(down_im, (22, 145))
    b10.alpha_composite(up2_im, (118, 88))
    d10.text((14, 284), "3px 主框与外臂完全不断线，长水平嘴清晰稳重", font=FONT_SMALL, fill=(95, 110, 138, 255))

    # 中：缩配现行 128x72 旧桌台（1.4x展示）
    d10.rectangle([320, 44, 639, 309], outline=(165, 180, 200, 255), width=1)
    d10.text((334, 52), f"缩至 {ratio:.2f}x 直配现有 128x72 旧桌台", font=FONT_SUB, fill=(25, 38, 65, 255))
    def put_stall(px, char_obj, tsc):
        tw, th = round(table_im.width * tsc), round(table_im.height * tsc)
        tbl = table_im.resize((tw, th), Image.NEAREST)
        cut = cutter_im.resize((round(cutter_im.width * tsc), round(cutter_im.height * tsc)), Image.NEAREST)
        jd = jade_im.resize((round(jade_im.width * tsc), round(jade_im.height * tsc)), Image.NEAREST)
        c_arr = np.array(char_obj)
        foot_y = int(np.where(c_arr[:, :, 3] > 0)[0].max())
        cx_m = px + 160
        gy = 280
        b10.alpha_composite(char_obj, (cx_m - char_obj.width // 2 - round(10 * tsc), gy - round(18 * tsc) - foot_y))
        tx, ty = cx_m - tw // 2, gy - th
        b10.alpha_composite(tbl, (tx, ty))
        b10.alpha_composite(cut, (tx + round(tw * 0.65), ty - round(cut.height * 0.46)))
        b10.alpha_composite(jd, (tx + round(tw * 0.24), ty + round(th * 0.09)))

    put_stall(320, down_im.resize((round(down_im.width * 1.4), round(down_im.height * 1.4)), Image.NEAREST), 1.4)
    d10.text((334, 284), "站姿宽窄贴合 flork.svg 瘦懒原味（非大圆胖子）", font=FONT_SMALL, fill=(95, 110, 138, 255))

    # 右：1.0x 原像素不缩（160px）配同比例桌台
    d10.rectangle([640, 44, 959, 309], outline=(165, 180, 200, 255), width=1)
    tsc_nat = oh_c / 68.0
    d10.text((654, 52), f"1.0x 完整原像素 (160px) 配 {tsc_nat:.2f}x 桌台", font=FONT_SUB, fill=(25, 38, 65, 255))
    put_stall(640, c_idle, tsc_nat)
    d10.text((654, 284), "完整展现 C 版 3px 厚实轮廓与原图呆萌神韵", font=FONT_SMALL, fill=(95, 110, 138, 255))
    b10.save(boards_dir / "10_c_strict_desk_fit.png")

    ow_i, oh_i = measure_occ(strict_statics["01_idle_neutral"])
    print(f"Built C-Strict-SVG (160px): idle occupied={ow_i}x{oh_i}")


if __name__ == "__main__":
    main()
