# -*- coding: utf-8 -*-
"""
tools/flork_mouth_v4.py
Flork 嘴部与表情物理几何重构模块 (Phase A1.5 / V4 深嘴腔标准版)

核心公理与几何原则：
1. Mouth = Head Opening（嘴是头部开口）
   - Flork 处于 3/4 视角面向右前方，嘴部是头部外轮廓向内切出的实体缺口。
   - 彻底废除旧版 3 点尖锐 V 形折线！重构为真正向右张开的深 C/U 形嘴腔。
2. 上唇檐 (Upper Lip Visor)：
   - 保留较短、自然前伸的上唇檐，上唇内壁平滑微内凹深入。
3. 内嘴角圆弧 (Inner Corner Arc)：
   - 绝非尖锐折点，呈平滑连续的 C/U 形圆弧过渡。
4. 下唇与下颌下沉 (Lower Lip & Jaw Drop)：
   - 下颌具有显著的向下运动（jaw drop）与圆润弯曲。
   - 下唇从内嘴角圆弧底端向右平展走出一截清晰的下唇轮廓（下颌底面），
     并在下巴外角处向下折角，垂直顺接身体右侧垂直轮廓线。
5. 嘴腔深度层级 (160x160 基准)：
   - confused: inner_tip_x = 98.0
   - focus_lick: inner_tip_x = 92.0
   - talking: inner_tip_x = 88.0 (86~90)
   - laughing: inner_tip_x = 83.0 (80~86)
   - shocked: inner_tip_x = 78.0 (76~82)
   - yelling: inner_tip_x = 70.0 (68~75，最深开口，与闭嘴长横口缝 x≈66 深度呼应)
6. 嘴腔通透与硬 Alpha：
   - 嘴腔内部与背景透明打通，严禁封闭头部悬浮笑嘴。
   - 严格 160x160 基准，3px #18181B 纯黑硬轮廓，硬 Alpha (0, 255)。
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
SCENE_DIR = ROOT / "assets/scene"
PROPS_DIR = ROOT / "assets/props"
SIGNS_DIR = ROOT / "assets/signs"


def get_base_flork() -> Image.Image:
    """读取已冻结的 C-SVG 160x160 待机母版"""
    return Image.open(IDLE_PNG).convert("RGBA")


def clear_head_face_area(im: Image.Image, max_y: int = 64, clear_eyes: bool = True) -> Image.Image:
    """
    彻底清理旧版水平闭嘴口缝与旧右侧轮廓线，避免任何断线与旧线残留。
    - 旧口缝: y=43..max_y, x=65..126 恢复为纯白
    - 眼睛: 若 clear_eyes=True，将两只眼睛区域恢复为纯白，供新表情精确定位绘制
    """
    out = im.copy()
    arr = np.array(out)
    for y in range(43, max_y + 1):
        for x in range(65, 126):
            if (arr[y, x] == COLOR_OUTLINE).all():
                arr[y, x] = COLOR_BODY
    if clear_eyes:
        for y in range(32, 48):
            for x in range(72, 114):
                if (arr[y, x] == COLOR_OUTLINE).all():
                    arr[y, x] = COLOR_BODY
    return Image.fromarray(arr)


def draw_eye_dot(draw: ImageDraw.Draw, cx: int, cy: int, size: int = 5):
    """绘制 5x5 去四角实心黑豆眼 (有效21像素)"""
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
    notch_mid_y: float = 48.0,
    notch_bottom_y: float = 54.0,
    upper_lip_entry: Optional[Tuple[float, float]] = None,
    lower_jaw_exit: Optional[Tuple[float, float]] = None,
    neck_connect: Tuple[float, float] = (111.0, 63.0),
    corner_r: Optional[float] = None,
    round_cavity: bool = True,
    has_tongue: bool = False,
    clear_eyes: bool = True
) -> Tuple[Image.Image, List[Tuple[int, int]]]:
    """
    统一深嘴腔几何引擎 (Mouth = Head Opening 规范)
    """
    if upper_lip_entry is None:
        upper_lip_entry = (118.0, notch_top_y)
    if lower_jaw_exit is None:
        lower_jaw_exit = (113.0 if notch_bottom_y >= 56 else 114.0, notch_bottom_y)
    if corner_r is None:
        if round_cavity:
            corner_r = max(2.5, min(6.0, (notch_bottom_y - notch_top_y) * 0.28))
        else:
            corner_r = 1.0

    cleaned = clear_head_face_area(im, max_y=int(neck_connect[1]), clear_eyes=clear_eyes)
    arr = np.array(cleaned)
    
    cx = inner_tip_x + corner_r
    cy = notch_mid_y
    
    pts = []
    # (a) 上唇内切曲线
    n_lip = 14
    for i in range(n_lip):
        t = i / n_lip
        ctrl_x = (upper_lip_entry[0] + cx) / 2.0
        ctrl_y = upper_lip_entry[1] + 0.5
        px = (1-t)**2 * upper_lip_entry[0] + 2*(1-t)*t * ctrl_x + t**2 * cx
        py = (1-t)**2 * upper_lip_entry[1] + 2*(1-t)*t * ctrl_y + t**2 * (cy - corner_r)
        pts.append((px, py))
        
    # (b) 内嘴角 C 弧
    n_arc = 16
    for i in range(n_arc + 1):
        ang = math.pi / 2.0 + (i / n_arc) * math.pi
        px = cx + corner_r * math.cos(ang)
        py = cy - corner_r * math.sin(ang)
        pts.append((px, py))
        
    # (c) 下唇水平外展曲线
    n_jaw = 14
    for i in range(1, n_jaw + 1):
        t = i / n_jaw
        ctrl_x = (cx + lower_jaw_exit[0]) / 2.0
        ctrl_y = lower_jaw_exit[1]
        px = (1-t)**2 * cx + 2*(1-t)*t * ctrl_x + t**2 * lower_jaw_exit[0]
        py = (1-t)**2 * (cy + corner_r) + 2*(1-t)*t * ctrl_y + t**2 * lower_jaw_exit[1]
        pts.append((px, py))
        
    # (d) 下巴角顺接颈部垂直身体轮廓
    pts.append(lower_jaw_exit)
    pts.append(neck_connect)
    
    int_pts = [(int(round(p[0])), int(round(p[1]))) for p in pts]
    
    # 镂空嘴腔内部
    y_min = int(min(p[1] for p in pts))
    y_max = int(lower_jaw_exit[1])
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
            
    # 下颌转折处至颈部接点的右侧置为透明
    for y in range(int(lower_jaw_exit[1]), int(neck_connect[1]) + 1):
        t = (y - lower_jaw_exit[1]) / max(1, (neck_connect[1] - lower_jaw_exit[1]))
        cx_y = int(lower_jaw_exit[0] + t * (neck_connect[0] - lower_jaw_exit[0]))
        for x in range(cx_y, 135):
            arr[y, x] = (0, 0, 0, 0)
            
    out_im = Image.fromarray(arr)
    dr = ImageDraw.Draw(out_im)
    
    # 舌头
    if has_tongue:
        t_start_x = int(inner_tip_x + corner_r + 2)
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

    # 3px 连续纯黑硬描边
    dr.line(int_pts, fill=COLOR_OUTLINE, width=3, joint="curve")
    
    # 硬 Alpha 防御
    arr_out = np.array(out_im)
    arr_out[arr_out[:, :, 3] < 128, 3] = 0
    arr_out[arr_out[:, :, 3] >= 128, 3] = 255
    return Image.fromarray(arr_out), int_pts


# 保持旧接口别名，确保向前兼容
draw_head_opening = draw_open_mouth_expression


def render_flork_expression_v4(expr_id: str, variant: str = "B") -> Image.Image:
    """
    渲染 V4 规范角色表情 (160x160 RGBA)。
    对于 talking 与 yelling，支持方案 A/B/C：
      - variant='A': 紧凑适中型
      - variant='B': 标准经典型 (推荐，最贴合用户最新深度反馈)
      - variant='C': 极度夸张深腔型
    """
    base = get_base_flork()
    
    # 1. neutral_closed (标准闭嘴待机)
    if expr_id == "neutral_closed":
        return base
        
    # 2. talking (张嘴说话)
    elif expr_id == "talking":
        tip_x = 90.0 if variant == "A" else (88.0 if variant == "B" else 86.0)
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=tip_x,
            notch_top_y=43.0,
            notch_mid_y=48.0,
            notch_bottom_y=54.0,
            upper_lip_entry=(118.0, 43.0),
            lower_jaw_exit=(114.0, 54.0),
            corner_r=4.0
        )
        dr = ImageDraw.Draw(im)
        draw_eye_dot(dr, 80, 41)
        draw_eye_dot(dr, 105, 40)
        dr.line([(123, 44), (128, 41)], fill=COLOR_OUTLINE, width=2)
        dr.line([(125, 48), (130, 48)], fill=COLOR_OUTLINE, width=2)
        dr.line([(123, 53), (128, 56)], fill=COLOR_OUTLINE, width=2)
        return im

    # 3. yelling (大喊/咆哮 - 深度 70 与闭嘴线呼应)
    elif expr_id == "yelling":
        tip_x = 75.0 if variant == "A" else (70.0 if variant == "B" else 68.0)
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=tip_x,
            notch_top_y=38.0,
            notch_mid_y=48.0,
            notch_bottom_y=60.0,
            upper_lip_entry=(118.0, 38.0),
            lower_jaw_exit=(113.0, 60.0),
            corner_r=5.5
        )
        dr = ImageDraw.Draw(im)
        # 仰头抬升双眼
        draw_eye_dot(dr, 76, 35, size=5)
        draw_eye_dot(dr, 102, 34, size=5)
        dr.line([(125, 38), (132, 34)], fill=COLOR_OUTLINE, width=2)
        dr.line([(127, 48), (135, 48)], fill=COLOR_OUTLINE, width=2)
        dr.line([(125, 58), (132, 62)], fill=COLOR_OUTLINE, width=2)
        return im

    # 4. focus_lick (专注舔唇，舌头从嘴腔内部探出)
    elif expr_id == "focus_lick":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=92.0,
            notch_top_y=43.0,
            notch_mid_y=48.0,
            notch_bottom_y=53.0,
            upper_lip_entry=(118.0, 43.0),
            lower_jaw_exit=(114.0, 53.0),
            corner_r=3.8,
            has_tongue=True
        )
        dr = ImageDraw.Draw(im)
        dr.line([(77, 41), (83, 41)], fill=COLOR_OUTLINE, width=2)
        draw_eye_dot(dr, 105, 40)
        return im

    # 5. laughing (放声大笑)
    elif expr_id == "laughing":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=83.0,
            notch_top_y=39.0,
            notch_mid_y=48.0,
            notch_bottom_y=57.0,
            upper_lip_entry=(118.0, 39.0),
            lower_jaw_exit=(114.0, 57.0),
            corner_r=4.8
        )
        dr = ImageDraw.Draw(im)
        draw_eye_cross(dr, 78, 38, is_left=True)
        draw_eye_cross(dr, 103, 36, is_left=False)
        dr.line([(123, 42), (128, 39)], fill=COLOR_OUTLINE, width=2)
        dr.line([(125, 48), (130, 48)], fill=COLOR_OUTLINE, width=2)
        dr.line([(123, 54), (128, 57)], fill=COLOR_OUTLINE, width=2)
        return im

    # 6. shocked (极度震惊)
    elif expr_id == "shocked":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=78.0,
            notch_top_y=39.0,
            notch_mid_y=48.0,
            notch_bottom_y=59.0,
            upper_lip_entry=(117.0, 39.0),
            lower_jaw_exit=(113.0, 59.0),
            corner_r=5.0
        )
        dr = ImageDraw.Draw(im)
        draw_eye_dot(dr, 78, 37, size=5)
        draw_eye_dot(dr, 103, 35, size=5)
        for offset_x in [124, 129, 134]:
            dr.line([(offset_x, 31), (offset_x, 39)], fill=COLOR_OUTLINE, width=2)
            dr.rectangle([offset_x - 1, 42, offset_x + 1, 44], fill=COLOR_OUTLINE)
        return im

    # 7. happy (欣喜微张开口)
    elif expr_id == "happy":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=90.0,
            notch_top_y=43.0,
            notch_mid_y=48.0,
            notch_bottom_y=53.0,
            upper_lip_entry=(118.0, 43.0),
            lower_jaw_exit=(114.0, 53.0),
            corner_r=3.5
        )
        dr = ImageDraw.Draw(im)
        draw_eye_arc(dr, 80, 41, inverted=False)
        draw_eye_arc(dr, 105, 40, inverted=False)
        dr.line([(126, 38), (131, 38)], fill=COLOR_JADE, width=2)
        dr.line([(128, 36), (128, 41)], fill=COLOR_JADE, width=2)
        return im

    # 8. confused (疑惑小开口)
    elif expr_id == "confused":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=98.0,
            notch_top_y=44.0,
            notch_mid_y=48.0,
            notch_bottom_y=51.0,
            upper_lip_entry=(117.0, 44.0),
            lower_jaw_exit=(113.0, 51.0),
            corner_r=2.8
        )
        dr = ImageDraw.Draw(im)
        draw_eye_dot(dr, 80, 41)
        draw_eye_dot(dr, 105, 39)
        dr.arc([122, 22, 132, 32], start=180, end=0, fill=COLOR_OUTLINE, width=2)
        dr.line([(132, 27), (127, 34), (127, 37)], fill=COLOR_OUTLINE, width=2)
        dr.rectangle([126, 40, 128, 42], fill=COLOR_OUTLINE)
        return im

    # 9. annoyed (生气质问)
    elif expr_id == "annoyed":
        cleaned = clear_head_face_area(base, max_y=63, clear_eyes=True)
        im = cleaned.copy()
        dr = ImageDraw.Draw(im)
        dr.line([(117, 45), (105, 47), (70, 47)], fill=COLOR_OUTLINE, width=3)
        dr.line([(77, 39), (83, 43)], fill=COLOR_OUTLINE, width=2)
        dr.line([(77, 38), (83, 42)], fill=COLOR_OUTLINE, width=2)
        dr.line([(103, 39), (109, 43)], fill=COLOR_OUTLINE, width=2)
        dr.line([(103, 38), (109, 42)], fill=COLOR_OUTLINE, width=2)
        cx, cy = 60, 26
        dr.line([(cx - 5, cy - 2), (cx + 5, cy - 2)], fill=COLOR_ANGER, width=2)
        dr.line([(cx - 5, cy + 2), (cx + 5, cy + 2)], fill=COLOR_ANGER, width=2)
        dr.line([(cx - 2, cy - 5), (cx - 2, cy + 5)], fill=COLOR_ANGER, width=2)
        dr.line([(cx + 2, cy - 5), (cx + 2, cy + 5)], fill=COLOR_ANGER, width=2)
        return im

    # 10. skeptical (斜眼审视)
    elif expr_id == "skeptical":
        cleaned = clear_head_face_area(base, max_y=63, clear_eyes=True)
        im = cleaned.copy()
        dr = ImageDraw.Draw(im)
        dr.line([(115, 47), (65, 47)], fill=COLOR_OUTLINE, width=3)
        draw_eye_dot(dr, 82, 41)
        draw_eye_dot(dr, 107, 41)
        dr.line([(77, 38), (84, 38)], fill=COLOR_OUTLINE, width=2)
        dr.line([(103, 38), (110, 38)], fill=COLOR_OUTLINE, width=2)
        return im

    # 11. worried (担忧下凹开口)
    elif expr_id == "worried":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=95.0,
            notch_top_y=45.0,
            notch_mid_y=50.0,
            notch_bottom_y=53.0,
            upper_lip_entry=(116.0, 45.0),
            lower_jaw_exit=(113.0, 53.0),
            corner_r=3.0
        )
        dr = ImageDraw.Draw(im)
        draw_eye_dot(dr, 80, 42)
        draw_eye_dot(dr, 105, 42)
        dr.polygon([(64, 30), (62, 34), (66, 34)], fill=COLOR_TEARS_SH)
        dr.ellipse([61, 33, 67, 38], fill=COLOR_TEARS)
        return im

    # 12. smug (得意上扬开口)
    elif expr_id == "smug":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=94.0,
            notch_top_y=43.0,
            notch_mid_y=47.0,
            notch_bottom_y=52.0,
            upper_lip_entry=(118.0, 43.0),
            lower_jaw_exit=(114.0, 52.0),
            corner_r=3.5
        )
        dr = ImageDraw.Draw(im)
        draw_eye_arc(dr, 80, 41, inverted=False)
        draw_eye_arc(dr, 105, 40, inverted=False)
        def draw_sparkle(cx, cy, r=5):
            dr.line([(cx - r, cy), (cx + r, cy)], fill=COLOR_GOLD, width=2)
            dr.line([(cx, cy - r), (cx, cy + r)], fill=COLOR_GOLD, width=2)
        draw_sparkle(128, 34, 4)
        draw_sparkle(134, 44, 3)
        return im

    # 13. crying (大哭下挂开口)
    elif expr_id == "crying":
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=84.0,
            notch_top_y=42.0,
            notch_mid_y=49.0,
            notch_bottom_y=57.0,
            upper_lip_entry=(117.0, 42.0),
            lower_jaw_exit=(113.0, 57.0),
            corner_r=4.5
        )
        dr = ImageDraw.Draw(im)
        draw_eye_arc(dr, 80, 41, inverted=True)
        draw_eye_arc(dr, 104, 40, inverted=True)
        dr.rectangle([78, 44, 81, 62], fill=COLOR_TEARS)
        dr.rectangle([102, 43, 105, 62], fill=COLOR_TEARS)
        dr.ellipse([77, 60, 82, 65], fill=COLOR_TEARS_SH)
        dr.ellipse([101, 60, 106, 65], fill=COLOR_TEARS_SH)
        return im

    # 14. sleepy (困倦平缓口缝)
    elif expr_id == "sleepy":
        cleaned = clear_head_face_area(base, max_y=63, clear_eyes=True)
        im = cleaned.copy()
        dr = ImageDraw.Draw(im)
        dr.line([(115, 48), (68, 48)], fill=COLOR_OUTLINE, width=3)
        draw_eye_arc(dr, 80, 41, inverted=True)
        draw_eye_arc(dr, 105, 41, inverted=True)
        for p in [(122, 28), (123, 28), (124, 28), (123, 29), (122, 30), (122, 31), (123, 31), (124, 31)]:
            dr.point(p, fill=COLOR_OUTLINE)
        for p in [(128, 22), (129, 22), (130, 22), (131, 22), (130, 23), (129, 24), (128, 25), (128, 26), (129, 26), (130, 26), (131, 26)]:
            dr.point(p, fill=COLOR_OUTLINE)
        arr = np.array(im)
        arr[arr[:, :, 3] < 128, 3] = 0
        arr[arr[:, :, 3] >= 128, 3] = 255
        return Image.fromarray(arr)

    # 15. disappointed (失望下耷口缝)
    elif expr_id == "disappointed":
        cleaned = clear_head_face_area(base, max_y=63, clear_eyes=True)
        im = cleaned.copy()
        dr = ImageDraw.Draw(im)
        dr.line([(115, 50), (105, 48), (68, 48)], fill=COLOR_OUTLINE, width=3)
        draw_eye_dot(dr, 80, 42)
        draw_eye_dot(dr, 105, 42)
        dr.line([(77, 40), (83, 40)], fill=COLOR_OUTLINE, width=2)
        dr.line([(102, 40), (108, 40)], fill=COLOR_OUTLINE, width=2)
        dr.polygon([(62, 32), (60, 36), (64, 36)], fill=COLOR_TEARS_SH)
        dr.ellipse([59, 35, 65, 40], fill=COLOR_TEARS)
        return im

    return base


def render_godot_scene_view(char_160: Image.Image, scale: float = 1.42) -> Image.Image:
    """将角色放置在 480x280 Godot 切石机工作台场景中，展示真实游戏视距"""
    CANVAS_W, CANVAS_H = 480, 280
    FLORK_BASE_X = 226
    FLORK_FEET_Y = 196
    
    scene = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    
    target_w = int(160 * scale)
    target_h = int(160 * scale)
    char_scaled = char_160.resize((target_w, target_h), Image.Resampling.NEAREST)
    
    offset_x = FLORK_BASE_X - target_w // 2
    offset_y = FLORK_FEET_Y - int(144 * scale)
    
    char_canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    char_canvas.alpha_composite(char_scaled, (offset_x, offset_y))
    
    if (SCENE_DIR / "scene_table_wood.png").exists():
        t_wood = Image.open(SCENE_DIR / "scene_table_wood.png").convert("RGBA")
        t_wood_2x = t_wood.resize((t_wood.width * 2, t_wood.height * 2), Image.Resampling.NEAREST)
        t_runner = Image.open(SCENE_DIR / "scene_table_cloth_runner.png").convert("RGBA")
        t_runner_2x = t_runner.resize((t_runner.width * 2, t_runner.height * 2), Image.Resampling.NEAREST)
        cutter = Image.open(PROPS_DIR / "prop_stone_cutter.png").convert("RGBA")
        cutter_2x = cutter.resize((cutter.width * 2, cutter.height * 2), Image.Resampling.NEAREST)
        stool = Image.open(PROPS_DIR / "prop_small_stool.png").convert("RGBA")
        stool_2x = stool.resize((stool.width * 2, stool.height * 2), Image.Resampling.NEAREST)
        sign = Image.open(SIGNS_DIR / "sign_browse_freely.png").convert("RGBA")
        
        scene.alpha_composite(stool_2x, (382, 142))
        scene.alpha_composite(char_canvas)
        scene.alpha_composite(t_runner_2x, (170, 96))
        scene.alpha_composite(t_wood_2x, (152, 88))
        scene.alpha_composite(cutter_2x, (235, 75))
        scene.alpha_composite(sign, (34, 174))
    else:
        scene.alpha_composite(char_canvas)
        
    return scene
