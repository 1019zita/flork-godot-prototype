# -*- coding: utf-8 -*-
"""
tools/flork_mouth_v4.py
Flork 嘴部与表情物理几何重构模块 (Phase A1.5 / V4 深嘴腔标准版)

复用 tools/build_flork_expression_atlas.py 的统一深嘴腔引擎 draw_open_mouth_expression，
并提供 A/B/C 开度变体与 Godot 场景合成预览接口。
"""

import pathlib
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_flork_expression_atlas import (
    COLOR_OUTLINE,
    COLOR_BODY,
    COLOR_SHADOW,
    COLOR_TONGUE,
    COLOR_TONGUE_SH,
    COLOR_TEARS,
    COLOR_TEARS_SH,
    COLOR_ANGER,
    COLOR_GOLD,
    COLOR_JADE,
    COLOR_BG_CARD,
    COLOR_BORDER,
    ROOT,
    IDLE_PNG,
    get_base_flork,
    enforce_hard_alpha,
    clear_closed_mouth_face,
    clear_head_face_area,
    draw_eye_dot,
    draw_eye_arc,
    draw_eye_cross,
    draw_open_mouth_expression,
    render_flork_expression,
)

SCENE_DIR = ROOT / "assets/scene"
PROPS_DIR = ROOT / "assets/props"
SIGNS_DIR = ROOT / "assets/signs"

# 保持旧接口别名，确保向前兼容
draw_head_opening = draw_open_mouth_expression


def render_flork_expression_v4(expr_id: str, variant: str = "B") -> Image.Image:
    """
    渲染 V4 规范角色表情 (160x160 RGBA)。
    对于 talking 与 yelling，支持方案 A/B/C：
      - variant='A': 紧凑适中型 (talking=90, yelling=75)
      - variant='B': 标准推荐型 (talking=88, yelling=70，与正式图集完全一致)
      - variant='C': 极度夸张型 (talking=86, yelling=68)
    """
    if variant == "B" or expr_id not in ("talking", "yelling"):
        return render_flork_expression(expr_id)

    base = get_base_flork()

    if expr_id == "talking":
        tip_x = 90.0 if variant == "A" else 86.0
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=tip_x,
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
        dr.line([(123, 44), (128, 41)], fill=COLOR_OUTLINE, width=2)
        dr.line([(125, 48), (130, 48)], fill=COLOR_OUTLINE, width=2)
        dr.line([(123, 53), (128, 56)], fill=COLOR_OUTLINE, width=2)
        return enforce_hard_alpha(im)

    if expr_id == "yelling":
        tip_x = 75.0 if variant == "A" else 68.0
        im, _ = draw_open_mouth_expression(
            base,
            inner_tip_x=tip_x,
            notch_top_y=38.0,
            notch_mid_y=49.0,
            notch_bottom_y=60.0,
            upper_lip_entry=(118.0, 38.0),
            lower_jaw_exit=(111.0, 60.0),
            neck_connect=(111.0, 64.0),
            corner_r=6.2
        )
        dr = ImageDraw.Draw(im)
        draw_eye_dot(dr, 76, 34, size=5)
        draw_eye_dot(dr, 101, 33, size=5)
        dr.line([(125, 38), (133, 34)], fill=COLOR_OUTLINE, width=2)
        dr.line([(127, 48), (136, 48)], fill=COLOR_OUTLINE, width=2)
        dr.line([(125, 58), (133, 62)], fill=COLOR_OUTLINE, width=2)
        return enforce_hard_alpha(im)

    return render_flork_expression(expr_id)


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
