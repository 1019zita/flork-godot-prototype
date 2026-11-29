# -*- coding: utf-8 -*-
"""Shared static assets, scale/anchor constants, and arm composition helpers for crafting animations.

Covers Stage 2 (cabochon vertical slice) and reusable workbench tools/materials from Phase J2-A.
All source assets are read-only; every output image enforces hard binary alpha {0, 255}.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_stone_cutting_v3 as v3  # noqa: E402
import generate_idle as idle_gen  # noqa: E402
import stone_inspection_common as kp  # noqa: E402

CANVAS_W = v3.CANVAS_W
CANVAS_H = v3.CANVAS_H


def scale_nearest(rel_path: str, scale: float) -> Image.Image:
    im = Image.open(ROOT / rel_path).convert("RGBA")
    w = int(round(im.width * scale))
    h = int(round(im.height * scale))
    return kp.hard_alpha(im.resize((w, h), Image.Resampling.NEAREST))


def opaque_bbox(im: Image.Image) -> tuple[int, int, int, int]:
    a = np.array(im)[:, :, 3] >= 128
    ys, xs = np.where(a)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


# --- Tools (J2-A + existing formal props) -----------------------------------
# prop_decrust_tool original has handle bottom-left, burr top-right; flip horizontally
# so right-hand holds the handle on the right and burr points down-left toward the stone.
DECRUST_TOOL_RAW = scale_nearest("assets/crafting/tools/prop_decrust_tool.png", 1.5)  # 51x30
DECRUST_TOOL_FLIPPED = kp.flip_hard(DECRUST_TOOL_RAW)
DECRUST_TOOL_SIZE = DECRUST_TOOL_FLIPPED.size
DECRUST_TOOL_GRIP_LOCAL = (32.0, 19.0)
DECRUST_TOOL_TIP_LOCAL = (4.0, 12.0)

WHEEL_BASE_IMG = scale_nearest("assets/crafting/tools/prop_polishing_wheel.png", 2.0)  # 84x56
WHEEL_TABLE_POS = (264, 96)

PAD_IMG = scale_nearest("assets/crafting/tools/prop_polishing_pad.png", 1.5)  # 39x30
PAD_SIZE = PAD_IMG.size
PAD_GRIP_LOCAL = (19.0, 14.0)

TRAY_IMG = scale_nearest("assets/props/prop_jade_tray.png", 2.0)  # 96x56
TRAY_TABLE_POS = (202, 104)  # velvet center ~ (250, 132)
TRAY_LIFT_POS = (202, 90)    # velvet center ~ (250, 118)

# --- Cabochon progression materials & effects --------------------------------
MAT_DECRUST_HALF = scale_nearest("assets/crafting/materials/proc_imperial_decrust_half.png", 1.45)  # 49x46
MAT_EMERALD_INGOT = scale_nearest("assets/gems/processed_stones/proc_vivid_emerald_ingot.png", 1.5)   # 45x39
MAT_CABOCHON_ROUGH = scale_nearest("assets/crafting/materials/proc_cabochon_rough.png", 1.45)       # 46x41
MAT_OVAL_PREFORM = scale_nearest("assets/gems/processed_stones/proc_polished_oval_preform.png", 1.45)  # 41x46
MAT_CABOCHON_PROD = scale_nearest("assets/gems/finished_products/prod_cabochon_imperial.png", 1.6)     # 42x38

CRUST_CHIPS_IMG = scale_nearest("assets/gems/rough_stones/scrap_crust_chips.png", 1.35)  # 38x27
DUST_1X = kp.hard_alpha(Image.open(ROOT / "assets/effects/fx_stone_dust.png").convert("RGBA"))
DUST_SMALL = kp.hard_alpha(DUST_1X.resize((22, 16), Image.Resampling.NEAREST))
SPARKLE_1X = kp.hard_alpha(Image.open(ROOT / "assets/effects/fx_green_sparkle.png").convert("RGBA"))
BUBBLE_WOW = kp.hard_alpha(Image.open(ROOT / "assets/dialogue_bubbles/bubble_wow.png").convert("RGBA"))


def align_bottom_center(im: Image.Image, target_cx: int, target_bottom_y: int) -> tuple[int, int]:
    x0, _, x1, y1 = opaque_bbox(im)
    cur_cx = (x0 + x1) / 2.0
    return (int(round(target_cx - cur_cx)), int(round(target_bottom_y - y1)))


def render_wheel(spin_phase: int = 0) -> Image.Image:
    """Return 2x polishing wheel with alternating high-contrast spin streaks on the cyan wheel."""
    im = WHEEL_BASE_IMG.copy()
    if spin_phase % 2 == 1:
        dr = ImageDraw.Draw(im)
        # Cyan grinding disc region in 2x (84x56): x=32..54, y=18..28
        dr.line([(34, 21), (42, 21)], fill=(236, 253, 245, 255), width=2)
        dr.line([(45, 25), (53, 25)], fill=(13, 148, 136, 255), width=2)
    else:
        dr = ImageDraw.Draw(im)
        dr.line([(37, 25), (46, 25)], fill=(236, 253, 245, 255), width=2)
        dr.line([(42, 20), (50, 20)], fill=(13, 148, 136, 255), width=2)
    return kp.hard_alpha(im)


def place_decrust_tool(deg: float, grip_world: tuple[int, int]) -> dict[str, Any]:
    """Rotate flipped decrust tool by `deg` so its handle grip sits at `grip_world`."""
    new_size = kp.rotated_size(DECRUST_TOOL_SIZE[0], DECRUST_TOOL_SIZE[1], deg) if abs(deg % 360) > 1e-9 else DECRUST_TOOL_SIZE
    rot = kp.rotate_hard(DECRUST_TOOL_FLIPPED, deg) if abs(deg % 360) > 1e-9 else DECRUST_TOOL_FLIPPED
    grip_rot = kp.xform_point(DECRUST_TOOL_GRIP_LOCAL, deg, DECRUST_TOOL_SIZE, new_size)
    tip_rot = kp.xform_point(DECRUST_TOOL_TIP_LOCAL, deg, DECRUST_TOOL_SIZE, new_size)
    pos = (int(round(grip_world[0] - grip_rot[0])), int(round(grip_world[1] - grip_rot[1])))
    return {
        "img": rot,
        "pos": pos,
        "deg": round(deg, 1),
        "grip_abs": (int(round(pos[0] + grip_rot[0])), int(round(pos[1] + grip_rot[1]))),
        "tip_abs": (int(round(pos[0] + tip_rot[0])), int(round(pos[1] + tip_rot[1]))),
    }


def place_pad(deg: float, grip_world: tuple[int, int]) -> dict[str, Any]:
    new_size = kp.rotated_size(PAD_SIZE[0], PAD_SIZE[1], deg) if abs(deg % 360) > 1e-9 else PAD_SIZE
    rot = kp.rotate_hard(PAD_IMG, deg) if abs(deg % 360) > 1e-9 else PAD_IMG
    grip_rot = kp.xform_point(PAD_GRIP_LOCAL, deg, PAD_SIZE, new_size)
    pos = (int(round(grip_world[0] - grip_rot[0])), int(round(grip_world[1] - grip_rot[1])))
    return {"img": rot, "pos": pos, "deg": round(deg, 1)}


def render_face_160(face: str) -> Image.Image:
    if face in ("neutral", "blink_half", "blink_closed", "glance_desk", "glance_soft_smile"):
        return idle_gen.render_idle_face_160(face)
    im = kp.hard_alpha(v3.render_flork_expression(face))
    if face == "happy":
        im = kp.strip_jade_accent(im)
    return im


def render_body_and_legs(
    face: str,
    strip_l: bool,
    strip_r: bool,
    crouch_y: int = 0,
) -> tuple[Image.Image, Image.Image, tuple[int, int], tuple[int, int]]:
    char_160 = render_face_160(face)
    body_160, legs_160 = v3._strip_original_limbs(char_160, strip_left_arm=strip_l, strip_right_arm=strip_r)

    scale = v3.FLORK_SCALE
    tw = int(round(160 * scale))
    th = int(round(160 * scale))
    body_scaled = body_160.resize((tw, th), Image.Resampling.NEAREST)
    legs_scaled = legs_160.resize((tw, th), Image.Resampling.NEAREST)

    offset_x = v3.FLORK_BASE_X - tw // 2
    legs_offset_y = v3.FLORK_FEET_Y - int(round(144 * scale))
    body_offset_y = legs_offset_y + crouch_y

    legs_layer = kp.blank()
    legs_layer.alpha_composite(legs_scaled, (offset_x, legs_offset_y))

    body_layer = kp.blank()
    body_layer.alpha_composite(body_scaled, (offset_x, body_offset_y))
    b_arr = np.array(body_layer, dtype=np.uint8)
    b_arr[v3.TORSO_CLIP_Y:, :, :] = 0
    body_layer = Image.fromarray(b_arr, mode="RGBA")

    shoulder_l = (offset_x + int(round(50 * scale)), body_offset_y + int(round(62 * scale)))
    shoulder_r = (offset_x + int(round(111 * scale)), body_offset_y + int(round(62 * scale)))
    return kp.hard_alpha(body_layer), kp.hard_alpha(legs_layer), shoulder_l, shoulder_r


def draw_3finger_hand(draw: ImageDraw.ImageDraw, wrist: tuple[int, int], angle_rad: float, length: int = 7) -> None:
    draw.ellipse([wrist[0] - 2, wrist[1] - 2, wrist[0] + 2, wrist[1] + 2], fill=v3.COLOR_OUTLINE)
    for da in (-0.42, 0.0, 0.42):
        tip_x = wrist[0] + int(round(math.cos(angle_rad + da) * length))
        tip_y = wrist[1] + int(round(math.sin(angle_rad + da) * length))
        draw.line([wrist, (tip_x, tip_y)], fill=v3.COLOR_OUTLINE, width=2)


def draw_arm(
    draw: ImageDraw.ImageDraw,
    shoulder: tuple[int, int],
    wrist: tuple[int, int],
    bend: tuple[int, int],
    side: str,
    hand_mode: str = "3finger",
    hand_ang: float | None = None,
) -> None:
    """Draw a thick 4px arm with natural outward elbow flare (left <= sh_x-14, right >= sh_x+16)."""
    elbow_x, elbow_y = v3._compute_elbow(shoulder, wrist, bend[0], bend[1])
    if side == "r":
        elbow_x = max(shoulder[0] + 16, elbow_x)
    else:
        elbow_x = min(shoulder[0] - 14, elbow_x)
    elbow = (elbow_x, elbow_y)
    kp._draw_thick_limb(draw, shoulder, elbow, width=4)
    kp._draw_thick_limb(draw, elbow, wrist, width=4)

    ang = math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0]) if hand_ang is None else hand_ang
    if hand_mode == "grip":
        kp._draw_grip_hand(draw, wrist, ang, mode="wrap")
    elif hand_mode == "3finger":
        draw_3finger_hand(draw, wrist, ang)


def compose_standard_layers(
    body_layer: Image.Image,
    legs_layer: Image.Image,
    rear_props: Image.Image,
    table_props: Image.Image,
    held_props: Image.Image,
    arms_fg: Image.Image,
    fx_layer: Image.Image,
    table_shift_y: int = 0,
    fx_before_arms: bool = False,
) -> dict[str, Image.Image]:
    """Compose standard 480x280 scene in strict Z-order and return all clean source layers."""
    stool_layer = kp.blank()
    stool_layer.alpha_composite(v3.img_stool_2x, v3.STOOL_POS)

    scene_table_layer = kp.blank()
    t_pos = (v3.TABLE_POS[0], v3.TABLE_POS[1] + table_shift_y)
    scene_table_layer.alpha_composite(v3.img_table_wood_2x, t_pos)
    scene_table_layer.alpha_composite(v3.img_table_runner_2x, t_pos)
    scene_table_layer.alpha_composite(v3.img_sign, v3.SIGN_POS)

    rear_clipped = kp.hard_alpha(rear_props)
    r_arr = np.array(rear_clipped, dtype=np.uint8)
    r_arr[v3.TORSO_CLIP_Y:, :, :] = 0
    rear_clipped = Image.fromarray(r_arr, mode="RGBA")

    frame = kp.blank()
    frame.alpha_composite(stool_layer)
    frame.alpha_composite(legs_layer)
    frame.alpha_composite(body_layer)
    frame.alpha_composite(rear_clipped)
    frame.alpha_composite(scene_table_layer)
    frame.alpha_composite(kp.hard_alpha(table_props))
    frame.alpha_composite(kp.hard_alpha(held_props))
    if fx_before_arms:
        frame.alpha_composite(kp.hard_alpha(fx_layer))
        frame.alpha_composite(kp.hard_alpha(arms_fg))
    else:
        frame.alpha_composite(kp.hard_alpha(arms_fg))
        frame.alpha_composite(kp.hard_alpha(fx_layer))

    return {
        "frame": kp.hard_alpha(frame),
        "layers": {
            "stool": kp.hard_alpha(stool_layer),
            "legs": kp.hard_alpha(legs_layer),
            "body": kp.hard_alpha(body_layer),
            "rear_props": rear_clipped,
            "scene_table": kp.hard_alpha(scene_table_layer),
            "table_props": kp.hard_alpha(table_props),
            "held_props": kp.hard_alpha(held_props),
            "arms_fg": kp.hard_alpha(arms_fg),
            "fx": kp.hard_alpha(fx_layer),
        },
    }
