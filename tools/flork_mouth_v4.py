# -*- coding: utf-8 -*-
"""
tools/flork_mouth_v4.py
Flork 嘴部与表情物理几何重构模块 (Phase A1.5 / V4 标准)

核心公理与几何原则：
1. Mouth = Head Opening（嘴是头部开口）
   - Flork 处于 3/4 视角面向右前方，嘴部是头部外轮廓向内切出的实体缺口。
   - 彻底废除旧版 3 点尖锐 V 形折线！重构为真正向右张开的 C/U 形嘴腔。
2. 上唇檐 (Upper Lip Visor)：
   - 保留较短、自然前伸的上唇檐，上唇内壁平滑微内凹深入。
3. 内嘴角圆弧 (Inner Corner Arc)：
   - 绝非尖锐折点，呈平滑连续的 C/U 形圆弧过渡。
4. 下唇与下颌下沉 (Lower Lip & Jaw Drop)：
   - 下颌具有显著的向下运动（jaw drop）与圆润弯曲。
   - 下唇从内嘴角圆弧底端向右平展走出一截清晰的下唇轮廓（下颌底面），
     并在下巴外角处向下折角，垂直顺接身体右侧垂直轮廓线。
5. 嘴腔通透与硬 Alpha：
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
    - 旧口缝: y=45..50, x=65..122 恢复为纯白
    - 旧下巴台阶: y=49..max_y, x=108..122 恢复为纯白
    - 眼睛: 若 clear_eyes=True，将两只眼睛区域恢复为纯白，供新表情精确定位绘制
    """
    out = im.copy()
    arr = np.array(out)
    
    # 彻底清除旧口缝与嘴部右侧
    for y in range(43, max_y + 1):
        for x in range(65, 126):
            if (arr[y, x] == COLOR_OUTLINE).all():
                arr[y, x] = COLOR_BODY
                
    # 清理旧眼睛 (避免眼睛被开口切成半截或残存旧眼珠)
    if clear_eyes:
        for y in range(35, 48):
            for x in range(74, 113):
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
        # > 形状
        draw.line([(cx - 3, cy - 3), (cx + 2, cy)], fill=COLOR_OUTLINE, width=2)
        draw.line([(cx - 3, cy + 3), (cx + 2, cy)], fill=COLOR_OUTLINE, width=2)
    else:
        # < 形状
        draw.line([(cx + 3, cy - 3), (cx - 2, cy)], fill=COLOR_OUTLINE, width=2)
        draw.line([(cx + 3, cy + 3), (cx - 2, cy)], fill=COLOR_OUTLINE, width=2)


def draw_head_opening(
    im: Image.Image,
    lip_top: Tuple[float, float],
    corner_inner: Tuple[float, float],
    corner_r: float,
    chin_tip: Tuple[float, float],
    neck_connect: Tuple[float, float] = (111.0, 63.0),
    lip_curve_drop: float = 0.5,
    jaw_curve_drop: float = 0.0,
    clear_eyes: bool = True
) -> Tuple[Image.Image, List[Tuple[int, int]]]:
    """
    统一核心绘制入口：严格按照 Mouth = Head Opening 规范绘制向右张开的 C/U 形嘴腔。
    
    参数说明：
    - im: 基础角色图 (RGBA 160x160)
    - lip_top: 上唇最前端顶点 (x, y)，例如 (118, 43)
    - corner_inner: 内嘴角最深处坐标 (x, y)，例如 (99, 48)
    - corner_r: 内嘴角平滑 C 弧半径 (像素)，例如 4.0
    - chin_tip: 下唇底面最右侧外角 (下巴凸角)，例如 (114, 54)
    - neck_connect: 下巴垂直折角向下顺接身体的连接点，默认 (111, 63)，与原身体边缘无缝闭合
    - lip_curve_drop: 上唇内切微凹弧度控制量
    - jaw_curve_drop: 下唇水平外展微弧控制量
    - clear_eyes: 是否清空眼部区域供新表情重绘
    
    返回：
    - (绘制完成的图像, 连续轮廓顶点列表)
    """
    # 1. 彻底清除旧口缝与旧右侧外轮廓
    cleaned = clear_head_face_area(im, max_y=int(neck_connect[1]), clear_eyes=clear_eyes)
    arr = np.array(cleaned)
    
    cx = corner_inner[0] + corner_r
    cy = corner_inner[1]
    
    pts = []
    # (a) 上唇内切曲线：从 lip_top 平滑微凹内切至圆弧上切点 (cx, cy - corner_r)
    n_lip = 12
    for i in range(n_lip):
        t = i / n_lip
        ctrl_x = (lip_top[0] + cx) / 2.0
        ctrl_y = lip_top[1] + lip_curve_drop
        px = (1-t)**2 * lip_top[0] + 2*(1-t)*t * ctrl_x + t**2 * cx
        py = (1-t)**2 * lip_top[1] + 2*(1-t)*t * ctrl_y + t**2 * (cy - corner_r)
        pts.append((px, py))
        
    # (b) 内嘴角 C 弧：圆心 (cx, cy)，从 90度 (上切点) 绕向左凸的半圆至 270度 (下切点)
    n_arc = 16
    for i in range(n_arc + 1):
        ang = math.pi / 2.0 + (i / n_arc) * math.pi
        px = cx + corner_r * math.cos(ang)
        py = cy - corner_r * math.sin(ang)
        pts.append((px, py))
        
    # (c) 下唇水平外展曲线：从 (cx, cy + corner_r) 向右平展走到下巴外角 chin_tip
    n_jaw = 14
    for i in range(1, n_jaw + 1):
        t = i / n_jaw
        ctrl_x = (cx + chin_tip[0]) / 2.0
        ctrl_y = chin_tip[1] + jaw_curve_drop
        px = (1-t)**2 * cx + 2*(1-t)*t * ctrl_x + t**2 * chin_tip[0]
        py = (1-t)**2 * (cy + corner_r) + 2*(1-t)*t * ctrl_y + t**2 * chin_tip[1]
        pts.append((px, py))
        
    # (d) 下巴角顺接颈部垂直身体轮廓
    pts.append(chin_tip)
    pts.append(neck_connect)
    
    int_pts = [(int(round(p[0])), int(round(p[1]))) for p in pts]
    
    # 2. 嘴腔内部镂空为完全透明 (0, 0, 0, 0)
    y_min = int(min(p[1] for p in pts))
    y_max = int(chin_tip[1])
    row_left = {y: 160 for y in range(y_min, y_max + 1)}
    
    for px, py in pts:
        iy = int(round(py))
        ix = int(round(px))
        if iy in row_left:
            row_left[iy] = min(row_left[iy], ix)
            
    # 挖空嘴腔内部
    for y in range(y_min, y_max + 1):
        cut_x = row_left[y]
        for x in range(cut_x, 135):
            arr[y, x] = (0, 0, 0, 0)
            
    # 下巴转折处至颈部接点的右侧必须透明
    for y in range(int(chin_tip[1]), int(neck_connect[1]) + 1):
        t = (y - chin_tip[1]) / max(1, (neck_connect[1] - chin_tip[1]))
        cx_y = int(chin_tip[0] + t * (neck_connect[0] - chin_tip[0]))
        for x in range(cx_y, 135):
            arr[y, x] = (0, 0, 0, 0)
            
    out_im = Image.fromarray(arr)
    dr = ImageDraw.Draw(out_im)
    
    # 3. 沿连续边界曲线绘制标准的 3px 连续纯黑硬描边
    dr.line(int_pts, fill=COLOR_OUTLINE, width=3, joint="curve")
    
    return out_im, int_pts


def render_flork_expression_v4(expr_id: str, variant: str = "B") -> Image.Image:
    """
    渲染 V4 规范角色表情 (160x160 RGBA)。
    对于 talking 与 yelling，支持方案 A/B/C：
      - variant='A': 紧凑适中型
      - variant='B': 标准经典型 (推荐，最贴合原参考图)
      - variant='C': 夸张开阔型
    """
    base = get_base_flork()
    
    # 1. neutral_closed (标准闭嘴待机)
    if expr_id == "neutral_closed":
        return base
        
    # 2. talking (张嘴说话)
    elif expr_id == "talking":
        if variant == "A":
            # A: 紧凑型 (外口垂直跨度约 14px，下颌微下沉至 52)
            im, _ = draw_head_opening(base, lip_top=(117, 43), corner_inner=(102, 48), corner_r=3.2, chin_tip=(113, 52), neck_connect=(111, 63))
            dr = ImageDraw.Draw(im)
            draw_eye_dot(dr, 80, 41)
            draw_eye_dot(dr, 105, 40)
            dr.line([(123, 44), (127, 42)], fill=COLOR_OUTLINE, width=2)
            dr.line([(124, 48), (129, 48)], fill=COLOR_OUTLINE, width=2)
            dr.line([(123, 52), (127, 54)], fill=COLOR_OUTLINE, width=2)
            return im
        elif variant == "B":
            # B: 标准经典型 (推荐！外口垂直跨度约 18px，内角深度 99，下颌下沉至 54，下唇平展向右到 114)
            im, _ = draw_head_opening(base, lip_top=(118, 43), corner_inner=(99, 48), corner_r=4.0, chin_tip=(114, 54), neck_connect=(111, 63))
            dr = ImageDraw.Draw(im)
            draw_eye_dot(dr, 80, 41)
            draw_eye_dot(dr, 105, 40)
            dr.line([(123, 44), (128, 41)], fill=COLOR_OUTLINE, width=2)
            dr.line([(125, 48), (130, 48)], fill=COLOR_OUTLINE, width=2)
            dr.line([(123, 53), (128, 56)], fill=COLOR_OUTLINE, width=2)
            return im
        elif variant == "C":
            # C: 夸张开阔型 (外口垂直跨度约 22px，内角深度 96，下颌下沉至 56)
            im, _ = draw_head_opening(base, lip_top=(118, 42), corner_inner=(96, 48), corner_r=4.8, chin_tip=(114, 56), neck_connect=(111, 63))
            dr = ImageDraw.Draw(im)
            draw_eye_dot(dr, 80, 40)
            draw_eye_dot(dr, 104, 39)
            dr.line([(123, 43), (129, 40)], fill=COLOR_OUTLINE, width=2)
            dr.line([(125, 48), (131, 48)], fill=COLOR_OUTLINE, width=2)
            dr.line([(123, 54), (129, 58)], fill=COLOR_OUTLINE, width=2)
            return im

    # 3. yelling (大喊/咆哮)
    elif expr_id == "yelling":
        if variant == "A":
            im, _ = draw_head_opening(base, lip_top=(117, 40), corner_inner=(95, 48), corner_r=4.8, chin_tip=(113, 57), neck_connect=(111, 63))
            dr = ImageDraw.Draw(im)
            draw_eye_dot(dr, 79, 39)
            draw_eye_dot(dr, 103, 37)
            dr.line([(124, 41), (130, 38)], fill=COLOR_OUTLINE, width=2)
            dr.line([(126, 48), (132, 48)], fill=COLOR_OUTLINE, width=2)
            dr.line([(124, 55), (130, 58)], fill=COLOR_OUTLINE, width=2)
            return im
        elif variant == "B":
            # B: 标准经典型 (推荐！仰头高开，外口垂直跨度约 28px，内角深达 91，下颌下沉至 58，下唇向右走平至 113)
            im, _ = draw_head_opening(base, lip_top=(118, 38), corner_inner=(91, 48), corner_r=5.5, chin_tip=(113, 58), neck_connect=(111, 63))
            dr = ImageDraw.Draw(im)
            draw_eye_dot(dr, 78, 37)
            draw_eye_dot(dr, 102, 35)
            dr.line([(125, 39), (132, 35)], fill=COLOR_OUTLINE, width=2)
            dr.line([(127, 48), (134, 48)], fill=COLOR_OUTLINE, width=2)
            dr.line([(125, 57), (132, 61)], fill=COLOR_OUTLINE, width=2)
            return im
        elif variant == "C":
            im, _ = draw_head_opening(base, lip_top=(118, 36), corner_inner=(87, 49), corner_r=6.5, chin_tip=(114, 60), neck_connect=(111, 63))
            dr = ImageDraw.Draw(im)
            draw_eye_dot(dr, 77, 35)
            draw_eye_dot(dr, 101, 33)
            dr.line([(125, 37), (133, 33)], fill=COLOR_OUTLINE, width=2)
            dr.line([(128, 48), (136, 48)], fill=COLOR_OUTLINE, width=2)
            dr.line([(125, 59), (133, 64)], fill=COLOR_OUTLINE, width=2)
            return im

    # 4. focus_lick (专注舔唇，舌头从嘴腔内部自然探出)
    elif expr_id == "focus_lick":
        im, _ = draw_head_opening(base, lip_top=(118, 43), corner_inner=(100, 48), corner_r=3.8, chin_tip=(114, 53), neck_connect=(111, 63))
        dr = ImageDraw.Draw(im)
        # 舌体从嘴腔深处自然向右上方探出
        tongue_pts = [
            (104, 49), (108, 46), (113, 43), (117, 42), (117, 45), (112, 48), (106, 50)
        ]
        dr.polygon(tongue_pts, fill=COLOR_TONGUE)
        dr.line([(106, 50), (112, 48), (117, 45)], fill=COLOR_TONGUE_SH, width=2)
        dr.line([(108, 46), (113, 43), (117, 42), (117, 45)], fill=COLOR_OUTLINE, width=2)
        # 左眼半眯 wink 短横线
        dr.line([(77, 41), (83, 41)], fill=COLOR_OUTLINE, width=2)
        # 右眼专注圆豆眼盯下方
        draw_eye_dot(dr, 105, 40)
        return im

    # 5. laughing (放声大笑)
    elif expr_id == "laughing":
        im, _ = draw_head_opening(base, lip_top=(118, 39), corner_inner=(93, 47), corner_r=5.0, chin_tip=(114, 57), neck_connect=(111, 63))
        dr = ImageDraw.Draw(im)
        draw_eye_cross(dr, 78, 38, is_left=True)
        draw_eye_cross(dr, 103, 36, is_left=False)
        dr.line([(123, 42), (128, 39)], fill=COLOR_OUTLINE, width=2)
        dr.line([(125, 48), (130, 48)], fill=COLOR_OUTLINE, width=2)
        dr.line([(123, 54), (128, 57)], fill=COLOR_OUTLINE, width=2)
        return im

    # 6. shocked (极度震惊)
    elif expr_id == "shocked":
        im, _ = draw_head_opening(base, lip_top=(117, 39), corner_inner=(91, 48), corner_r=5.5, chin_tip=(113, 59), neck_connect=(111, 63))
        dr = ImageDraw.Draw(im)
        draw_eye_dot(dr, 78, 37, size=5)
        draw_eye_dot(dr, 103, 35, size=5)
        for offset_x in [124, 129, 134]:
            dr.line([(offset_x, 31), (offset_x, 39)], fill=COLOR_OUTLINE, width=2)
            dr.rectangle([offset_x - 1, 42, offset_x + 1, 44], fill=COLOR_OUTLINE)
        return im

    # 7. happy (欣喜微张开口)
    elif expr_id == "happy":
        im, _ = draw_head_opening(base, lip_top=(118, 43), corner_inner=(101, 48), corner_r=3.5, chin_tip=(114, 53), neck_connect=(111, 63))
        dr = ImageDraw.Draw(im)
        draw_eye_arc(dr, 80, 41, inverted=False)
        draw_eye_arc(dr, 105, 40, inverted=False)
        dr.line([(126, 38), (131, 38)], fill=COLOR_JADE, width=2)
        dr.line([(128, 36), (128, 41)], fill=COLOR_JADE, width=2)
        return im

    # 8. confused (疑惑小开口)
    elif expr_id == "confused":
        im, _ = draw_head_opening(base, lip_top=(117, 44), corner_inner=(105, 48), corner_r=2.5, chin_tip=(113, 51), neck_connect=(111, 63))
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
        im, _ = draw_head_opening(base, lip_top=(116, 45), corner_inner=(103, 50), corner_r=3.0, chin_tip=(113, 53), neck_connect=(111, 63))
        dr = ImageDraw.Draw(im)
        draw_eye_dot(dr, 80, 42)
        draw_eye_dot(dr, 105, 42)
        dr.polygon([(64, 30), (62, 34), (66, 34)], fill=COLOR_TEARS_SH)
        dr.ellipse([61, 33, 67, 38], fill=COLOR_TEARS)
        return im

    # 12. smug (得意上扬开口)
    elif expr_id == "smug":
        im, _ = draw_head_opening(base, lip_top=(118, 43), corner_inner=(102, 47), corner_r=3.5, chin_tip=(114, 52), neck_connect=(111, 63))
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
        im, _ = draw_head_opening(base, lip_top=(117, 42), corner_inner=(96, 50), corner_r=4.5, chin_tip=(113, 57), neck_connect=(111, 63))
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
        # 纯像素硬 Alpha 绘制 z z Z 符号
        # 小 z
        for p in [(122, 28), (123, 28), (124, 28), (123, 29), (122, 30), (122, 31), (123, 31), (124, 31)]:
            dr.point(p, fill=COLOR_OUTLINE)
        # 大 Z
        for p in [(128, 22), (129, 22), (130, 22), (131, 22), (130, 23), (129, 24), (128, 25), (128, 26), (129, 26), (130, 26), (131, 26)]:
            dr.point(p, fill=COLOR_OUTLINE)
        # 硬 Alpha 防御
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


# -------------------------------------------------------------------------
# Godot 实际场景合成 (480x280 工作台真实视角)
# -------------------------------------------------------------------------
def render_godot_scene_view(char_160: Image.Image, scale: float = 1.42) -> Image.Image:
    """将角色放置在 480x280 Godot 切石机工作台场景中，展示真实游戏视距"""
    CANVAS_W, CANVAS_H = 480, 280
    FLORK_BASE_X = 226
    FLORK_FEET_Y = 196
    
    scene = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    
    # 缩放角色
    target_w = int(160 * scale)
    target_h = int(160 * scale)
    char_scaled = char_160.resize((target_w, target_h), Image.Resampling.NEAREST)
    
    offset_x = FLORK_BASE_X - target_w // 2
    offset_y = FLORK_FEET_Y - int(144 * scale)
    
    char_canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    char_canvas.alpha_composite(char_scaled, (offset_x, offset_y))
    
    # 基础场景道具 (如果存在则载入)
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
        
        # 矮凳
        scene.alpha_composite(stool_2x, (382, 142))
        # 角色
        scene.alpha_composite(char_canvas)
        # 桌布与桌子
        scene.alpha_composite(t_runner_2x, (170, 96))
        scene.alpha_composite(t_wood_2x, (152, 88))
        # 切石机与立牌
        scene.alpha_composite(cutter_2x, (235, 75))
        scene.alpha_composite(sign, (34, 174))
    else:
        # 回退：简单合成
        scene.alpha_composite(char_canvas)
        
    return scene
