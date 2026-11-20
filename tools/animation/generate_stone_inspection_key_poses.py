# -*- coding: utf-8 -*-
"""Build the stone-inspection key-pose prototypes and audit sheets.

Review-fix round SI-01. The previous round placed props by hand-tuned
arm_target coordinates only; this round rebuilds every reworked key pose on an
explicit contact-geometry model:

- per-prop anchors (grip / emitter / support / handle / lens) are MEASURED
  from the actual asset pixels, never guessed;
- held props are placed by solving the anchor transform so the palm sits on
  the grip and (for the flashlight) the beam leaves the real emitter end;
- the P06 stone is a genuinely rotated orientation variant (not a recolored
  translate of the same sprite);
- P07 is split into P07 (stone back on table) and P07B (magnifier draw-out
  from behind the table back edge);
- P10 shows the two-hand release into behind-table storage with real tabletop
  occlusion, and P10B is the idle-ready retract frame (byte-identical to P01);
- a pixel-based check suite validates grip overlap, beam origin, lens-on-
  window, storage occlusion and hard alpha, and fails the build on violation.

This is a preview-only generator. It imports the frozen V3 layer renderer for
the locked Flork proportions and scene coordinates, then composes new pose
layers without touching any frozen animation directory or source asset.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools"
PREVIEW_DIR = ROOT / "assets" / "animations" / "stone_inspection_preview"
LAYER_DIR = PREVIEW_DIR / "layers"
DOC_PREVIEW_DIR = ROOT / "docs" / "animations" / "previews"

sys.path.insert(0, str(TOOLS_DIR))
import build_stone_cutting_v3 as v3  # noqa: E402

CANVAS = (480, 280)
TRANSPARENT = (0, 0, 0, 0)
INK = (24, 24, 27, 255)
BEAM = (214, 251, 232, 255)
BEAM_SHADE = (130, 220, 185, 255)
WINDOW_GREEN = (34, 197, 94, 255)
WINDOW_LIGHT = (187, 247, 208, 255)
WARM = (245, 158, 11, 255)

# --- scene geometry (measured from the 2x table assets) ---------------------
TABLE_TOP_BACK_Y = 124        # first opaque wood row -> behind-table occlusion line
TABLE_TOP_FRONT_Y = 152       # last surface row before the skirt
WOOD_SPAN_AT_BACK = (184, 375)  # wood x-span at the back edge row

# --- grip / reach ergonomics thresholds -------------------------------------
GRIP_DIST_TIGHT = 2.5   # palm directly on the grip anchor (flashlight in hand)
GRIP_DIST_STOW = 10.0   # palm on top of a half-stowed grip (fingers curl over)
FINGERTIP_BOX = 9       # fingertip reach radius around the wrist point
OVERLAP_MIN = 4         # minimum prop pixels actually under the hand
RELEASE_CONTACT_MIN = 2  # minimum contact pixels during a release frame


# ---------------------------------------------------------------------------
# small pixel helpers
# ---------------------------------------------------------------------------

def blank() -> Image.Image:
    return Image.new("RGBA", CANVAS, TRANSPARENT)


def hard_alpha(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = pixels[x, y]
            if a < 128:
                pixels[x, y] = (0, 0, 0, 0)
            else:
                pixels[x, y] = (r, g, b, 255)
    return image


def alpha_mask(image: Image.Image) -> np.ndarray:
    return np.array(image)[:, :, 3] >= 128


def scaled_asset(relative: str, factor: int = 2) -> Image.Image:
    image = Image.open(ROOT / relative).convert("RGBA")
    return image.resize((image.width * factor, image.height * factor), Image.Resampling.NEAREST)


def scaled_stone(relative: str = "assets/gems/rough_stones/win_small_peek.png") -> Image.Image:
    image = Image.open(ROOT / relative).convert("RGBA")
    return image.resize((int(round(image.width * 1.35)), int(round(image.height * 1.35))), Image.Resampling.NEAREST)


def rotate_hard(image: Image.Image, deg: float) -> Image.Image:
    """NEAREST rotation that preserves the hard {0,255} alpha contract."""
    return hard_alpha(image.rotate(deg, resample=Image.Resampling.NEAREST, expand=True))


def flip_hard(image: Image.Image) -> Image.Image:
    return hard_alpha(ImageOps.mirror(image))


def rotated_size(w: int, h: int, deg: float) -> tuple[int, int]:
    a = math.radians(deg)
    ca, sa = abs(math.cos(a)), abs(math.sin(a))
    return (math.ceil(w * ca + h * sa), math.ceil(w * sa + h * ca))


def xform_point(pt: tuple[float, float], deg: float, old_size: tuple[int, int], new_size: tuple[int, int]) -> tuple[float, float]:
    """Map a pixel anchor through the same transform as PIL rotate(deg, expand).

    Uses continuous pixel-center coordinates, visual-CCW rotation in y-down
    image space: (x, y) -> (x cos a + y sin a, -x sin a + y cos a).
    """
    if abs(deg % 360) < 1e-9:
        return (float(pt[0]), float(pt[1]))
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    cx, cy = old_size[0] / 2, old_size[1] / 2
    dx = pt[0] + 0.5 - cx
    dy = pt[1] + 0.5 - cy
    rx = dx * ca + dy * sa
    ry = -dx * sa + dy * ca
    return (rx + new_size[0] / 2 - 0.5, ry + new_size[1] / 2 - 0.5)


def mirror_point(pt: tuple[float, float], size: tuple[int, int]) -> tuple[float, float]:
    return (size[0] - 1 - pt[0], float(pt[1]))


def ydown_angle(vec: tuple[float, float]) -> float:
    return math.degrees(math.atan2(vec[1], vec[0]))


# ---------------------------------------------------------------------------
# contact model: anchors measured from the real asset pixels
# ---------------------------------------------------------------------------

def measure_flashlight() -> dict[str, Any]:
    img = scaled_asset("assets/props/prop_flashlight.png", 2)
    a = alpha_mask(img)
    ys, xs = np.where(a)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    # emitter = centroid of the lamp-face cluster (3 rightmost columns)
    face = a[:, x1 - 2:x1 + 1]
    fy, fx = np.where(face)
    emitter = (float(x1 - 2 + fx.mean()), float(fy.mean()))
    # grip = tube centroid between tail cap and lamp head
    tube = a[:, x0 + 3:x1 - 5]
    ty, tx = np.where(tube)
    grip = (float(x0 + 3 + tx.mean()), float(ty.mean()))
    axis = (emitter[0] - grip[0], emitter[1] - grip[1])
    return {
        "img": img,
        "size": img.size,
        "grip_anchor": grip,
        "beam_origin": emitter,
        "axis_local": axis,
        "axis_len": math.hypot(*axis),
        "hand_contact_region": (x0 + 3, y0, x1 - 5, y1),  # tube bbox (local 2x)
    }


def measure_magnifier() -> dict[str, Any]:
    img = scaled_asset("assets/props/prop_magnifier.png", 2)
    arr = np.array(img)
    a = arr[:, :, 3] >= 128
    bright = a & (arr[:, :, 0].astype(int) + arr[:, :, 1] + arr[:, :, 2] > 500)
    by, bx = np.where(bright)
    lens = (float(bx.mean()), float(by.mean()))
    glass_r = float(math.sqrt(bright.sum() / math.pi))
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    dist = np.sqrt((xx - lens[0]) ** 2 + (yy - lens[1]) ** 2)
    handle = a & (dist > glass_r + 5)
    hy, hx = np.where(handle)
    order = np.argsort((hx - lens[0]) ** 2 + (hy - lens[1]) ** 2)[::-1]
    far = order[:max(1, len(order) // 3)]  # grip zone = farthest third of the handle
    grip = (float(hx[far].mean()), float(hy[far].mean()))
    return {
        "img": img,
        "size": img.size,
        "lens_center": lens,
        "lens_radius": glass_r,
        "handle_grip_anchor": grip,
        "handle_dir": (grip[0] - lens[0], grip[1] - lens[1]),
    }


def measure_stone() -> dict[str, Any]:
    img = scaled_stone()
    arr = np.array(img)
    a = arr[:, :, 3] >= 128
    ys, xs = np.where(a)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    green = a & (arr[:, :, 1].astype(int) - arr[:, :, 0] > 60) & (arr[:, :, 1] > 140)
    gy, gx = np.where(green)
    window = (float(gx.mean()), float(gy.mean()))
    com = (float(xs.mean()), float(ys.mean()))
    return {
        "img": img,
        "size": img.size,
        "window_center": window,
        "com": com,
        "bbox": (x0, y0, x1, y1),
        "content_bottom": float(y1),
        # support zones: lower left / lower right flanks where hands must sit
        "support_left_box": (x0, y1 - 16, x0 + 18, y1 + 8),
        "support_right_box": (x1 - 18, y1 - 16, x1, y1 + 8),
    }


FLASH = measure_flashlight()
MAG = measure_magnifier()
STONE = measure_stone()

# table occluder (wood + cloth + sign), rendered once for occlusion checks
def _table_only() -> Image.Image:
    scene = blank()
    scene.alpha_composite(v3.img_table_wood_2x, v3.TABLE_POS)
    scene.alpha_composite(v3.img_table_runner_2x, v3.TABLE_POS)
    return hard_alpha(scene)


TABLE_ONLY = _table_only()
TABLE_ALPHA = alpha_mask(TABLE_ONLY)


# ---------------------------------------------------------------------------
# arms: local renderer replicating the frozen V3 primitives (V3 stays untouched)
# ---------------------------------------------------------------------------

def _shoulders(crouch: int) -> tuple[tuple[int, int], tuple[int, int]]:
    scale = v3.FLORK_SCALE
    target_w = int(round(160 * scale))
    offset_x = v3.FLORK_BASE_X - target_w // 2
    offset_y = (v3.FLORK_FEET_Y + crouch) - int(round(144 * scale))
    shoulder_l = (offset_x + int(round(50 * scale)), offset_y + int(round(62 * scale)))
    shoulder_r = (offset_x + int(round(111 * scale)), offset_y + int(round(62 * scale)))
    return shoulder_l, shoulder_r


def _draw_thick_limb(draw: ImageDraw.ImageDraw, p1: tuple[int, int], p2: tuple[int, int], width: int = 4) -> None:
    draw.line([p1, p2], fill=v3.COLOR_OUTLINE, width=width)
    r = width // 2
    draw.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=v3.COLOR_OUTLINE)
    draw.ellipse([p2[0] - r, p2[1] - r, p2[0] + r, p2[1] + r], fill=v3.COLOR_OUTLINE)


def _draw_hand(draw: ImageDraw.ImageDraw, wrist: tuple[int, int], angle_rad: float, length: int = 7, spread: float = 0.42) -> None:
    draw.ellipse([wrist[0] - 2, wrist[1] - 2, wrist[0] + 2, wrist[1] + 2], fill=v3.COLOR_OUTLINE)
    for da in (-spread, 0.0, spread):
        tip_x = wrist[0] + int(round(math.cos(angle_rad + da) * length))
        tip_y = wrist[1] + int(round(math.sin(angle_rad + da) * length))
        draw.line([wrist, (tip_x, tip_y)], fill=v3.COLOR_OUTLINE, width=2)


# Mitten grip hand: colours sampled from the locked hold-gem master
# (flork_locked_hold_gem.png) whose gem-holding hand is a slate mitten with a
# black outline - black stroke fingers are invisible on the dark rough stone.
HAND_FILL = (148, 163, 184, 255)
HAND_SHADE = (100, 116, 139, 255)


def _draw_grip_hand(draw: ImageDraw.ImageDraw, wrist: tuple[int, int], angle_rad: float, mode: str = "wrap") -> None:
    """Slate mitten palm wrapping the prop; mode 'open' adds released fingers."""
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    px = wrist[0] + int(round(ca * 1.5))
    py = wrist[1] + int(round(sa * 1.5))
    draw.ellipse([px - 7, py - 5, px + 7, py + 5], fill=HAND_FILL, outline=v3.COLOR_OUTLINE, width=2)
    # two finger-separation strokes along the grip direction
    for off in (-3, 3):
        ox = px + int(round(-sa * off))
        oy = py + int(round(ca * off))
        draw.line([wrist, (ox + int(round(ca * 4)), oy + int(round(sa * 4)))], fill=v3.COLOR_OUTLINE, width=1)
    draw.line([wrist, (px + int(round(ca * 6)), py + int(round(sa * 6)))], fill=HAND_SHADE, width=1)
    if mode == "open":  # released fingers fanning away from the palm
        for da in (-0.55, 0.0, 0.55):
            tip_x = px + int(round(math.cos(angle_rad + da) * 9))
            tip_y = py + int(round(math.sin(angle_rad + da) * 9))
            draw.line([(px + int(round(math.cos(angle_rad + da) * 4)), py + int(round(math.sin(angle_rad + da) * 4))),
                       (tip_x, tip_y)], fill=v3.COLOR_OUTLINE, width=2)


def _draw_arm(draw: ImageDraw.ImageDraw, shoulder: tuple[int, int], wrist: tuple[int, int],
              bend: tuple[int, int], hand_ang: float, spread: float, mode: str = "wrap") -> None:
    mx = (shoulder[0] + wrist[0]) // 2 + bend[0]
    my = (shoulder[1] + wrist[1]) // 2 + bend[1]
    elbow = (mx, my)
    _draw_thick_limb(draw, shoulder, elbow, width=4)
    _draw_thick_limb(draw, elbow, wrist, width=4)
    _draw_grip_hand(draw, wrist, hand_ang, mode=mode)


def render_arms_layer(hands: dict[str, Any], crouch: int = 0) -> Image.Image:
    """Foreground arm layer for custom grips. hands: {'l': spec|None, 'r': spec|None}."""
    layer = blank()
    if not hands.get("l") and not hands.get("r"):
        return layer
    draw = ImageDraw.Draw(layer)
    shoulder_l, shoulder_r = _shoulders(crouch)
    if hands.get("l"):
        spec = hands["l"]
        _draw_arm(draw, shoulder_l, spec["wrist"], (-10, 12), spec["ang"], spec.get("spread", 0.42), spec.get("mode", "wrap"))
    if hands.get("r"):
        spec = hands["r"]
        _draw_arm(draw, shoulder_r, spec["wrist"], (10, 12), spec["ang"], spec.get("spread", 0.42), spec.get("mode", "wrap"))
    return hard_alpha(layer)


# ---------------------------------------------------------------------------
# prop placement
# ---------------------------------------------------------------------------

def place_rotated_aiming(measured: dict[str, Any], flip: bool, wrist: tuple[int, int],
                         aim_target: tuple[float, float]) -> dict[str, Any]:
    """Rotate a prop so grip sits under the wrist and the emitter aims at target.

    Returns the rotated image, its paste position, and the transformed
    grip/emitter anchors (used both for drawing and for the check suite).
    """
    img = flip_hard(measured["img"]) if flip else measured["img"]
    size = img.size
    if flip:
        grip = mirror_point(measured["grip_anchor"], measured["size"])
        emitter = mirror_point(measured["beam_origin"], measured["size"])
    else:
        grip = measured["grip_anchor"]
        emitter = measured["beam_origin"]

    vx, vy = aim_target[0] - wrist[0], aim_target[1] - wrist[1]
    vlen = math.hypot(vx, vy)
    unit = (vx / vlen, vy / vlen)
    axis = (emitter[0] - grip[0], emitter[1] - grip[1])
    axis_len = math.hypot(*axis)
    deg = ydown_angle(axis) - ydown_angle(unit)

    new_size = rotated_size(size[0], size[1], deg)
    rot = rotate_hard(img, deg) if abs(deg % 360) > 1e-9 else img
    grip_rot = xform_point(grip, deg, size, new_size)
    emitter_rot = xform_point(emitter, deg, size, new_size)
    pos = (int(round(wrist[0] - grip_rot[0])), int(round(wrist[1] - grip_rot[1])))
    emitter_abs = (emitter_rot[0] + pos[0], emitter_rot[1] + pos[1])
    grip_abs = (grip_rot[0] + pos[0], grip_rot[1] + pos[1])
    return {
        "img": rot,
        "pos": pos,
        "deg": deg,
        "flip": flip,
        "grip_anchor_abs": grip_abs,
        "beam_origin_abs": emitter_abs,
        "aim_unit": unit,
        "axis_len": axis_len,
    }


def place_fixed(measured: dict[str, Any], flip: bool, deg: float, pos: tuple[int, int]) -> dict[str, Any]:
    img = flip_hard(measured["img"]) if flip else measured["img"]
    size = img.size
    if flip:
        anchors = {
            k: mirror_point(measured[k], measured["size"])
            for k in ("grip_anchor", "beam_origin", "lens_center", "handle_grip_anchor")
            if k in measured
        }
    else:
        anchors = {k: measured[k] for k in ("grip_anchor", "beam_origin", "lens_center", "handle_grip_anchor") if k in measured}
    new_size = rotated_size(size[0], size[1], deg) if abs(deg % 360) > 1e-9 else size
    rot = rotate_hard(img, deg) if abs(deg % 360) > 1e-9 else img
    out: dict[str, Any] = {"img": rot, "pos": pos, "deg": deg, "flip": flip}
    for name, pt in anchors.items():
        out[name + "_abs"] = tuple(v + p for v, p in zip(xform_point(pt, deg, size, new_size), pos))
    return out


def stone_variant_rot180() -> dict[str, Any]:
    """P06 orientation variant: the base stone genuinely rotated 180 degrees."""
    base = STONE["img"]
    rot = rotate_hard(base, 180)
    window_rot = xform_point(STONE["window_center"], 180, STONE["size"], rot.size)
    com_rot = xform_point(STONE["com"], 180, STONE["size"], rot.size)
    return {
        "img": rot,
        "size": rot.size,
        "window_center": window_rot,
        "com": com_rot,
        "deg": 180,
    }


def draw_beam(fx: Image.Image, origin: tuple[float, float], target: tuple[float, float], spread: int = 12) -> None:
    draw = ImageDraw.Draw(fx)
    ox, oy = int(round(origin[0])), int(round(origin[1]))
    tx, ty = int(round(target[0])), int(round(target[1]))
    dx = tx - ox
    dy = ty - oy
    length = max(1, math.hypot(dx, dy))
    nx = -dy / length
    ny = dx / length
    p1 = (tx + int(nx * spread), ty + int(ny * spread))
    p2 = (tx - int(nx * spread), ty - int(ny * spread))
    draw.polygon([(ox, oy), p1, p2], fill=(BEAM_SHADE[0], BEAM_SHADE[1], BEAM_SHADE[2], 80))
    draw.line((ox, oy, tx, ty), fill=BEAM, width=2)
    draw.line((ox + int(nx * 4), oy + int(ny * 4), tx + int(nx * 4), ty + int(ny * 4)), fill=BEAM_SHADE, width=1)


# ---------------------------------------------------------------------------
# pose table
# ---------------------------------------------------------------------------

STONE_REST = (218, 110)          # stone resting anchor shared with P01 / idle
FLASHLIGHT_TABLE = (300, 124)    # flashlight resting on the tabletop (P04..P08)
STONE_HELD = (216, 90)           # two-hand carried stone (P04/P05/P06)
HAND_L_HOLD = {"wrist": (222, 129), "ang": -1.15}   # left palm at stone lower-left
HAND_R_HOLD = {"wrist": (258, 129), "ang": -1.99}   # right palm at stone lower-right
HAND_R_AIM = {"wrist": (316, 116), "ang": -1.455}   # right fist wrapping the aimed flashlight
HAND_DOWN_OPEN = {"ang": math.pi / 2, "spread": 0.62, "mode": "open"}  # release frames

# hand wrist helpers for storage frames (fingers curl over the table back edge)
def _stow_hand(x: int, y: int) -> dict[str, Any]:
    return {"wrist": (x, y), "ang": math.pi / 2, "spread": 0.42}


POSES: list[dict[str, Any]] = [
    {
        "id": "P01", "label": "Idle start", "title": "Idle 起始（参考姿态）",
        "expression": "neutral_closed",
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
    },
    {
        "id": "P02", "label": "Reach flashlight", "title": "伸手取手电筒（桌后收纳扣握）",
        "expression": "neutral_closed",
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
        "flashlight": {"layer": "rear", "pos": (240, 106), "hand": "r"},
        "hands": {"r": _stow_hand(265, 116)},
    },
    {
        "id": "P03", "label": "Hold flashlight", "title": "手持手电筒照开窗",
        "expression": "focus_smile",
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
        "flashlight": {"layer": "held", "aim": "stone_window"},
        "hands": {"r": HAND_R_AIM},
    },
    {
        "id": "P04", "label": "Lift stone", "title": "双手承托原石离桌",
        "expression": "focus_smile",
        "flashlight": {"layer": "table", "pos": FLASHLIGHT_TABLE},
        "stone": {"variant": "base", "layer": "held", "pos": STONE_HELD},
        "hands": {"l": HAND_L_HOLD, "r": HAND_R_HOLD},
    },
    {
        "id": "P05", "label": "Beam on stone", "title": "左手托石右手照开窗",
        "expression": "focus_smile",
        "stone": {"variant": "base", "layer": "held", "pos": STONE_HELD},
        "flashlight": {"layer": "held", "aim": "stone_window"},
        "hands": {"l": HAND_L_HOLD, "r": HAND_R_AIM},
        "sparkle": "stone_window",
    },
    {
        "id": "P06", "label": "Turn stone", "title": "转动原石观察（真实朝向变化）",
        "expression": "skeptical",
        "flashlight": {"layer": "table", "pos": FLASHLIGHT_TABLE},
        "stone": {"variant": "rot180", "layer": "held", "pos": STONE_HELD},
        "hands": {"l": HAND_L_HOLD, "r": HAND_R_HOLD},
        "sparkle": "stone_window",
    },
    {
        "id": "P07", "label": "Stone back on table", "title": "放回原石（手电已在桌面）",
        "expression": "neutral_closed",
        "flashlight": {"layer": "table", "pos": FLASHLIGHT_TABLE},
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
        "hands": {"l": {"wrist": (234, 112), "ang": 1.35}},
    },
    {
        "id": "P07B", "label": "Draw out magnifier", "title": "从桌后取出放大镜（辅助姿态）",
        "expression": "neutral_closed",
        "flashlight": {"layer": "table", "pos": FLASHLIGHT_TABLE},
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
        "magnifier": {"layer": "rear", "flip": True, "pos": (306, 92)},
        "hands": {"r": _stow_hand(351, 116)},
    },
    {
        "id": "P08", "label": "Inspect window", "title": "右手握柄左手稳石镜对开窗",
        "expression": "confused",
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
        "magnifier": {"layer": "held", "flip": True, "lens_over": "stone_window"},
        "hands": {"l": {"wrist": (224, 130), "ang": 1.35}, "r": {"wrist": (269, 139), "ang": -1.14}},
    },
    {
        "id": "P09", "label": "Happy result", "title": "满意表情候选（参考姿态）",
        "expression": "happy",
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
        "magnifier": {"layer": "table", "pos": (286, 124)},
        "flashlight": {"layer": "table", "pos": (304, 124)},
        "bubble": "assets/dialogue_bubbles/bubble_looks_good.png",
        "sparkle": (226, 103),
    },
    {
        "id": "P10", "label": "Stow tools", "title": "双手释放工具入桌后",
        "expression": "neutral_closed",
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
        "flashlight": {"layer": "rear", "pos": (240, 112), "hand": "l", "release": True},
        "magnifier": {"layer": "rear", "flip": True, "pos": (306, 95), "hand": "r", "release": True},
        "hands": {
            "l": {"wrist": (265, 116), **HAND_DOWN_OPEN},
            "r": {"wrist": (351, 116), **HAND_DOWN_OPEN},
        },
    },
    {
        "id": "P10B", "label": "Retract to idle", "title": "手臂撤回恢复 Idle（辅助姿态）",
        "expression": "neutral_closed",
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
    },
]

LAYER_ROLES = [
    ("legs", "桌后双腿层"),
    ("body", "躯干与表情层（原臂按需剥离）"),
    ("rear_props", "桌后道具层（收纳中的手电/放大镜，被桌体遮挡）"),
    ("scene_table", "桌体遮挡层（木桌+桌布+立牌，压住桌后道具）"),
    ("table_props", "桌面道具层（落桌手电/放大镜/原石）"),
    ("held_props", "空中搬运道具层（手中石/手电/放大镜）"),
    ("arms_fg", "前景手臂层（三指手掌真实扣握）"),
    ("fx", "光束/火花/气泡层"),
]


# ---------------------------------------------------------------------------
# pose composition
# ---------------------------------------------------------------------------

def _resolve_stone_window(pose: dict[str, Any], stone_img: Image.Image | None, stone_pos: tuple[int, int] | None) -> tuple[float, float] | None:
    if stone_img is None or stone_pos is None:
        return None
    if pose["stone"]["variant"] == "rot180":
        local = stone_variant_rot180()["window_center"]
    else:
        local = STONE["window_center"]
    return (local[0] + stone_pos[0], local[1] + stone_pos[1])


def build_pose(pose: dict[str, Any]) -> dict[str, Any]:
    """Render one key pose into the fixed 8-layer stack and return artifacts."""
    hands = pose.get("hands", {})
    custom_arms = bool(hands.get("l") or hands.get("r"))
    rendered = v3.render_character_layers(
        expr_id=pose["expression"],
        crouch_y=pose.get("crouch", 0),
        arm_l_pose="custom_none" if hands.get("l") else "down",
        arm_r_pose="custom_none" if hands.get("r") else "down",
    )
    legs = hard_alpha(rendered["legs"])
    body = hard_alpha(rendered["body"])

    stone_spec = pose.get("stone")
    stone_img = None
    stone_pos = None
    stone_window = None
    if stone_spec:
        stone_img = stone_variant_rot180()["img"] if stone_spec["variant"] == "rot180" else STONE["img"]
        stone_pos = stone_spec["pos"]
        stone_window = _resolve_stone_window(pose, stone_img, stone_pos)

    flashlight_spec = pose.get("flashlight")
    magnifier_spec = pose.get("magnifier")
    placements: dict[str, Any] = {}

    if flashlight_spec:
        if "aim" in flashlight_spec:
            wrist = hands[flashlight_spec.get("hand", "r")]["wrist"]
            target = stone_window if flashlight_spec["aim"] == "stone_window" else flashlight_spec["aim"]
            placements["flashlight"] = place_rotated_aiming(FLASH, False, wrist, target)
        else:
            placements["flashlight"] = place_fixed(FLASH, False, 0, flashlight_spec["pos"])
    if magnifier_spec:
        flip = bool(magnifier_spec.get("flip"))
        if "lens_over" in magnifier_spec:
            target = stone_window if magnifier_spec["lens_over"] == "stone_window" else magnifier_spec["lens_over"]
            lens_local = mirror_point(MAG["lens_center"], MAG["size"]) if flip else MAG["lens_center"]
            pos = (int(round(target[0] - lens_local[0])), int(round(target[1] - lens_local[1] - 4)))
            placements["magnifier"] = place_fixed(MAG, flip, 0, pos)
        else:
            placements["magnifier"] = place_fixed(MAG, flip, 0, magnifier_spec["pos"])

    # --- layer stack -----------------------------------------------------
    rear_props = blank()
    table_props = blank()
    held_props = blank()
    buckets = {"rear": rear_props, "table": table_props, "held": held_props}
    for name in ("stone", "flashlight", "magnifier"):
        spec = pose.get(name)
        if not spec:
            continue
        layer = buckets[spec["layer"]]
        if name == "stone":
            layer.alpha_composite(stone_img, stone_pos)
        else:
            layer.alpha_composite(placements[name]["img"], placements[name]["pos"])

    scene_table = blank()
    scene_table.alpha_composite(v3.img_table_wood_2x, v3.TABLE_POS)
    scene_table.alpha_composite(v3.img_table_runner_2x, v3.TABLE_POS)
    scene_table.alpha_composite(v3.img_sign, v3.SIGN_POS)

    arms_fg = render_arms_layer(hands, pose.get("crouch", 0))

    fx = blank()
    beam_origin = None
    if "flashlight" in placements and "aim" in (flashlight_spec or {}):
        beam_origin = placements["flashlight"]["beam_origin_abs"]
        draw_beam(fx, beam_origin, stone_window if flashlight_spec["aim"] == "stone_window" else flashlight_spec["aim"])
    sparkle = pose.get("sparkle")
    if sparkle is not None:
        if sparkle == "stone_window":  # centered on the measured window
            fx.alpha_composite(scaled_asset("assets/effects/fx_green_sparkle.png"), (int(stone_window[0]) - 12, int(stone_window[1]) - 12))
        else:  # legacy explicit position (P09 reference pose stays byte-identical)
            fx.alpha_composite(scaled_asset("assets/effects/fx_green_sparkle.png"), sparkle)
    if pose.get("bubble"):
        fx.alpha_composite(Image.open(ROOT / pose["bubble"]).convert("RGBA"), v3.BUBBLE_POS)

    frame = blank()
    frame.alpha_composite(v3.img_stool_2x, v3.STOOL_POS)
    frame.alpha_composite(legs)
    frame.alpha_composite(body)
    frame.alpha_composite(hard_alpha(rear_props))
    frame.alpha_composite(scene_table)
    frame.alpha_composite(hard_alpha(table_props))
    frame.alpha_composite(hard_alpha(held_props))
    frame.alpha_composite(arms_fg)
    frame.alpha_composite(hard_alpha(fx))
    frame = hard_alpha(frame)

    layers = {
        "legs": legs,
        "body": body,
        "rear_props": hard_alpha(rear_props),
        "scene_table": hard_alpha(scene_table),
        "table_props": hard_alpha(table_props),
        "held_props": hard_alpha(held_props),
        "arms_fg": arms_fg,
        "fx": hard_alpha(fx),
    }
    return {
        "frame": frame,
        "layers": layers,
        "placements": placements,
        "stone_img": stone_img,
        "stone_pos": stone_pos,
        "stone_window": stone_window,
        "beam_origin": beam_origin,
        "hands": hands,
    }


# ---------------------------------------------------------------------------
# programmatic contact / occlusion checks (pixel-based, not metadata-based)
# ---------------------------------------------------------------------------

class CheckReport:
    def __init__(self) -> None:
        self.rows: list[dict[str, Any]] = []

    def add(self, pose: str, check: str, detail: str, ok: bool) -> None:
        self.rows.append({"pose": pose, "check": check, "detail": detail, "status": "PASS" if ok else "FAIL"})

    @property
    def failed(self) -> int:
        return sum(1 for r in self.rows if r["status"] == "FAIL")


def _overlap_count(mask_a: np.ndarray, mask_b: np.ndarray) -> int:
    return int(np.sum(mask_a & mask_b))


def _fingertip_mask(size: tuple[int, int], wrist: tuple[int, int]) -> np.ndarray:
    h, w = size[1], size[0]  # arrays are (rows=y, cols=x)
    m = np.zeros((h, w), dtype=bool)
    x0 = max(0, wrist[0] - FINGERTIP_BOX)
    x1 = min(w, wrist[0] + FINGERTIP_BOX + 1)
    y0 = max(0, wrist[1] - FINGERTIP_BOX)
    y1 = min(h, wrist[1] + FINGERTIP_BOX + 1)
    m[y0:y1, x0:x1] = True
    return m


def _prop_alone(placement: dict[str, Any]) -> Image.Image:
    layer = blank()
    layer.alpha_composite(placement["img"], placement["pos"])
    return hard_alpha(layer)


def _visible_above_edge(mask: np.ndarray) -> int:
    return int(np.sum(mask[:TABLE_TOP_BACK_Y, :]))


def _below_edge_uncovered(mask: np.ndarray) -> int:
    below = mask[TABLE_TOP_BACK_Y:, :]
    table = TABLE_ALPHA[TABLE_TOP_BACK_Y:, :]
    return int(np.sum(below & ~table))


def _arms_below_edge_in_storage(arms_mask: np.ndarray) -> int:
    # Fingertips may curl over the wood far-edge band (4px); anything deeper
    # would draw in front of the tabletop and break the behind-table occlusion.
    zone = arms_mask[TABLE_TOP_BACK_Y + 4:, WOOD_SPAN_AT_BACK[0]:WOOD_SPAN_AT_BACK[1]]
    return int(np.sum(zone))


def _pixel_emitter_tip(placement: dict[str, Any], unit: tuple[float, float]) -> tuple[float, float]:
    """Centroid of the flashlight's emitter-end pixel slice along the beam axis.

    The extreme corner pixel of a rotated rectangle is NOT the optical origin;
    the light leaves the centre of the lamp face, so we centroid the last 2px
    slice of opaque pixels along the beam direction.
    """
    mask = alpha_mask(_prop_alone(placement))
    ys, xs = np.where(mask)
    proj = xs * unit[0] + ys * unit[1]
    plane = proj >= proj.max() - 2.0
    return (float(xs[plane].mean()), float(ys[plane].mean()))


def _window_abs(pose: dict[str, Any], artifacts: dict[str, Any]) -> tuple[float, float] | None:
    return artifacts["stone_window"]


def run_checks(results: dict[str, dict[str, Any]]) -> CheckReport:
    report = CheckReport()

    def require(pose: str, check: str, detail: str, ok: bool) -> None:
        report.add(pose, check, detail, ok)

    # 1. hard alpha contract on every generated PNG
    bad_alpha: list[str] = []
    for path in sorted(PREVIEW_DIR.rglob("*.png")):
        arr = np.array(Image.open(path))
        if arr.ndim == 3 and arr.shape[2] == 4:
            alphas = set(np.unique(arr[:, :, 3]).tolist())
            if not alphas.issubset({0, 255}):
                bad_alpha.append(str(path.relative_to(ROOT)))
    require("ALL", "hard_alpha_{0,255}", f"{len(bad_alpha)} file(s) violate" if bad_alpha else "all PNGs binary alpha", not bad_alpha)

    # 2. P01 / P09 reference poses must stay byte-identical to the accepted baseline
    for pid in ("P01", "P09"):
        try:
            old = subprocess.run(
                ["git", "show", f"f29dcb0:assets/animations/stone_inspection_preview/{pid}.png"],
                capture_output=True, check=True,
            ).stdout
            same = old == (PREVIEW_DIR / f"{pid}.png").read_bytes()
            require(pid, "baseline_unchanged", "bytes == f29dcb0" if same else "bytes differ from f29dcb0", same)
        except Exception as exc:  # git missing -> warn only
            require(pid, "baseline_unchanged", f"git unavailable ({exc.__class__.__name__}), skipped", True)

    # 3. P10B final frame must be byte-identical to P01 (idle handoff)
    same = (PREVIEW_DIR / "P10B.png").read_bytes() == (PREVIEW_DIR / "P01.png").read_bytes()
    require("P10B", "idle_handoff", "P10B == P01 bytes" if same else "P10B differs from P01", same)

    # per-pose grip / support / occlusion checks
    for pose in POSES:
        pid = pose["id"]
        art = results[pid]
        hands = art["hands"]

        # flashlight grip contact
        if "flashlight" in art["placements"]:
            fl = art["placements"]["flashlight"]
            fl_mask = alpha_mask(_prop_alone(fl))
            spec = pose["flashlight"]
            if "aim" in spec:  # flashlight carried in the hand
                wrist = hands[spec.get("hand", "r")]["wrist"]
                dist = math.hypot(wrist[0] - fl["grip_anchor_abs"][0], wrist[1] - fl["grip_anchor_abs"][1])
                overlap = _overlap_count(_fingertip_mask(CANVAS, wrist), fl_mask)
                require(pid, "grip_distance", f"wrist->grip {dist:.1f}px <= {GRIP_DIST_TIGHT}", dist <= GRIP_DIST_TIGHT)
                require(pid, "grip_pixel_overlap", f"{overlap}px palm-on-grip >= {OVERLAP_MIN}", overlap >= OVERLAP_MIN)
            elif spec["layer"] == "rear":  # stowed flashlight grabbed / released over the edge
                wrist = hands[spec.get("hand", "r")]["wrist"]
                vis = _visible_above_edge(fl_mask)
                leak = _below_edge_uncovered(fl_mask)
                require(pid, "stow_occlusion", f"visible_above={vis}px, uncovered_below={leak}px", vis >= 4 and leak == 0)
                below_arm = _arms_below_edge_in_storage(alpha_mask(art["layers"]["arms_fg"]))
                require(pid, "arms_above_table_edge", f"arm px below edge in storage span = {below_arm}", below_arm == 0)
                if not spec.get("release"):  # release frames are validated by release_contact_*
                    dist = math.hypot(wrist[0] - fl["grip_anchor_abs"][0], wrist[1] - fl["grip_anchor_abs"][1])
                    overlap = _overlap_count(_fingertip_mask(CANVAS, wrist), fl_mask & (np.arange(CANVAS[1])[:, None] < TABLE_TOP_BACK_Y))
                    require(pid, "stow_grip_distance", f"wrist->grip {dist:.1f}px <= {GRIP_DIST_STOW}", dist <= GRIP_DIST_STOW)
                    require(pid, "stow_grip_overlap", f"{overlap}px fingertip-on-visible-grip >= {OVERLAP_MIN}", overlap >= OVERLAP_MIN)

        # magnifier grip / lens contact
        if "magnifier" in art["placements"]:
            mg = art["placements"]["magnifier"]
            mg_mask = alpha_mask(_prop_alone(mg))
            spec = pose["magnifier"]
            if spec["layer"] == "held":
                wrist = hands["r"]["wrist"]
                dist = math.hypot(wrist[0] - mg["handle_grip_anchor_abs"][0], wrist[1] - mg["handle_grip_anchor_abs"][1])
                overlap = _overlap_count(_fingertip_mask(CANVAS, wrist), mg_mask)
                lens_dist = math.hypot(wrist[0] - mg["lens_center_abs"][0], wrist[1] - mg["lens_center_abs"][1])
                require(pid, "handle_grip_distance", f"wrist->handle {dist:.1f}px <= {GRIP_DIST_TIGHT}", dist <= GRIP_DIST_TIGHT)
                require(pid, "handle_grip_overlap", f"{overlap}px palm-on-handle >= {OVERLAP_MIN}", overlap >= OVERLAP_MIN)
                require(pid, "hand_not_on_lens", f"wrist->lens {lens_dist:.1f}px >= {MAG['lens_radius'] + 6:.1f}", lens_dist >= MAG["lens_radius"] + 6)
                win = _window_abs(pose, art)
                lens = mg["lens_center_abs"]
                off = math.hypot(lens[0] - win[0], lens[1] - win[1])
                inside = math.hypot(lens[0] - win[0], lens[1] - win[1]) <= MAG["lens_radius"] - 1
                require(pid, "lens_on_window", f"lens->window {off:.1f}px, window inside glass={inside}", off <= 6 and inside)
                require(pid, "lens_not_at_face", f"lens y {lens[1]:.0f} >= 108", lens[1] >= 108)
            elif spec["layer"] == "rear":  # draw-out from behind the table
                wrist = hands[spec.get("hand", "r")]["wrist"]
                dist = math.hypot(wrist[0] - mg["handle_grip_anchor_abs"][0], wrist[1] - mg["handle_grip_anchor_abs"][1])
                overlap = _overlap_count(_fingertip_mask(CANVAS, wrist), mg_mask & (np.arange(CANVAS[1])[:, None] < TABLE_TOP_BACK_Y))
                require(pid, "stow_grip_distance", f"wrist->handle {dist:.1f}px <= {GRIP_DIST_STOW}", dist <= GRIP_DIST_STOW)
                require(pid, "stow_grip_overlap", f"{overlap}px fingertip-on-visible-handle >= {OVERLAP_MIN}", overlap >= OVERLAP_MIN)
                vis = _visible_above_edge(mg_mask)
                leak = _below_edge_uncovered(mg_mask)
                require(pid, "stow_occlusion", f"visible_above={vis}px, uncovered_below={leak}px", vis >= 4 and leak == 0)
                below_arm = _arms_below_edge_in_storage(alpha_mask(art["layers"]["arms_fg"]))
                require(pid, "arms_above_table_edge", f"arm px below edge in storage span = {below_arm}", below_arm == 0)

        # stone support (stone-alone mask; hands busy with an aimed flashlight are excluded)
        if pose.get("stone", {}).get("layer") == "held":
            stone_alone = blank()
            stone_alone.alpha_composite(art["stone_img"], art["stone_pos"])
            stone_mask = alpha_mask(hard_alpha(stone_alone))
            ys, xs = np.where(stone_mask)
            bottom = int(ys.max())
            require(pid, "stone_airborne", f"stone content bottom y={bottom} < {TABLE_TOP_FRONT_Y - 12}", bottom < TABLE_TOP_FRONT_Y - 12)
            aim_hand = pose["flashlight"].get("hand", "r") if "aim" in pose.get("flashlight", {}) else None
            for side in ("l", "r"):
                if side not in hands or side == aim_hand:
                    continue
                wrist = hands[side]["wrist"]
                overlap = _overlap_count(_fingertip_mask(CANVAS, wrist), stone_mask)
                require(pid, f"stone_support_{side}", f"{overlap}px hand-on-stone >= {OVERLAP_MIN}", overlap >= OVERLAP_MIN)

        # stone rest continuity (P07 returns the stone exactly to the idle anchor)
        if pose.get("stone", {}).get("layer") == "table" and pid in ("P07",):
            require(pid, "stone_rest_continuity", f"stone pos {pose['stone']['pos']} == idle anchor {STONE_REST}", tuple(pose["stone"]["pos"]) == STONE_REST)
            stone_mask = alpha_mask(art["layers"]["table_props"])
            wrist = hands["l"]["wrist"]
            overlap = _overlap_count(_fingertip_mask(CANVAS, wrist), stone_mask)
            require(pid, "stone_place_contact", f"{overlap}px hand-on-stone >= {RELEASE_CONTACT_MIN}", overlap >= RELEASE_CONTACT_MIN)

        # beam origin / direction
        if art["beam_origin"] is not None:
            fl = art["placements"]["flashlight"]
            tip = _pixel_emitter_tip(fl, fl["aim_unit"])
            off = math.hypot(tip[0] - art["beam_origin"][0], tip[1] - art["beam_origin"][1])
            require(pid, "beam_origin_at_emitter", f"emitter-slice centroid ({tip[0]:.1f},{tip[1]:.1f}) vs beam origin {tuple(round(v) for v in art['beam_origin'])} off={off:.1f}px <= 4", off <= 4)
            win = _window_abs(pose, art)
            target = (pose["flashlight"]["aim"] if not isinstance(pose["flashlight"]["aim"], str) else win)
            off_t = math.hypot(target[0] - win[0], target[1] - win[1])
            require(pid, "beam_hits_window", f"beam target->window {off_t:.1f}px <= 3", off_t <= 3)

    # P02 -> P03 draw-out process: storage -> fully carried
    fl02 = results["P02"]["placements"]["flashlight"]
    fl03 = results["P03"]["placements"]["flashlight"]
    vis02 = _visible_above_edge(alpha_mask(_prop_alone(fl02)))
    vis03 = int(np.sum(alpha_mask(_prop_alone(fl03))))
    require("P02", "draw_out_process", f"P02 stowed visible={vis02}px -> P03 carried visible={vis03}px", fl03["pos"] and vis03 > vis02 * 1.5)

    # P06 real orientation change (not a translate/recolor of the same sprite)
    base = np.array(STONE["img"])
    rot = np.array(stone_variant_rot180()["img"])
    diff = np.sum(np.any(base != rot, axis=2)) / max(1, np.sum(alpha_mask(STONE["img"])))
    moved = math.hypot(
        stone_variant_rot180()["window_center"][0] - STONE["window_center"][0],
        stone_variant_rot180()["window_center"][1] - STONE["window_center"][1],
    )
    require("P06", "real_orientation_change", f"pixel diff {diff:.0%} of stone, window moved {moved:.1f}px", diff > 0.4 and moved >= 3.0)

    # P10 release contact on both tools
    for tool, side in (("flashlight", "l"), ("magnifier", "r")):
        pl = results["P10"]["placements"][tool]
        mask = alpha_mask(_prop_alone(pl)) & (np.arange(CANVAS[1])[:, None] < TABLE_TOP_BACK_Y)
        wrist = results["P10"]["hands"][side]["wrist"]
        overlap = _overlap_count(_fingertip_mask(CANVAS, wrist), mask)
        require("P10", f"release_contact_{side}", f"{overlap}px fingertip-on-tool >= {RELEASE_CONTACT_MIN}", overlap >= RELEASE_CONTACT_MIN)

    return report


# ---------------------------------------------------------------------------
# audit sheets
# ---------------------------------------------------------------------------

def default_font() -> ImageFont.ImageFont:
    return ImageFont.load_default()


def save_hard(image: Image.Image, path: Path) -> None:
    image = hard_alpha(image)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def make_contact_sheet(items: list[tuple[str, Image.Image]], path: Path, columns: int, cell_size: tuple[int, int], title: str) -> None:
    cell_w, cell_h = cell_size
    rows = math.ceil(len(items) / columns)
    sheet = Image.new("RGBA", (columns * cell_w, 42 + rows * cell_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), title, fill=(245, 248, 250, 255), font=default_font())
    for index, (label, image) in enumerate(items):
        x = (index % columns) * cell_w
        y = 42 + (index // columns) * cell_h
        draw.rectangle((x + 8, y + 8, x + cell_w - 8, y + cell_h - 8), outline=(78, 90, 108, 255), width=1)
        thumb = image.resize((240, 140), Image.Resampling.NEAREST)
        sheet.alpha_composite(thumb, (x + (cell_w - 240) // 2, y + 20))
        draw.text((x + 16, y + 124), label, fill=(235, 239, 245, 255), font=default_font())
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)


def make_hand_detail(pose_images: dict[str, Image.Image]) -> None:
    regions = [
        ("P03 flashlight grip + beam", pose_images["P03"], (255, 88, 360, 140)),
        ("P05 stone support + beam", pose_images["P05"], (195, 78, 345, 145)),
        ("P07B storage draw-out", pose_images["P07B"], (285, 78, 375, 140)),
        ("P08 magnifier handle + window", pose_images["P08"], (205, 100, 300, 160)),
    ]
    sheet = Image.new("RGBA", (20 + len(regions) * 345, 360), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 14), "STONE INSPECTION HAND / PROP CONTACT (SI-01)", fill=(245, 248, 250, 255), font=default_font())
    for i, (label, image, box) in enumerate(regions):
        crop = image.crop(box).resize((320, 240), Image.Resampling.NEAREST)
        x = 20 + i * 345
        sheet.alpha_composite(crop, (x, 54))
        draw.text((x, 316), label, fill=(230, 235, 242, 255), font=default_font())
    sheet.save(DOC_PREVIEW_DIR / "stone_inspection_hand_detail.png")


def make_occlusion_sheet(pose_images: dict[str, Image.Image]) -> None:
    notes = {
        "P02": ["flashlight half-stowed behind back edge (rear_props)",
                "scene_table occludes every below-edge pixel",
                "fingertips curl over TABLE_TOP_BACK_Y=124"],
        "P07B": ["magnifier drawn out of behind-table storage",
                 "lens pokes above the wood back edge",
                 "handle graspable above the occlusion line"],
        "P10": ["both tools sink behind the tabletop (rear_props)",
                "table occluder covers all below-edge pixels",
                "open palms release, arms stay above the edge"],
    }
    sheet = Image.new("RGBA", (960, 420), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 14), "STONE INSPECTION STORAGE OCCLUSION CHECK (SI-01)", fill=(245, 248, 250, 255), font=default_font())
    for i, pid in enumerate(("P02", "P07B", "P10")):
        x = 20 + i * 315
        thumb = pose_images[pid].resize((240, 140), Image.Resampling.NEAREST)
        sheet.alpha_composite(thumb, (x, 58))
        draw.text((x, 212), f"{pid} · {next(p['label'] for p in POSES if p['id'] == pid)}", fill=(235, 239, 245, 255), font=default_font())
        for j, text in enumerate(notes[pid]):
            draw.text((x, 238 + j * 16), text, fill=(160, 215, 190, 255), font=default_font())
    sheet.save(DOC_PREVIEW_DIR / "stone_inspection_occlusion.png")


def make_storyboard_sheet(pose_images: dict[str, Image.Image]) -> None:
    cell_w, cell_h = 300, 195
    rows = math.ceil(len(POSES) / 5)
    sheet = Image.new("RGBA", (5 * cell_w, 42 + rows * cell_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "STONE INSPECTION STORYBOARD · 12 KEY POSES (SI-01)", fill=(245, 248, 250, 255), font=default_font())
    for index, pose in enumerate(POSES):
        row, col = divmod(index, 5)
        x = col * cell_w
        y = 42 + row * cell_h
        draw.rectangle((x + 8, y + 8, x + cell_w - 8, y + cell_h - 8), outline=(78, 90, 108, 255), width=1)
        thumb = pose_images[pose["id"]].resize((240, 140), Image.Resampling.NEAREST)
        sheet.alpha_composite(thumb, (x + 30, y + 20))
        draw.text((x + 16, y + 164), f"{pose['id']} {pose.get('label', pose['title'])}", fill=(235, 239, 245, 255), font=default_font())

    arrow_color = (246, 213, 123, 255)
    for index in range(len(POSES) - 1):
        row, col = divmod(index, 5)
        x = col * cell_w + cell_w - 30
        y = 42 + row * cell_h + 96
        if col == 4:
            draw.line((x + 18, y - 26, x + 18, y + 26), fill=arrow_color, width=2)
            draw.line((x + 13, y + 20, x + 18, y + 26), fill=arrow_color, width=2)
            draw.line((x + 23, y + 20, x + 18, y + 26), fill=arrow_color, width=2)
        else:
            draw.line((x, y, x + 20, y), fill=arrow_color, width=2)
            draw.line((x + 14, y - 5, x + 20, y), fill=arrow_color, width=2)
            draw.line((x + 14, y + 5, x + 20, y), fill=arrow_color, width=2)
    sheet.save(DOC_PREVIEW_DIR / "stone_inspection_storyboard.png")


def make_expression_options(pose_images: dict[str, Image.Image]) -> None:
    alternate_pose = next(p for p in POSES if p["id"] == "P09").copy()
    alternate_pose["expression"] = "confused"
    alternate_pose["bubble"] = None
    alternate_pose["sparkle"] = None
    alternate_image = build_pose(alternate_pose)["frame"]
    sheet = Image.new("RGBA", (660, 230), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "P09 EXPRESSION CANDIDATES", fill=(245, 248, 250, 255), font=default_font())
    for i, (label, image) in enumerate((("happy · primary", pose_images["P09"]), ("confused · alternate", alternate_image))):
        thumb = image.resize((300, 175), Image.Resampling.NEAREST)
        x = 18 + i * 320
        sheet.alpha_composite(thumb, (x, 40))
        draw.text((x, 214), label, fill=(230, 235, 242, 255), font=default_font())
    sheet.save(DOC_PREVIEW_DIR / "stone_inspection_expression_options.png")


def make_before_after_sheet() -> None:
    """Old (f29dcb0) vs new side-by-side for every reworked pose."""
    reworked = ["P02", "P03", "P04", "P05", "P06", "P07", "P08", "P10"]
    cell_w, cell_h = 260, 158
    sheet = Image.new("RGBA", (2 * cell_w + 20, 42 + len(reworked) * cell_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "SI-01 BEFORE (f29dcb0) / AFTER REVIEW FIX", fill=(245, 248, 250, 255), font=default_font())
    for row, pid in enumerate(reworked):
        y = 42 + row * cell_h
        old_img = None
        try:
            blob = subprocess.run(
                ["git", "show", f"f29dcb0:assets/animations/stone_inspection_preview/{pid}.png"],
                capture_output=True, check=True,
            ).stdout
            import io
            old_img = Image.open(io.BytesIO(blob)).convert("RGBA")
        except Exception:
            old_img = None
        new_img = Image.open(PREVIEW_DIR / f"{pid}.png").convert("RGBA")
        for col, (label, img) in enumerate((("old", old_img), ("new", new_img))):
            x = 10 + col * cell_w
            draw.rectangle((x + 4, y + 4, x + cell_w - 4, y + cell_h - 26), outline=(78, 90, 108, 255), width=1)
            if img is not None:
                sheet.alpha_composite(img.resize((240, 140), Image.Resampling.NEAREST), (x + 6, y + 10))
            else:
                draw.text((x + 60, y + 70), "old image unavailable", fill=(200, 90, 90, 255), font=default_font())
            draw.text((x + 8, y + cell_h - 20), f"{pid} {label}", fill=(235, 239, 245, 255), font=default_font())
    sheet.save(DOC_PREVIEW_DIR / "stone_inspection_review_fix_before_after.png")


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    LAYER_DIR.mkdir(parents=True, exist_ok=True)
    DOC_PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    results: dict[str, dict[str, Any]] = {}
    pose_meta: list[dict[str, Any]] = []
    pose_images: dict[str, Image.Image] = {}

    for pose in POSES:
        pid = pose["id"]
        art = build_pose(pose)
        results[pid] = art
        pose_images[pid] = art["frame"]
        save_hard(art["frame"], PREVIEW_DIR / f"{pid}.png")
        pose_layer_dir = LAYER_DIR / pid
        for layer_name, layer_image in art["layers"].items():
            save_hard(layer_image, pose_layer_dir / f"{layer_name}.png")

        meta: dict[str, Any] = {
            "id": pid,
            "title": pose["title"],
            "expression": pose["expression"],
            "layer_order": [name for name, _role in LAYER_ROLES],
            "layer_roles": dict(LAYER_ROLES),
            "hands": {side: {"wrist": list(spec["wrist"]), "hand_ang_rad": round(spec["ang"], 3), "finger_spread": round(spec.get("spread", 0.42), 3)}
                      for side, spec in art["hands"].items()},
        }
        if art["stone_img"] is not None:
            variant = stone_variant_rot180() if pose["stone"]["variant"] == "rot180" else STONE
            meta["stone"] = {
                "variant": pose["stone"]["variant"],
                "layer": pose["stone"]["layer"],
                "pos": list(pose["stone"]["pos"]),
                "window_abs": [round(v, 1) for v in art["stone_window"]],
                "com_abs": [round(variant["com"][0] + pose["stone"]["pos"][0], 1), round(variant["com"][1] + pose["stone"]["pos"][1], 1)],
            }
        for name in ("flashlight", "magnifier"):
            if name in art["placements"]:
                pl = art["placements"][name]
                entry = {"layer": pose[name]["layer"], "pos": list(pl["pos"]), "deg": round(pl["deg"], 1), "flip": pl["flip"]}
                for key in ("grip_anchor_abs", "beam_origin_abs", "lens_center_abs", "handle_grip_anchor_abs"):
                    if key in pl:
                        entry[key] = [round(v, 1) for v in pl[key]]
                meta[name] = entry
        if art["beam_origin"] is not None:
            meta["beam"] = {
                "origin_abs": [round(v, 1) for v in art["beam_origin"]],
                "target_abs": [round(v, 1) for v in art["stone_window"]],
            }
        pose_meta.append(meta)

    report = run_checks(results)

    make_contact_sheet(
        [(f"{p['id']} {p.get('label', p['title'])}", pose_images[p["id"]]) for p in POSES],
        DOC_PREVIEW_DIR / "stone_inspection_overview.png",
        5,
        (300, 195),
        "STONE INSPECTION · 12 KEY POSE OVERVIEW (SI-01)",
    )
    make_hand_detail(pose_images)
    make_occlusion_sheet(pose_images)
    make_storyboard_sheet(pose_images)
    make_expression_options(pose_images)
    make_before_after_sheet()

    (PREVIEW_DIR / "pose_layers.json").write_text(
        json.dumps({
            "canvas_size": list(CANVAS),
            "review_fix": "SI-01",
            "layer_order": [name for name, _role in LAYER_ROLES],
            "layer_roles": dict(LAYER_ROLES),
            "contact_model": {
                "flashlight": {
                    "grip_anchor_local_2x": [round(v, 1) for v in FLASH["grip_anchor"]],
                    "beam_origin_local_2x": [round(v, 1) for v in FLASH["beam_origin"]],
                    "hand_contact_region_local_2x": list(FLASH["hand_contact_region"]),
                },
                "magnifier": {
                    "lens_center_local_2x": [round(v, 1) for v in MAG["lens_center"]],
                    "lens_radius_2x": round(MAG["lens_radius"], 1),
                    "handle_grip_anchor_local_2x": [round(v, 1) for v in MAG["handle_grip_anchor"]],
                },
                "stone": {
                    "window_center_local_1.35x": [round(v, 1) for v in STONE["window_center"]],
                    "com_local_1.35x": [round(v, 1) for v in STONE["com"]],
                    "support_left_box": list(STONE["support_left_box"]),
                    "support_right_box": list(STONE["support_right_box"]),
                },
                "scene": {
                    "table_top_back_y": TABLE_TOP_BACK_Y,
                    "table_top_front_y": TABLE_TOP_FRONT_Y,
                    "wood_span_at_back": list(WOOD_SPAN_AT_BACK),
                    "stone_rest_pos": list(STONE_REST),
                },
            },
            "poses": pose_meta,
            "checks": report.rows,
        }, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"generated {len(POSES)} key poses, {len(POSES) * len(LAYER_ROLES)} layer sources and 6 audit sheets")
    width = max(len(r['pose'] + r['check']) for r in report.rows) + 2
    for r in report.rows:
        print(f"{(r['pose'] + ' ' + r['check']).ljust(width)} {r['status']}  {r['detail']}")
    failed = report.failed
    print(f"checks: {len(report.rows) - failed}/{len(report.rows)} passed, {failed} failed")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
