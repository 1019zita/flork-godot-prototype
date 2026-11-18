# -*- coding: utf-8 -*-
"""
tools/build_flork_expression_atlas.py
依据权威规范 FLORK_MOUTH_EXPRESSION_LOGIC.png
生成 Flork 15 种标准与专用表情高精度图集 FLORK_EXPRESSION_ATLAS.png。

【核心公理与几何标准】：
1. Mouth = Head Opening（嘴是头部开口）
   - Flork 处于 3/4 视角面向右前方，嘴部是头部外轮廓向内切出的实体缺口（C/U 形嘴腔）。
   - 彻底废除尖锐浅 V 形折线，统一采用可控深度的深嘴腔几何引擎 draw_open_mouth_expression。
2. 深度层级标准 (160x160 基准，闭嘴口缝左端 x ≈ 66，头右缘 x ≈ 118)：
   - neutral_closed: 闭嘴基准口缝深度 slit left x ≈ 66 (口缝长度 52px)
   - focus_smile:    闭嘴微笑 (基于 neutral_closed 轻微弯曲闭合嘴线，无舌头不张口；兼容别名 focus_lick)
   - confused:   inner_tip_x = 98.0 (内切深 20px)
   - talking:    inner_tip_x = 88.0 (内切深 30px)
   - laughing:   inner_tip_x = 83.0 (内切深 35px)
   - shocked:    inner_tip_x = 78.0 (内切深 40px)
   - yelling:    inner_tip_x = 70.0 (内切深 48px，开口最深，与闭嘴长横口缝 x≈66 深度感一致)
3. 3px 纯黑硬轮廓 (#18181B)、纯白填充 (#FFFFFF)、硬 Alpha (0, 255)。
"""

import math
import pathlib
from typing import Tuple, List, Optional
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# -------------------------------------------------------------------------
# 调色板定义（严格零抗锯齿与硬 Alpha）
# -------------------------------------------------------------------------
COLOR_OUTLINE = (24, 24, 27, 255)      # #18181B 核心线条
COLOR_BODY = (255, 255, 255, 255)      # #FFFFFF 角色本体纯白
COLOR_SHADOW = (229, 234, 241, 255)    # #E5EAF1 底缘承重灰
COLOR_TONGUE = (251, 113, 133, 255)    # #FB7185 舌头主色
COLOR_TONGUE_SH = (225, 29, 72, 255)   # #E11D48 舌头暗部
COLOR_TEARS = (56, 189, 248, 255)      # #38BDF8 泪水/冷汗亮蓝
COLOR_TEARS_SH = (2, 132, 199, 255)    # #0284C7 泪水/冷汗深蓝
COLOR_ANGER = (239, 68, 68, 255)       # #EF4444 生气符号红
COLOR_GOLD = (245, 158, 11, 255)       # #F59E0B 得意闪光金
COLOR_JADE = (16, 185, 129, 255)       # #10B981 翡翠绿闪
COLOR_BG_CARD = (248, 250, 252, 255)   # 预览卡片背景
COLOR_BORDER = (226, 232, 240, 255)    # 预览卡片边框

ROOT = pathlib.Path(__file__).resolve().parent.parent
IDLE_PNG = ROOT / "assets/characters/locked/flork_locked_idle.png"


def get_base_flork() -> Image.Image:
    """读取已冻结的 C-SVG 160x160 待机母版"""
    return Image.open(IDLE_PNG).convert("RGBA")


def enforce_hard_alpha(im: Image.Image) -> Image.Image:
    """强制硬 Alpha 防御，消除任何半透明抗锯齿像素"""
    arr = np.array(im)
    arr[arr[:, :, 3] < 128, 3] = 0
    arr[arr[:, :, 3] >= 128, 3] = 255
    return Image.fromarray(arr)


def clear_closed_mouth_face(im: Image.Image, clear_eyes: bool = True) -> Image.Image:
    """
    专用于闭嘴表情（annoyed / skeptical / sleepy / disappointed）的面部清理：
    只清除水平口缝（y=46..48, x=66..115）与旧双眼，完整保留头部右侧外轮廓、颈部与右臂！
    """
    out = im.copy()
    arr = np.array(out)
    # 仅清除旧水平口缝内部线条（保留 x=116..118 的右侧外轮廓与 y>=49 的颈部轮廓）
    for y in range(46, 49):
        for x in range(66, 116):
            if (arr[y, x] == COLOR_OUTLINE).all():
                arr[y, x] = COLOR_BODY
    # 清除旧眼睛 (原图眼睛在 y=39..43, x=78..82 与 x=104..108)
    if clear_eyes:
        for y in range(38, 45):
            for x in range(75, 112):
                if (arr[y, x] == COLOR_OUTLINE).all():
                    arr[y, x] = COLOR_BODY
    return Image.fromarray(arr)


def clear_head_face_area(im: Image.Image, max_y: int = 56, clear_eyes: bool = True) -> Image.Image:
    """
    专用于张嘴开口表情的面部与嘴腔区域清理：
    - 清除旧水平口缝 (y=45..49, x=65..119)
    - 清除原颈部台阶至 max_y (y=49..max_y, x=106..120)
    - 清除旧眼睛 (y=34..45, x=72..113)
    避免误擦 y > max_y 的身体下半段与右臂轮廓。
    """
    out = im.copy()
    arr = np.array(out)
    # 清除旧口缝及嘴部右侧旧轮廓
    for y in range(44, 50):
        for x in range(65, 121):
            if (arr[y, x] == COLOR_OUTLINE).all():
                arr[y, x] = COLOR_BODY
    # 清除 y=49..max_y 区域右侧颈边（用于重绘张口下颌与新颈线）
    for y in range(49, max_y + 1):
        for x in range(106, 120):
            if (arr[y, x] == COLOR_OUTLINE).all():
                arr[y, x] = COLOR_BODY
    # 清理旧眼睛
    if clear_eyes:
        for y in range(34, 46):
            for x in range(72, 113):
                if (arr[y, x] == COLOR_OUTLINE).all():
                    arr[y, x] = COLOR_BODY
    return Image.fromarray(arr)


def draw_eye_dot(draw: ImageDraw.Draw, cx: int, cy: int, size: int = 5):
    """绘制 5x5 去四角实心黑豆眼 (有效21像素，严格保持 tiny 风格)"""
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            draw.point((cx + dx, cy + dy), fill=COLOR_OUTLINE)


def draw_eye_arc(draw: ImageDraw.Draw, cx: int, cy: int, inverted: bool = False):
    """绘制 2px 笑眯眼弧（inverted=False 向上凸 ^，True 向下闭眼弧）"""
    if not inverted:
        pts = [
            (cx - 3, cy + 1), (cx - 2, cy), (cx - 1, cy - 1), (cx, cy - 1),
            (cx + 1, cy), (cx + 2, cy + 1),
            (cx - 3, cy + 2), (cx - 2, cy + 1), (cx - 1, cy), (cx, cy),
            (cx + 1, cy + 1), (cx + 2, cy + 2)
        ]
    else:
        pts = [
            (cx - 3, cy - 1), (cx - 2, cy), (cx - 1, cy + 1), (cx, cy + 1),
            (cx + 1, cy), (cx + 2, cy - 1),
            (cx - 3, cy), (cx - 2, cy + 1), (cx - 1, cy + 2), (cx, cy + 2),
            (cx + 1, cy + 1), (cx + 2, cy)
        ]
    for pt in pts:
        draw.point(pt, fill=COLOR_OUTLINE)


def draw_eye_cross(draw: ImageDraw.Draw, cx: int, cy: int, is_left: bool = True):
    """绘制 >< 开怀大笑笑眼"""
    if is_left:
        draw.line([(cx - 3, cy - 3), (cx + 2, cy)], fill=COLOR_OUTLINE, width=2)
        draw.line([(cx - 3, cy + 3), (cx + 2, cy)], fill=COLOR_OUTLINE, width=2)
    else:
        draw.line([(cx + 3, cy - 3), (cx - 2, cy)], fill=COLOR_OUTLINE, width=2)
        draw.line([(cx + 3, cy + 3), (cx - 2, cy)], fill=COLOR_OUTLINE, width=2)


def draw_open_mouth_expression(
    im: Image.Image,
    inner_tip_x: float,
    notch_top_y: float = 43.0,
    notch_mid_y: float = 48.5,
    notch_bottom_y: float = 54.0,
    upper_lip_entry: Optional[Tuple[float, float]] = None,
    lower_jaw_exit: Optional[Tuple[float, float]] = None,
    neck_connect: Optional[Tuple[float, float]] = None,
    corner_r: Optional[float] = None,
    round_cavity: bool = True,
    has_tongue: bool = False,
    clear_eyes: bool = True
) -> Tuple[Image.Image, List[Tuple[int, int]]]:
    """
    统一深嘴腔几何与表情生成核心 helper：
    根据 Mouth = Head Opening 规范绘制向右张开的深 C/U 形实体嘴腔。

    参数说明：
    - im: 基础待机 160x160 RGBA 图
    - inner_tip_x: 嘴腔最深内切点 x 坐标 (核心深度控制)
    - notch_top_y: 缺口上缘 y 坐标 (默认 43.0)
    - notch_mid_y: 缺口内角中心 y 坐标 (默认 48.5)
    - notch_bottom_y: 缺口下缘/下颌下沉 y 坐标 (默认 54.0)
    - upper_lip_entry: 上唇檐前端入口点 (x, y)，默认 (118.0, notch_top_y)
    - lower_jaw_exit: 下颌外角出口点 (x, y)，默认 (111.0, notch_bottom_y)
    - neck_connect: 下巴垂直折角向下顺接身体的连接点，自动适配颈部与右肩
    - corner_r: 内嘴角圆弧半径 (像素)，若为 None 根据开度平滑适配
    - round_cavity: 是否使用平滑圆润嘴腔轮廓
    - has_tongue: 是否在嘴腔内绘制自然伸出的舌头
    - clear_eyes: 是否清空原眼部区域供重新精准定位
    """
    if upper_lip_entry is None:
        upper_lip_entry = (118.0, notch_top_y)
    if lower_jaw_exit is None:
        lower_jaw_exit = (111.0, notch_bottom_y)
    if neck_connect is None:
        neck_connect = (111.0, max(57.0, lower_jaw_exit[1] + 4.0))
    if corner_r is None:
        if round_cavity:
            corner_r = max(2.6, min(6.5, (notch_bottom_y - notch_top_y) * 0.28))
        else:
            corner_r = 1.0

    # 当下颌下沉覆盖原右臂起点 (y>=57) 时，需要清理至 neck_connect 并在下颌下方补接右臂
    arm_overlapped = (lower_jaw_exit[1] >= 57.0)
    clean_max_y = int(neck_connect[1]) if arm_overlapped else int(max(lower_jaw_exit[1] + 1, 56))

    # 1. 清除旧口缝与面部旧线
    cleaned = clear_head_face_area(im, max_y=clean_max_y, clear_eyes=clear_eyes)
    arr = np.array(cleaned)

    cx = inner_tip_x + corner_r
    cy = notch_mid_y

    pts: List[Tuple[float, float]] = []
    # (a) 上唇内切曲线：从 upper_lip_entry 平滑微凹切入圆弧上切点 (cx, cy - corner_r)
    n_lip = 16
    for i in range(n_lip):
        t = i / n_lip
        ctrl_x = (upper_lip_entry[0] + cx) / 2.0
        ctrl_y = upper_lip_entry[1] + 0.6
        px = (1 - t) ** 2 * upper_lip_entry[0] + 2 * (1 - t) * t * ctrl_x + t ** 2 * cx
        py = (1 - t) ** 2 * upper_lip_entry[1] + 2 * (1 - t) * t * ctrl_y + t ** 2 * (cy - corner_r)
        pts.append((px, py))

    # (b) 内嘴角 C/U 弧：圆心 (cx, cy)，从 90° 绕向左凸的半圆至 270°
    n_arc = 20
    for i in range(n_arc + 1):
        ang = math.pi / 2.0 + (i / n_arc) * math.pi
        px = cx + corner_r * math.cos(ang)
        py = cy - corner_r * math.sin(ang)
        pts.append((px, py))

    # (c) 下唇水平/微弧外展曲线：形成坚实下颌底面，走向 lower_jaw_exit
    n_jaw = 16
    for i in range(1, n_jaw + 1):
        t = i / n_jaw
        ctrl_x = (cx + lower_jaw_exit[0]) / 2.0
        ctrl_y = lower_jaw_exit[1] + 0.3
        px = (1 - t) ** 2 * cx + 2 * (1 - t) * t * ctrl_x + t ** 2 * lower_jaw_exit[0]
        py = (1 - t) ** 2 * (cy + corner_r) + 2 * (1 - t) * t * ctrl_y + t ** 2 * lower_jaw_exit[1]
        pts.append((px, py))

    # (d) 下巴外角顺接身体右侧垂直轮廓
    pts.append(lower_jaw_exit)
    pts.append(neck_connect)

    int_pts = [(int(round(p[0])), int(round(p[1]))) for p in pts]

    # 2. 嘴腔内部镂空为完全透明 (0, 0, 0, 0)
    y_min = int(round(min(p[1] for p in pts)))
    y_max = int(round(lower_jaw_exit[1]))
    row_left = {y: 160 for y in range(y_min, y_max + 1)}

    for px, py in pts:
        iy = int(round(py))
        ix = int(round(px))
        if iy in row_left:
            row_left[iy] = min(row_left[iy], ix)

    for y in range(y_min, y_max + 1):
        cut_x = row_left[y]
        for x in range(cut_x, 135):
            arr[y, x] = (0, 0, 0, 0)

    # 下颌外角至颈部接点的右侧清除残留像素（仅当覆盖到旧台阶/右臂区域时）
    if arm_overlapped:
        for y in range(int(round(lower_jaw_exit[1])), int(round(neck_connect[1])) + 1):
            t = (y - lower_jaw_exit[1]) / max(1.0, (neck_connect[1] - lower_jaw_exit[1]))
            cx_y = int(round(lower_jaw_exit[0] + t * (neck_connect[0] - lower_jaw_exit[0])))
            for x in range(cx_y, 135):
                arr[y, x] = (0, 0, 0, 0)
    else:
        # 未覆盖右臂时，只清理到 y=56 保护 y>=57 的原右臂
        for y in range(int(round(lower_jaw_exit[1])), 57):
            for x in range(int(round(lower_jaw_exit[0])) + 1, 135):
                arr[y, x] = (0, 0, 0, 0)

    out_im = Image.fromarray(arr)
    dr = ImageDraw.Draw(out_im)

    # 3. 如果需要舌头，在镂空嘴腔深处绘制自然探出的舌体
    if has_tongue:
        t_start_x = int(inner_tip_x + corner_r + 1)
        tongue_pts = [
            (t_start_x, int(cy + 1)),
            (t_start_x + 6, int(cy - 2)),
            (114, int(notch_top_y + 1)),
            (117, int(notch_top_y)),
            (117, int(notch_top_y + 3)),
            (112, int(cy + 1)),
            (t_start_x + 2, int(cy + 3))
        ]
        dr.polygon(tongue_pts, fill=COLOR_TONGUE)
        dr.line([(t_start_x + 2, int(cy + 3)), (112, int(cy + 1)), (117, int(notch_top_y + 3))], fill=COLOR_TONGUE_SH, width=2)
        dr.line([(t_start_x + 6, int(cy - 2)), (114, int(notch_top_y + 1)), (117, int(notch_top_y)), (117, int(notch_top_y + 3))], fill=COLOR_OUTLINE, width=2)

    # 4. 沿嘴部与下颌边缘绘制 3px 连续纯黑轮廓
    dr.line(int_pts, fill=COLOR_OUTLINE, width=3, joint="curve")

    # 5. 若大张嘴下颌下沉覆盖了原右臂上段，在下颌下方补齐自然连接的右肩臂段，无缝接上原右臂 (115, 64)
    if arm_overlapped:
        arm_start_y = min(int(round(lower_jaw_exit[1])) + 1, 61)
        dr.line([(111, arm_start_y), (115, 64)], fill=COLOR_OUTLINE, width=3)

    return enforce_hard_alpha(out_im), int_pts


def render_flork_expression(expr_id: str) -> Image.Image:
    """根据表情 ID 渲染完整 160x160 规范角色图"""
    base = get_base_flork()

    # 1. neutral_closed (标准闭嘴待机，基准口缝 x∈[66, 118])
    if expr_id == "neutral_closed":
        return base

    # 2. talking (张嘴说话 - inner_tip_x = 88.0，内切深 30px)
    elif expr_id == "talking":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=88.0,
            notch_top_y=43.0,
            notch_mid_y=48.5,
            notch_bottom_y=54.0,
            upper_lip_entry=(118.0, 43.0),
            lower_jaw_exit=(111.0, 54.0),
            corner_r=4.0
        )
        dr = ImageDraw.Draw(im)
        draw_eye_dot(dr, 80, 39)
        draw_eye_dot(dr, 105, 39)
        # 讲话声波小短撇
        dr.line([(123, 44), (128, 41)], fill=COLOR_OUTLINE, width=2)
        dr.line([(125, 48), (130, 48)], fill=COLOR_OUTLINE, width=2)
        dr.line([(123, 53), (128, 56)], fill=COLOR_OUTLINE, width=2)
        return enforce_hard_alpha(im)

    # 3. yelling (大喊咆哮 - inner_tip_x = 70.0，内切深 48px，与闭嘴横线 x≈66 深度感一致)
    elif expr_id == "yelling":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=70.0,
            notch_top_y=38.0,
            notch_mid_y=49.0,
            notch_bottom_y=60.0,
            upper_lip_entry=(118.0, 38.0),
            lower_jaw_exit=(111.0, 60.0),
            neck_connect=(111.0, 64.0),
            corner_r=6.2
        )
        dr = ImageDraw.Draw(im)
        # 仰头咆哮神态：tiny 双黑豆眼顺势抬升，留出安全间距
        draw_eye_dot(dr, 76, 34, size=5)
        draw_eye_dot(dr, 101, 33, size=5)
        # 呐喊大声波
        dr.line([(125, 38), (133, 34)], fill=COLOR_OUTLINE, width=2)
        dr.line([(127, 48), (136, 48)], fill=COLOR_OUTLINE, width=2)
        dr.line([(125, 58), (133, 62)], fill=COLOR_OUTLINE, width=2)
        return enforce_hard_alpha(im)

    # 4. confused (困惑微张口 - inner_tip_x = 98.0，内切深 20px)
    elif expr_id == "confused":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=98.0,
            notch_top_y=44.0,
            notch_mid_y=47.5,
            notch_bottom_y=51.0,
            upper_lip_entry=(118.0, 44.0),
            lower_jaw_exit=(111.0, 51.0),
            corner_r=2.6
        )
        dr = ImageDraw.Draw(im)
        draw_eye_dot(dr, 80, 40)
        draw_eye_dot(dr, 105, 39)
        # 头顶小问号
        dr.arc([122, 22, 132, 32], start=180, end=0, fill=COLOR_OUTLINE, width=2)
        dr.line([(132, 27), (127, 34), (127, 37)], fill=COLOR_OUTLINE, width=2)
        dr.rectangle([126, 40, 128, 42], fill=COLOR_OUTLINE)
        return enforce_hard_alpha(im)

    # 5. annoyed (生气质问 - 紧抿微凸口缝，完整保留右侧外轮廓)
    elif expr_id == "annoyed":
        im = clear_closed_mouth_face(base, clear_eyes=True)
        dr = ImageDraw.Draw(im)
        dr.line([(117, 45), (105, 47), (70, 47)], fill=COLOR_OUTLINE, width=3)
        # 愤怒斜眉眼
        dr.line([(77, 39), (83, 43)], fill=COLOR_OUTLINE, width=2)
        dr.line([(77, 38), (83, 42)], fill=COLOR_OUTLINE, width=2)
        dr.line([(103, 43), (109, 39)], fill=COLOR_OUTLINE, width=2)
        dr.line([(103, 42), (109, 38)], fill=COLOR_OUTLINE, width=2)
        # 头部后侧生气十字符 💢
        cx, cy = 60, 26
        dr.line([(cx - 5, cy - 2), (cx + 5, cy - 2)], fill=COLOR_ANGER, width=2)
        dr.line([(cx - 5, cy + 2), (cx + 5, cy + 2)], fill=COLOR_ANGER, width=2)
        dr.line([(cx - 2, cy - 5), (cx - 2, cy + 5)], fill=COLOR_ANGER, width=2)
        dr.line([(cx + 2, cy - 5), (cx + 2, cy + 5)], fill=COLOR_ANGER, width=2)
        return enforce_hard_alpha(im)

    # 6. skeptical (斜眼审视 - 平直口缝，完整保留右侧外轮廓)
    elif expr_id == "skeptical":
        im = clear_closed_mouth_face(base, clear_eyes=True)
        dr = ImageDraw.Draw(im)
        dr.line([(117, 47), (66, 47)], fill=COLOR_OUTLINE, width=3)
        draw_eye_dot(dr, 82, 41)
        draw_eye_dot(dr, 107, 41)
        dr.line([(77, 38), (84, 38)], fill=COLOR_OUTLINE, width=2)
        dr.line([(103, 38), (110, 38)], fill=COLOR_OUTLINE, width=2)
        return enforce_hard_alpha(im)

    # 7. worried (担忧下凹开口 - inner_tip_x = 95.0)
    elif expr_id == "worried":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=95.0,
            notch_top_y=45.0,
            notch_mid_y=49.0,
            notch_bottom_y=53.0,
            upper_lip_entry=(118.0, 45.0),
            lower_jaw_exit=(111.0, 53.0),
            corner_r=3.0
        )
        dr = ImageDraw.Draw(im)
        draw_eye_dot(dr, 80, 41)
        draw_eye_dot(dr, 105, 41)
        dr.polygon([(64, 30), (62, 34), (66, 34)], fill=COLOR_TEARS_SH)
        dr.ellipse([61, 33, 67, 38], fill=COLOR_TEARS)
        return enforce_hard_alpha(im)

    # 8. smug (自信得意开口 - inner_tip_x = 94.0)
    elif expr_id == "smug":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=94.0,
            notch_top_y=43.0,
            notch_mid_y=47.5,
            notch_bottom_y=52.0,
            upper_lip_entry=(118.0, 43.0),
            lower_jaw_exit=(111.0, 52.0),
            corner_r=3.4
        )
        dr = ImageDraw.Draw(im)
        draw_eye_arc(dr, 80, 40, inverted=False)
        draw_eye_arc(dr, 105, 39, inverted=False)
        def draw_sparkle(cx, cy, r=5):
            dr.line([(cx - r, cy), (cx + r, cy)], fill=COLOR_GOLD, width=2)
            dr.line([(cx, cy - r), (cx, cy + r)], fill=COLOR_GOLD, width=2)
        draw_sparkle(128, 34, 4)
        draw_sparkle(134, 44, 3)
        return enforce_hard_alpha(im)

    # 9. crying (大哭下挂开口 - inner_tip_x = 84.0，泪水避开透明嘴腔)
    elif expr_id == "crying":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=84.0,
            notch_top_y=42.0,
            notch_mid_y=49.5,
            notch_bottom_y=57.0,
            upper_lip_entry=(118.0, 42.0),
            lower_jaw_exit=(111.0, 57.0),
            neck_connect=(111.0, 62.0),
            corner_r=4.6
        )
        dr = ImageDraw.Draw(im)
        draw_eye_arc(dr, 78, 38, inverted=True)
        draw_eye_arc(dr, 105, 37, inverted=True)
        # 左泪沿脸颊左内侧流下（位于皮肤区域 x=75..78，不侵占嘴腔）
        dr.rectangle([75, 41, 78, 62], fill=COLOR_TEARS)
        dr.ellipse([74, 60, 79, 65], fill=COLOR_TEARS_SH)
        # 右泪参照权威参考图，从右眼外缘越过上唇沿最外侧垂下，不悬浮于嘴腔空气中央
        dr.line([(108, 39), (118, 41), (120, 61)], fill=COLOR_TEARS, width=3)
        dr.ellipse([118, 59, 123, 64], fill=COLOR_TEARS_SH)
        return enforce_hard_alpha(im)

    # 10. shocked (震惊大口 - inner_tip_x = 78.0，内切深 40px)
    elif expr_id == "shocked":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=78.0,
            notch_top_y=39.0,
            notch_mid_y=48.5,
            notch_bottom_y=58.0,
            upper_lip_entry=(118.0, 39.0),
            lower_jaw_exit=(111.0, 58.0),
            neck_connect=(111.0, 63.0),
            corner_r=5.4
        )
        dr = ImageDraw.Draw(im)
        draw_eye_dot(dr, 77, 36, size=5)
        draw_eye_dot(dr, 102, 35, size=5)
        for offset_x in [124, 129, 134]:
            dr.line([(offset_x, 31), (offset_x, 39)], fill=COLOR_OUTLINE, width=2)
            dr.rectangle([offset_x - 1, 42, offset_x + 1, 44], fill=COLOR_OUTLINE)
        return enforce_hard_alpha(im)

    # 11. sleepy (困倦平缓口缝，完整保留右侧外轮廓)
    elif expr_id == "sleepy":
        im = clear_closed_mouth_face(base, clear_eyes=True)
        dr = ImageDraw.Draw(im)
        dr.line([(117, 48), (68, 48)], fill=COLOR_OUTLINE, width=3)
        draw_eye_arc(dr, 80, 41, inverted=True)
        draw_eye_arc(dr, 105, 41, inverted=True)
        # 纯像素硬绘制 z z Z 符号
        for p in [(122, 28), (123, 28), (124, 28), (123, 29), (122, 30), (122, 31), (123, 31), (124, 31)]:
            dr.point(p, fill=COLOR_OUTLINE)
        for p in [(128, 22), (129, 22), (130, 22), (131, 22), (130, 23), (129, 24), (128, 25), (128, 26), (129, 26), (130, 26), (131, 26)]:
            dr.point(p, fill=COLOR_OUTLINE)
        return enforce_hard_alpha(im)

    # 12. laughing (开怀大笑 - inner_tip_x = 83.0，内切深 35px)
    elif expr_id == "laughing":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=83.0,
            notch_top_y=40.0,
            notch_mid_y=48.5,
            notch_bottom_y=57.0,
            upper_lip_entry=(118.0, 40.0),
            lower_jaw_exit=(111.0, 57.0),
            neck_connect=(111.0, 62.0),
            corner_r=4.8
        )
        dr = ImageDraw.Draw(im)
        draw_eye_cross(dr, 78, 37, is_left=True)
        draw_eye_cross(dr, 102, 36, is_left=False)
        dr.line([(123, 42), (128, 39)], fill=COLOR_OUTLINE, width=2)
        dr.line([(125, 48), (130, 48)], fill=COLOR_OUTLINE, width=2)
        dr.line([(123, 54), (128, 57)], fill=COLOR_OUTLINE, width=2)
        return enforce_hard_alpha(im)

    # 13. focus_smile (专注闭嘴微笑：轻微弯曲闭合嘴线，零舌头不张口；保留 focus_lick 作为兼容别名)
    elif expr_id in ("focus_smile", "focus_lick"):
        im = clear_closed_mouth_face(base, clear_eyes=True)
        dr = ImageDraw.Draw(im)
        # 基于 neutral_closed 平直口缝，改为轻微柔和弯曲的闭合嘴线（无缝贴合右侧头部外轮廓）
        p0 = (117.0, 47.0)
        p1 = (91.0, 51.0)
        p2 = (67.0, 45.0)
        pts = []
        n_steps = 24
        for i in range(n_steps + 1):
            t = i / n_steps
            px = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            py = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            pts.append((int(round(px)), int(round(py))))
        dr.line(pts, fill=COLOR_OUTLINE, width=3, joint="curve")
        # 保持 tiny 双黑豆眼（专注微前视）
        draw_eye_dot(dr, 81, 41)
        draw_eye_dot(dr, 106, 41)
        return enforce_hard_alpha(im)

    # 14. happy (展示欣喜开口 - inner_tip_x = 90.0)
    elif expr_id == "happy":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=90.0,
            notch_top_y=43.0,
            notch_mid_y=48.0,
            notch_bottom_y=53.0,
            upper_lip_entry=(118.0, 43.0),
            lower_jaw_exit=(111.0, 53.0),
            corner_r=3.6
        )
        dr = ImageDraw.Draw(im)
        draw_eye_arc(dr, 80, 40, inverted=False)
        draw_eye_arc(dr, 105, 39, inverted=False)
        dr.line([(126, 38), (131, 38)], fill=COLOR_JADE, width=2)
        dr.line([(128, 36), (128, 41)], fill=COLOR_JADE, width=2)
        return enforce_hard_alpha(im)

    # 15. disappointed (切废失望 - 下耷口缝，完整保留右侧外轮廓)
    elif expr_id == "disappointed":
        im = clear_closed_mouth_face(base, clear_eyes=True)
        dr = ImageDraw.Draw(im)
        dr.line([(116, 49), (105, 48), (68, 48)], fill=COLOR_OUTLINE, width=3)
        draw_eye_dot(dr, 80, 42)
        draw_eye_dot(dr, 105, 42)
        dr.line([(77, 39), (83, 39)], fill=COLOR_OUTLINE, width=2)
        dr.line([(102, 39), (108, 39)], fill=COLOR_OUTLINE, width=2)
        dr.polygon([(62, 32), (60, 36), (64, 36)], fill=COLOR_TEARS_SH)
        dr.ellipse([59, 35, 65, 40], fill=COLOR_TEARS)
        return enforce_hard_alpha(im)

    return base


def render_comparison_cards() -> tuple[Image.Image, Image.Image]:
    """生成正确示范（Head Opening）与错误示范（Floating Cartoon Smile）的对比卡"""
    # 正确示范：talking / head opening
    correct = render_flork_expression("talking")

    # 错误示范：闭合圆脑门，脸上强行贴悬浮笑嘴（硬违规典型！）
    base = get_base_flork()
    cleaned = clear_closed_mouth_face(base, clear_eyes=True)
    wrong_arr = np.array(cleaned)
    # 将右侧头部从嘴缝处拉直闭合，形成闭合圆脸无开口
    for y in range(44, 57):
        for x in range(106, 117):
            wrong_arr[y, x] = COLOR_BODY
        for dx in range(3):
            wrong_arr[y, 115 + dx] = COLOR_OUTLINE
    wrong = Image.fromarray(wrong_arr)
    dr_w = ImageDraw.Draw(wrong)
    # 顺接右侧身体
    dr_w.line([(116, 56), (111, 58)], fill=COLOR_OUTLINE, width=3)
    # 脸上画独立的悬浮笑弯弧（违规！）
    dr_w.arc([88, 48, 108, 62], start=20, end=160, fill=COLOR_OUTLINE, width=3)
    draw_eye_dot(dr_w, 80, 41)
    draw_eye_dot(dr_w, 104, 41)
    return correct, enforce_hard_alpha(wrong)


def generate_expression_atlas():
    """排版并输出标准完整的 FLORK_EXPRESSION_ATLAS.png"""
    expr_list = [
        ("neutral_closed", "Neutral (Closed)", "标准闭嘴 (x≈66) / 双黑豆眼"),
        ("talking", "Talking (Open)", "深开口 (x=88) / 讲话声波"),
        ("yelling", "Yelling (Wide Open)", "极深咆哮 (x=70) / 仰头大喊"),
        ("confused", "Confused (?)", "微开口 (x=98) / 头顶问号"),
        ("annoyed", "Annoyed", "紧抿口缝 / 斜眉眼 / 怒符"),
        ("skeptical", "Skeptical (Side-eye)", "平直口缝 / 斜睨审视眼"),
        ("worried", "Worried", "下凹口 (x=95) / 额角冷汗"),
        ("smug", "Smug (Confident)", "上扬口 (x=94) / 笑眯弧眼"),
        ("crying", "Crying", "大张口 (x=84) / 双侧泪流"),
        ("shocked", "Shocked (!!!)", "深大嘴 (x=78) / 惊叹号"),
        ("sleepy", "Sleepy", "微垂闭嘴 / 闭眼 / z z Z"),
        ("laughing", "Laughing (LOL)", "大笑口 (x=83) / >< 笑眼"),
        ("focus_smile", "Focus Smile [专用]", "闭嘴微弧微笑 / 专注小得意"),
        ("happy", "Happy [专用]", "欣喜口 (x=90) / 翡翠闪光"),
        ("disappointed", "Disappointed [专用]", "下耷闭嘴 / 死鱼眼 / 冷汗"),
    ]

    cols = 4
    rows = 4
    card_w = 210
    card_h = 232
    pad_x = 16
    pad_y = 16
    margin = 32

    atlas_w = margin * 2 + cols * card_w + (cols - 1) * pad_x
    header_h = 100
    footer_h = 240
    atlas_h = header_h + margin + rows * card_h + (rows - 1) * pad_y + footer_h + margin

    atlas = Image.new("RGBA", (atlas_w, atlas_h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(atlas)

    font_path = r"C:\Windows\Fonts\msyh.ttc"
    try:
        font_title = ImageFont.truetype(font_path, 20)
        font_sub = ImageFont.truetype(font_path, 13)
        font_body = ImageFont.truetype(font_path, 12)
        font_name = ImageFont.truetype(font_path, 13)
        font_desc = ImageFont.truetype(font_path, 11)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub = font_body = font_name = font_desc = font_title

    # 绘制标题栏
    draw.rectangle([0, 0, atlas_w, header_h], fill=(24, 24, 27, 255))
    draw.text((margin, 18), "FLORK 表情与嘴部物理逻辑全集 — 深嘴腔重构版", fill=(255, 255, 255, 255), font=font_title)
    draw.text((margin, 48), "核心公理：Mouth = Head Opening | yelling 最深点 inner_tip_x = 70 与闭嘴口缝 (x≈66) 深度呼应", fill=(203, 213, 225, 255), font=font_sub)
    draw.text((margin, 70), "画布: 160×160 C-SVG 基准 | 3px #18181B 离散描边 | 纯白填充 #FFFFFF | 硬 Alpha (0, 255)", fill=(148, 163, 184, 255), font=font_body)

    # 逐个生成并贴入网格
    for idx, (eid, ename, edesc) in enumerate(expr_list):
        r = idx // cols
        c = idx % cols
        x0 = margin + c * (card_w + pad_x)
        y0 = header_h + margin + r * (card_h + pad_y)

        draw.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=COLOR_BG_CARD, outline=COLOR_BORDER, width=1)
        expr_img = render_flork_expression(eid)
        atlas.alpha_composite(expr_img, (x0 + (card_w - 160) // 2, y0 + 10))

        draw.rectangle([x0, y0 + 176, x0 + card_w, y0 + card_h], fill=(241, 245, 249, 255))
        draw.text((x0 + 10, y0 + 182), ename, fill=COLOR_OUTLINE, font=font_name)
        draw.text((x0 + 10, y0 + 204), edesc, fill=(100, 116, 139, 255), font=font_desc)

    # 第 16 格放规则摘要卡
    x0 = margin + 3 * (card_w + pad_x)
    y0 = header_h + margin + 3 * (card_h + pad_y)
    draw.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=(238, 242, 255, 255), outline=(199, 210, 254, 255), width=2)
    draw.text((x0 + 12, y0 + 14), "CORE AXIOM 核心硬约束", fill=(67, 56, 202, 255), font=font_name)
    draw.text((x0 + 12, y0 + 38), "[√] 嘴 = 头部开口 (Head Opening)", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 60), "[√] yelling 最深切入点 x=70.0", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 82), "[√] 眼睛保持 tiny 黑豆点/短线", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 104), "[√] 保持袜子体态，禁长鸟喙", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 126), "[√] 专注微笑：微弯闭合嘴线无舌头", fill=COLOR_OUTLINE, font=font_desc)
    draw.text((x0 + 12, y0 + 148), "[X] 严禁闭合脸上画悬浮笑嘴", fill=(220, 38, 38, 255), font=font_desc)
    draw.text((x0 + 12, y0 + 170), "[X] 严禁浅 V 型小缺口敷衍", fill=(220, 38, 38, 255), font=font_desc)
    draw.text((x0 + 12, y0 + 198), "状态: V4 嘴部深度修正版", fill=(79, 70, 229, 255), font=font_desc)

    # 底部对比大栏
    comp_y = header_h + margin + rows * card_h + (rows - 1) * pad_y + 20
    draw.rectangle([margin, comp_y, atlas_w - margin, comp_y + footer_h - 20], fill=(248, 250, 252, 255), outline=COLOR_BORDER, width=2)
    draw.rectangle([margin, comp_y, atlas_w - margin, comp_y + 40], fill=(241, 245, 249, 255))
    draw.text((margin + 16, comp_y + 10), "AUTHORITATIVE COMPARISON — HARD CONSTRAINTS (权威对比：硬约束法则)", fill=COLOR_OUTLINE, font=font_name)

    correct_img, wrong_img = render_comparison_cards()

    cw = (atlas_w - margin * 2) // 2
    draw.text((margin + 20, comp_y + 50), "[√] LIKE THIS (CORRECT 正确示范)", fill=(22, 101, 52, 255), font=font_name)
    draw.text((margin + 20, comp_y + 70), "嘴是头部右侧轮廓切入的深开口（Notch），五官与轮廓融为一体。", fill=(71, 85, 105, 255), font=font_desc)
    atlas.alpha_composite(correct_img, (margin + 70, comp_y + 76))

    draw.text((margin + cw + 20, comp_y + 50), "[X] NOT THIS (INCORRECT 错误示范 — 严禁出现！)", fill=(185, 28, 28, 255), font=font_name)
    draw.text((margin + cw + 20, comp_y + 70), "圆脑门完全闭合，在脸上悬浮画一条卡通笑嘴，破坏了 Flork 的灵魂！", fill=(71, 85, 105, 255), font=font_desc)
    atlas.alpha_composite(wrong_img, (margin + cw + 70, comp_y + 76))

    # 保存文件到指定覆盖的三处路径
    out_paths = [
        ROOT / "docs/screenshots/v3/FLORK_EXPRESSION_ATLAS.png",
        ROOT / "references/character/flork/FLORK_EXPRESSION_ATLAS.png",
        ROOT / "docs/FLORK_EXPRESSION_ATLAS.png"
    ]
    for op in out_paths:
        op.parent.mkdir(parents=True, exist_ok=True)
        atlas.save(op)
        print(f"Saved Expression Atlas to {op} ({atlas.size})")


if __name__ == "__main__":
    generate_expression_atlas()
