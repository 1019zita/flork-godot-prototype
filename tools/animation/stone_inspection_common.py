# -*- coding: utf-8 -*-
"""Shared anchors, measurement helpers, and drawing primitives for stone_inspection.

Extracted from the retired key-pose prototype so the formal production generator
(`tools/animation/generate_stone_inspection_j3a_production.py`) has zero
dependency on superseded prototype directories.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
import build_stone_cutting_v3 as v3  # noqa: E402

CANVAS = (480, 280)
TRANSPARENT = (0, 0, 0, 0)
INK = (24, 24, 27, 255)
WARM = (245, 158, 11, 255)
WARM_DARK = (180, 83, 9, 255)

# Inspected material: UNCUT rough stone (pre-cut appraisal)
STONE_SRC = "assets/gems/rough_stones/raw_medium_block.png"
STONE_SCALE = 1.35

# Formal dialogue bubble asset path (migrated from superseded preview directory)
BUBBLE_PRELIMINARY = "assets/dialogue_bubbles/bubble_preliminary_look.png"

# Scene geometry (measured from the 2x table assets)
TABLE_TOP_BACK_Y = 124
TABLE_TOP_FRONT_Y = 152
WOOD_SPAN_AT_BACK = (184, 375)

# Formal pose anchors shared by stone_inspection production frames
STONE_REST = (218, 110)
HAND_R_AIM = {"wrist": (316, 116), "ang": -1.455}

# Mitten grip hand colours sampled from locked hold-gem master (flork_locked_hold_gem.png)
HAND_FILL = (148, 163, 184, 255)
HAND_SHADE = (100, 116, 139, 255)


# ---------------------------------------------------------------------------
# pixel & geometry helpers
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


def save_hard(image: Image.Image, path: Path) -> None:
    image = hard_alpha(image)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def alpha_mask(image: Image.Image) -> np.ndarray:
    return np.array(image)[:, :, 3] >= 128


def scaled_asset(relative: str, factor: int = 2) -> Image.Image:
    image = Image.open(ROOT / relative).convert("RGBA")
    return image.resize((image.width * factor, image.height * factor), Image.Resampling.NEAREST)


def scaled_stone(relative: str = STONE_SRC) -> Image.Image:
    image = Image.open(ROOT / relative).convert("RGBA")
    return image.resize(
        (int(round(image.width * STONE_SCALE)), int(round(image.height * STONE_SCALE))),
        Image.Resampling.NEAREST,
    )


def rotate_hard(image: Image.Image, deg: float) -> Image.Image:
    """NEAREST rotation that preserves the hard {0,255} alpha contract."""
    return hard_alpha(image.rotate(deg, resample=Image.Resampling.NEAREST, expand=True))


def flip_hard(image: Image.Image) -> Image.Image:
    return hard_alpha(ImageOps.mirror(image))


def rotated_size(w: int, h: int, deg: float) -> tuple[int, int]:
    a = math.radians(deg)
    ca, sa = abs(math.cos(a)), abs(math.sin(a))
    return (math.ceil(w * ca + h * sa), math.ceil(w * sa + h * ca))


def xform_point(
    pt: tuple[float, float],
    deg: float,
    old_size: tuple[int, int],
    new_size: tuple[int, int],
) -> tuple[float, float]:
    """Map a pixel anchor through the same transform as PIL rotate(deg, expand)."""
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
# contact model: anchors measured from the real static asset pixels
# ---------------------------------------------------------------------------

def measure_flashlight() -> dict[str, Any]:
    img = scaled_asset("assets/props/prop_flashlight.png", 2)
    a = alpha_mask(img)
    ys, xs = np.where(a)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    face = a[:, x1 - 2:x1 + 1]
    fy, fx = np.where(face)
    emitter = (float(x1 - 2 + fx.mean()), float(fy.mean()))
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
        "hand_contact_region": (x0 + 3, y0, x1 - 5, y1),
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
    far = order[:max(1, len(order) // 3)]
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
    """Measure the uncut rough stone and derive its surface inspection target."""
    img = scaled_stone()
    arr = np.array(img).astype(int)
    al = arr[:, :, 3] >= 128
    ys, xs = np.where(al)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    body = al & ~((arr[:, :, 0] < 70) & (arr[:, :, 1] < 70) & (arr[:, :, 2] < 70))
    lum = (arr[:, :, 0] * 299 + arr[:, :, 1] * 587 + arr[:, :, 2] * 114) // 1000
    interior = body.copy()
    interior[:y0 + 2, :] = False
    interior[y1 - 1:, :] = False
    interior[:, :x0 + 2] = False
    interior[:, x1 - 1:] = False
    vals = lum[interior]
    thr = float(np.percentile(vals, 12))
    detail = interior & (lum <= thr)
    detail[y1 - 5:, :] = False
    dy, dx = np.where(detail)
    target = (float(dx.mean()), float(dy.mean()))
    com = (float(xs.mean()), float(ys.mean()))
    return {
        "img": img,
        "size": img.size,
        "surface_detail_target": target,
        "detail_zone": (int(dx.min()), int(dy.min()), int(dx.max()), int(dy.max())),
        "detail_threshold": thr,
        "detail_pixel_count": int(len(dx)),
        "com": com,
        "bbox": (x0, y0, x1, y1),
        "content_bottom": float(y1),
        "support_left_box": (x0, y1 - 16, x0 + 18, y1 + 8),
        "support_right_box": (x1 - 18, y1 - 16, x1, y1 + 8),
    }


FLASH = measure_flashlight()
MAG = measure_magnifier()
STONE = measure_stone()


# ---------------------------------------------------------------------------
# arm & prop composition primitives
# ---------------------------------------------------------------------------

def _shoulders(crouch: int) -> tuple[tuple[int, int], tuple[int, int]]:
    scale = v3.FLORK_SCALE
    target_w = int(round(160 * scale))
    offset_x = v3.FLORK_BASE_X - target_w // 2
    offset_y = (v3.FLORK_FEET_Y + crouch) - int(round(144 * scale))
    shoulder_l = (offset_x + int(round(50 * scale)), offset_y + int(round(62 * scale)))
    shoulder_r = (offset_x + int(round(111 * scale)), offset_y + int(round(62 * scale)))
    return shoulder_l, shoulder_r


def _draw_thick_limb(
    draw: ImageDraw.ImageDraw,
    p1: tuple[int, int],
    p2: tuple[int, int],
    width: int = 4,
) -> None:
    draw.line([p1, p2], fill=v3.COLOR_OUTLINE, width=width)
    r = width // 2
    draw.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=v3.COLOR_OUTLINE)
    draw.ellipse([p2[0] - r, p2[1] - r, p2[0] + r, p2[1] + r], fill=v3.COLOR_OUTLINE)


def _draw_grip_hand(
    draw: ImageDraw.ImageDraw,
    wrist: tuple[int, int],
    angle_rad: float,
    mode: str = "wrap",
) -> None:
    """Slate mitten palm wrapping the prop; mode 'open' adds released fingers."""
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    px = wrist[0] + int(round(ca * 1.5))
    py = wrist[1] + int(round(sa * 1.5))
    draw.ellipse([px - 7, py - 5, px + 7, py + 5], fill=HAND_FILL, outline=v3.COLOR_OUTLINE, width=2)
    for off in (-3, 3):
        ox = px + int(round(-sa * off))
        oy = py + int(round(ca * off))
        draw.line([wrist, (ox + int(round(ca * 4)), oy + int(round(sa * 4)))], fill=v3.COLOR_OUTLINE, width=1)
    draw.line([wrist, (px + int(round(ca * 6)), py + int(round(sa * 6)))], fill=HAND_SHADE, width=1)
    if mode == "open":
        for da in (-0.55, 0.0, 0.55):
            tip_x = px + int(round(math.cos(angle_rad + da) * 9))
            tip_y = py + int(round(math.sin(angle_rad + da) * 9))
            draw.line(
                [
                    (px + int(round(math.cos(angle_rad + da) * 4)), py + int(round(math.sin(angle_rad + da) * 4))),
                    (tip_x, tip_y),
                ],
                fill=v3.COLOR_OUTLINE,
                width=2,
            )


def _draw_arm(
    draw: ImageDraw.ImageDraw,
    shoulder: tuple[int, int],
    wrist: tuple[int, int],
    bend: tuple[int, int],
    hand_ang: float,
    spread: float,
    mode: str = "wrap",
) -> None:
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


def place_rotated_aiming(
    measured: dict[str, Any],
    flip: bool,
    wrist: tuple[int, int],
    aim_target: tuple[float, float],
) -> dict[str, Any]:
    """Rotate a prop so grip sits under the wrist and the emitter aims at target."""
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


def place_fixed(
    measured: dict[str, Any],
    flip: bool,
    deg: float,
    pos: tuple[int, int],
) -> dict[str, Any]:
    img = flip_hard(measured["img"]) if flip else measured["img"]
    size = img.size
    if flip:
        anchors = {
            k: mirror_point(measured[k], measured["size"])
            for k in ("grip_anchor", "beam_origin", "lens_center", "handle_grip_anchor")
            if k in measured
        }
    else:
        anchors = {
            k: measured[k]
            for k in ("grip_anchor", "beam_origin", "lens_center", "handle_grip_anchor")
            if k in measured
        }
    new_size = rotated_size(size[0], size[1], deg) if abs(deg % 360) > 1e-9 else size
    rot = rotate_hard(img, deg) if abs(deg % 360) > 1e-9 else img
    out: dict[str, Any] = {"img": rot, "pos": pos, "deg": deg, "flip": flip}
    for name, pt in anchors.items():
        out[name + "_abs"] = tuple(v + p for v, p in zip(xform_point(pt, deg, size, new_size), pos))
    return out


def draw_inspection_marker(fx: Image.Image, pos: tuple[float, float]) -> None:
    """Neutral amber inspection point marker (no green jade glow)."""
    draw = ImageDraw.Draw(fx)
    x, y = int(round(pos[0])), int(round(pos[1]))
    draw.polygon([(x, y - 4), (x + 3, y), (x, y + 4), (x - 3, y)], outline=WARM, width=1)
    draw.point((x, y), fill=WARM_DARK)


def derive_hollow_magnifier() -> dict[str, Any]:
    """Held-magnifier derivation with a see-through lens (hard alpha preserved)."""
    img = flip_hard(MAG["img"])
    arr = np.array(img).astype(int)
    lens = mirror_point(MAG["lens_center"], MAG["size"])
    al = arr[:, :, 3] >= 128
    pale = al & ((arr[:, :, 0] + arr[:, :, 1] + arr[:, :, 2]) > 500) & (arr[:, :, 2] >= arr[:, :, 0])
    arr = arr.copy()
    arr[pale, 3] = 0
    interior_r = MAG["lens_radius"] - 1.0
    return {
        "img": hard_alpha(Image.fromarray(arr.astype(np.uint8), mode="RGBA")),
        "lens_center": lens,
        "interior_r": interior_r,
    }


def magnified_surface_patch(
    stone_img: Image.Image,
    target_local: tuple[float, float],
    zoom: int = 2,
) -> dict[str, Any]:
    """2x NEAREST zoom of the stone surface around target_local, clipped to the lens disc."""
    cx, cy = target_local
    half = 8
    x0 = max(0, int(round(cx)) - half)
    y0 = max(0, int(round(cy)) - half)
    x1 = min(stone_img.width, x0 + 2 * half)
    y1 = min(stone_img.height, y0 + 2 * half)
    crop = stone_img.crop((x0, y0, x1, y1)).resize(
        ((x1 - x0) * zoom, (y1 - y0) * zoom),
        Image.Resampling.NEAREST,
    )
    mag = derive_hollow_magnifier()
    r = int(round(mag["interior_r"]))
    lc = mag["lens_center"]
    pw, ph = crop.size
    yy, xx = np.mgrid[0:ph, 0:pw]
    patch_c = (pw / 2, ph / 2)
    dist = np.sqrt((xx - patch_c[0]) ** 2 + (yy - patch_c[1]) ** 2)
    arr = np.array(crop)
    arr[dist > r, 3] = 0
    return {
        "img": hard_alpha(Image.fromarray(arr, mode="RGBA")),
        "center": (float(lc[0]), float(lc[1])),
    }


def _is_green_dominant(arr: np.ndarray) -> np.ndarray:
    g = arr[:, :, 1].astype(int)
    r = arr[:, :, 0].astype(int)
    b = arr[:, :, 2].astype(int)
    return (arr[:, :, 3] > 0) & (g - np.maximum(r, b) >= 15) & (g >= 60)


def strip_jade_accent(layer: Image.Image) -> Image.Image:
    """Strip the atlas jade sparkle accent when composing pre-cut `happy` frames."""
    arr = np.array(layer)
    jade = _is_green_dominant(arr)
    arr[jade] = 0
    return hard_alpha(Image.fromarray(arr, mode="RGBA"))


# Compatibility alias
_strip_jade_accent = strip_jade_accent
