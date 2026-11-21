# -*- coding: utf-8 -*-
"""Build the stone-inspection key-pose prototypes and audit sheets.

Review-fix metadata version SI-03 (rounds SI-01..SI-03 complete). stone_inspection is the PRE-CUT appraisal step: the
boss shines a flashlight and peers through a magnifier at an UNCUT rough
stone, judging the skin/cracks before any cutting or grinding happens. The
inspected material therefore must NOT be the already-windowed
``win_small_peek.png`` used before SI-02 — the raw block
``raw_medium_block.png`` (identical 36x32 footprint, so every SI-01
placement survives) is the inspection target now.

Key semantics of this round:

- per-prop contact anchors (grip / emitter / handle / support) stay measured
  from the real asset pixels (SI-01, unchanged);
- the old "green window centre" target is replaced by a pixel-derived
  ``surface_detail_target``: the centroid of the stone's interior dark
  crack/shadow cluster (outline eroded, ground-shadow band excluded) —
  the crack a jade gambler reads before cutting;
- the flashlight beam ends on that surface target; feedback is a neutral
  amber "inspection point" marker, never the bright-green jade sparkle;
- the held magnifier is derived with a hollow lens: the glass disc is
  emptied (hard alpha preserved) and filled with a 2x NEAREST zoom of the
  stone surface around the target, so the lens shows magnified skin, not
  an opaque white disc; the frozen ``prop_magnifier.png`` is untouched;
- P06 remains a genuinely rotated 180-degree variant, now narrated as
  "checking the other side / another angle of the raw stone";
- P09 becomes a preliminary verdict: derived preview bubble
  ``bubble_preliminary_look.png`` ("PROMISING?" + amber diamond), replacing
  the conclusive green "LOOKS GOOD";
- P01/P10B idle handoff stays byte-identical; the SI-01 byte-compare
  against f29dcb0 is retired for P01/P09 because the inspected material
  itself is this round's change target.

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
WARM_DARK = (180, 83, 9, 255)

# SI-02: the inspected material is an UNCUT rough stone, not the windowed one
STONE_SRC = "assets/gems/rough_stones/raw_medium_block.png"
STONE_SCALE = 1.35

# derived preview-only bubble (P09 preliminary verdict); lives outside the
# frozen assets/dialogue_bubbles directory on purpose
BUBBLE_PRELIMINARY = "assets/animations/stone_inspection_preview/bubble_preliminary_look.png"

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


def scaled_stone(relative: str = STONE_SRC) -> Image.Image:
    image = Image.open(ROOT / relative).convert("RGBA")
    return image.resize((int(round(image.width * STONE_SCALE)), int(round(image.height * STONE_SCALE))), Image.Resampling.NEAREST)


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
    """Measure the UNCUT rough stone and derive its surface inspection target.

    SI-02 semantics: there is no green window any more. The inspection target
    is the stone's interior dark crack/shadow detail cluster — the feature a
    jade gambler reads on the skin before cutting. Rule (stable, pixel-only):
    interior body pixels (alpha>=128, outline excluded by eroding 2px from the
    bbox, ground-contact shadow band excluded by clipping the bottom 5 rows),
    keep the darkest 12th-percentile luminance cluster, centroid = target.
    """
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
    """P06 orientation variant: the raw stone genuinely rotated 180 degrees.

    Narration (SI-02): the boss turns the stone to check ANOTHER SIDE / another
    angle of the skin — a key-pose-level orientation change, not a full turn
    animation. The surface detail target moves with the rotation.
    """
    base = STONE["img"]
    rot = rotate_hard(base, 180)
    target_rot = xform_point(STONE["surface_detail_target"], 180, STONE["size"], rot.size)
    com_rot = xform_point(STONE["com"], 180, STONE["size"], rot.size)
    return {
        "img": rot,
        "size": rot.size,
        "surface_detail_target": target_rot,
        "com": com_rot,
        "deg": 180,
    }


def draw_inspection_marker(fx: Image.Image, pos: tuple[float, float]) -> None:
    """Neutral amber 'inspection point' marker (replaces the jade-green sparkle).

    Semantics: the lit surface detail the boss is looking at — skin/crack
    suspicious spot — never a 'green flesh is showing' glow.
    """
    draw = ImageDraw.Draw(fx)
    x, y = int(round(pos[0])), int(round(pos[1]))
    draw.polygon([(x, y - 4), (x + 3, y), (x, y + 4), (x - 3, y)], outline=WARM, width=1)
    draw.point((x, y), fill=WARM_DARK)


def derive_hollow_magnifier() -> dict[str, Any]:
    """Held-magnifier derivation with a see-through lens (hard alpha kept).

    The glass disc interior is emptied (alpha 0) while the metal ring, the
    black outline and the rim glint stay opaque; the frozen
    ``prop_magnifier.png`` source is never modified — this derived image is
    composed over a 2x NEAREST zoom of the stone surface so the lens shows
    magnified skin instead of an opaque white disc.
    """
    img = flip_hard(MAG["img"])
    arr = np.array(img).astype(int)
    lens = mirror_point(MAG["lens_center"], MAG["size"])
    # Hollow the glass by COLOUR, not by a radius: the lens fill is pale blue /
    # white (blue channel >= red), while the metal ring is rust and the rim
    # glint is yellow (red > blue) - both stay opaque. A radius rule cannot
    # work because the glass blob is not a perfect disc.
    al = arr[:, :, 3] >= 128
    pale = al & ((arr[:, :, 0] + arr[:, :, 1] + arr[:, :, 2]) > 500) & (arr[:, :, 2] >= arr[:, :, 0])
    arr = arr.copy()
    arr[pale, 3] = 0
    interior_r = MAG["lens_radius"] - 1.0  # kept for the patch clipping radius
    return {"img": hard_alpha(Image.fromarray(arr.astype(np.uint8), mode="RGBA")), "lens_center": lens, "interior_r": interior_r}


def magnified_surface_patch(stone_img: Image.Image, target_local: tuple[float, float], zoom: int = 2) -> dict[str, Any]:
    """2x NEAREST zoom of the stone surface around the inspection target,
    clipped to the magnifier's glass disc (hard alpha, pixel-style zoom)."""
    cx, cy = target_local
    half = 8
    x0 = max(0, int(round(cx)) - half)
    y0 = max(0, int(round(cy)) - half)
    x1 = min(stone_img.width, x0 + 2 * half)
    y1 = min(stone_img.height, y0 + 2 * half)
    crop = stone_img.crop((x0, y0, x1, y1)).resize(((x1 - x0) * zoom, (y1 - y0) * zoom), Image.Resampling.NEAREST)
    mag = derive_hollow_magnifier()
    r = int(round(mag["interior_r"]))
    lc = mag["lens_center"]
    # disc mask in patch-local coordinates (patch pasted centered on the lens)
    pw, ph = crop.size
    yy, xx = np.mgrid[0:ph, 0:pw]
    patch_c = (pw / 2, ph / 2)
    dist = np.sqrt((xx - patch_c[0]) ** 2 + (yy - patch_c[1]) ** 2)
    arr = np.array(crop)
    arr[dist > r, 3] = 0
    return {"img": hard_alpha(Image.fromarray(arr, mode="RGBA")), "center": (float(lc[0]), float(lc[1]))}


_5X7_GLYPHS = {
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "G": [".###.", "#...#", "#....", "#.###", "#..##", "#...#", ".###."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
}


def derive_preliminary_bubble() -> Image.Image:
    """Derive the P09 preview bubble 'PROMISING?' (amber icon + amber text).

    Donor for the box/tail/glint structure is the frozen
    ``bubble_looks_good.png`` (copied pixels, never modified); the conclusive
    green diamond + green 'LOOKS GOOD' text are replaced by an amber diamond
    and amber 5x7 pixel text, expressing a preliminary 'worth a cut?' verdict
    instead of a confirmed good stone.
    """
    donor = Image.open(ROOT / "assets/dialogue_bubbles/bubble_looks_good.png").convert("RGBA")
    arr = np.array(donor).astype(int).copy()
    al = arr[:, :, 3] >= 128
    # 1) recolour the green diamond icon (x < 20) into amber, and erase the
    #    green text (x >= 20) back to the white face - recolour FIRST, the
    #    erase pass must not touch the icon
    green = al & (arr[:, :, 1] > 110) & (arr[:, :, 0] < 160) & (arr[:, :, 2] < 160)
    gy, gx = np.where(green)
    gx0, gx1, gy0, gy1 = gx.min(), gx.max(), gy.min(), gy.max()
    amber_map = {(21, 128, 61): (180, 83, 9, 255), (34, 197, 94): (245, 158, 11, 255), (134, 239, 172): (253, 186, 116, 255)}
    for y in range(gy0, gy1 + 1):
        for x in range(gx0, gx1 + 1):
            if not green[y, x]:
                continue
            if x < 20:  # icon area -> amber diamond
                key = (int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]))
                arr[y, x, 0], arr[y, x, 1], arr[y, x, 2], arr[y, x, 3] = amber_map.get(key, (180, 83, 9, 255))
            else:  # text area -> white face
                arr[y, x] = [255, 255, 255, 255]
    # 3) 5x7 pixel text 'PROMISING?' in dark amber, baseline rows 9..15
    text = "PROMISING?"
    pen_x = 23
    for ch in text:
        glyph = _5X7_GLYPHS[ch]
        for gy_, row in enumerate(glyph):
            for gx_, on in enumerate(row):
                if on == "#":
                    arr[9 + gy_, pen_x + gx_] = [180, 83, 9, 255]
        pen_x += 6
    img = hard_alpha(Image.fromarray(arr.astype(np.uint8), mode="RGBA"))
    path = ROOT / BUBBLE_PRELIMINARY
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    return img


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
        "id": "P03", "label": "Hold flashlight", "title": "手持手电筒照原石表面",
        "expression": "focus_smile",
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
        "flashlight": {"layer": "held", "aim": "inspection_target"},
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
        "id": "P05", "label": "Beam on stone", "title": "左手托石右手照表面细节",
        "expression": "focus_smile",
        "stone": {"variant": "base", "layer": "held", "pos": STONE_HELD},
        "flashlight": {"layer": "held", "aim": "inspection_target"},
        "hands": {"l": HAND_L_HOLD, "r": HAND_R_AIM},
        "marker": "inspection_target",
    },
    {
        "id": "P06", "label": "Turn stone", "title": "转石查看另一面（真实朝向变化）",
        "expression": "skeptical",
        "flashlight": {"layer": "table", "pos": FLASHLIGHT_TABLE},
        "stone": {"variant": "rot180", "layer": "held", "pos": STONE_HELD},
        "hands": {"l": HAND_L_HOLD, "r": HAND_R_HOLD},
        "marker": "inspection_target",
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
        "id": "P08", "label": "Inspect surface", "title": "右手握柄左手稳石镜看皮壳细节",
        "expression": "confused",
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
        "magnifier": {"layer": "held", "flip": True, "lens_over": "inspection_target", "snap_hand": "r"},
        "hands": {"l": {"wrist": (224, 130), "ang": 1.35}, "r": {"wrist": (274, 139), "ang": -1.14}},
    },
    {
        "id": "P09", "label": "Preliminary look", "title": "初步看好候选（非最终结论）",
        "expression": "happy",
        "stone": {"variant": "base", "layer": "table", "pos": STONE_REST},
        "magnifier": {"layer": "table", "pos": (286, 124)},
        "flashlight": {"layer": "table", "pos": (304, 124)},
        "bubble": BUBBLE_PRELIMINARY,
        "marker": "inspection_target",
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

def _is_green_dominant(arr: np.ndarray) -> np.ndarray:
    """Green-dominant pixel mask (jade/emerald family).

    Flags any opaque pixel whose green channel clearly dominates both others;
    the pale flashlight beam colours are handled separately by allowlists.
    """
    g = arr[:, :, 1].astype(int)
    r = arr[:, :, 0].astype(int)
    b = arr[:, :, 2].astype(int)
    return (arr[:, :, 3] > 0) & (g - np.maximum(r, b) >= 15) & (g >= 60)


BEAM_COLOURS = ((214, 251, 232), (130, 220, 185))  # documented flashlight beam palette


def _strip_jade_accent(layer: Image.Image) -> Image.Image:
    """Compose the `happy` expression WITHOUT its built-in jade sparkle.

    The frozen expression atlas (build_flork_expression_atlas.py:558) draws a
    COLOR_JADE (16,185,129) cross accent beside the head for the cutting
    showcase ('seeing the jade'). stone_inspection is the PRE-CUT appraisal,
    so that accent falsely signals exposed flesh — the generator removes it
    at compose time; the frozen atlas file itself is never modified.
    """
    arr = np.array(layer)
    jade = _is_green_dominant(arr)
    arr[jade] = 0
    return hard_alpha(Image.fromarray(arr, mode="RGBA"))


def _resolve_inspection_target(pose: dict[str, Any], stone_img: Image.Image | None, stone_pos: tuple[int, int] | None) -> tuple[float, float] | None:
    """Absolute surface-detail target for the pose's stone (SI-02 semantics)."""
    if stone_img is None or stone_pos is None:
        return None
    if pose["stone"]["variant"] == "rot180":
        local = stone_variant_rot180()["surface_detail_target"]
    else:
        local = STONE["surface_detail_target"]
    return (local[0] + stone_pos[0], local[1] + stone_pos[1])


def build_pose(pose: dict[str, Any]) -> dict[str, Any]:
    """Render one key pose into the fixed 8-layer stack and return artifacts."""
    hands = {side: dict(spec) for side, spec in pose.get("hands", {}).items()}
    custom_arms = bool(hands.get("l") or hands.get("r"))
    rendered = v3.render_character_layers(
        expr_id=pose["expression"],
        crouch_y=pose.get("crouch", 0),
        arm_l_pose="custom_none" if hands.get("l") else "down",
        arm_r_pose="custom_none" if hands.get("r") else "down",
    )
    legs = hard_alpha(rendered["legs"])
    body = hard_alpha(rendered["body"])
    if pose["expression"] == "happy":  # SI-03: strip the jade sparkle accent (see _strip_jade_accent)
        body = _strip_jade_accent(body)

    stone_spec = pose.get("stone")
    stone_img = None
    stone_pos = None
    inspection_target = None
    if stone_spec:
        stone_img = stone_variant_rot180()["img"] if stone_spec["variant"] == "rot180" else STONE["img"]
        stone_pos = stone_spec["pos"]
        inspection_target = _resolve_inspection_target(pose, stone_img, stone_pos)

    flashlight_spec = pose.get("flashlight")
    magnifier_spec = pose.get("magnifier")
    placements: dict[str, Any] = {}

    if flashlight_spec:
        if "aim" in flashlight_spec:
            wrist = hands[flashlight_spec.get("hand", "r")]["wrist"]
            target = inspection_target if flashlight_spec["aim"] == "inspection_target" else flashlight_spec["aim"]
            placements["flashlight"] = place_rotated_aiming(FLASH, False, wrist, target)
        else:
            placements["flashlight"] = place_fixed(FLASH, False, 0, flashlight_spec["pos"])
    if magnifier_spec:
        flip = bool(magnifier_spec.get("flip"))
        if "lens_over" in magnifier_spec:
            target = inspection_target if magnifier_spec["lens_over"] == "inspection_target" else magnifier_spec["lens_over"]
            lens_local = mirror_point(MAG["lens_center"], MAG["size"]) if flip else MAG["lens_center"]
            pos = (int(round(target[0] - lens_local[0])), int(round(target[1] - lens_local[1] - 4)))
            placements["magnifier"] = place_fixed(MAG, flip, 0, pos)
        else:
            placements["magnifier"] = place_fixed(MAG, flip, 0, magnifier_spec["pos"])
        # anchor-driven grip: the gripping hand snaps onto the measured handle
        # anchor (the prop defines the grip point, not a hardcoded wrist)
        if magnifier_spec.get("snap_hand") and "magnifier" in placements:
            side = magnifier_spec["snap_hand"]
            anchor = placements["magnifier"]["handle_grip_anchor_abs"]
            hands[side]["wrist"] = (int(round(anchor[0])), int(round(anchor[1])) - 1)

    # --- layer stack -----------------------------------------------------
    rear_props = blank()
    table_props = blank()
    held_props = blank()

    # SI-02: the held magnifier shows MAGNIFIED STONE SKIN through its lens —
    # the opaque magnifier image is replaced by the derived hollow-lens one and
    # a 2x NEAREST zoom patch of the surface around the target is pasted under
    # it (hard alpha, no frozen asset touched)
    lens_patch = None
    if magnifier_spec and magnifier_spec.get("layer") == "held" and "lens_over" in magnifier_spec and stone_img is not None:
        placements["magnifier"]["img"] = derive_hollow_magnifier()["img"]
        if pose["stone"]["variant"] == "rot180":
            target_local = stone_variant_rot180()["surface_detail_target"]
        else:
            target_local = STONE["surface_detail_target"]
        lens_patch = magnified_surface_patch(stone_img, target_local)
        mag_pos = placements["magnifier"]["pos"]
        lc_local = derive_hollow_magnifier()["lens_center"]
        patch_pos = (int(round(mag_pos[0] + lc_local[0] - lens_patch["img"].width / 2)),
                     int(round(mag_pos[1] + lc_local[1] - lens_patch["img"].height / 2)))
        held_props.alpha_composite(lens_patch["img"], patch_pos)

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
        draw_beam(fx, beam_origin, inspection_target if flashlight_spec["aim"] == "inspection_target" else flashlight_spec["aim"])
    marker = pose.get("marker")
    if marker is not None:
        if marker == "inspection_target":
            draw_inspection_marker(fx, inspection_target)
        else:  # explicit position
            draw_inspection_marker(fx, marker)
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
        "inspection_target": inspection_target,
        "lens_patch": lens_patch,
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


def _target_abs(pose: dict[str, Any], artifacts: dict[str, Any]) -> tuple[float, float] | None:
    return artifacts["inspection_target"]


# windowed-stone colour signatures that must NOT appear on the inspected stone
_GREEN_SIGNATURES = [(34, 197, 94), (21, 128, 61), (187, 247, 208), (134, 239, 172)]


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

    # 2. SI-02 material semantics: the inspected stone is the UNCUT raw block.
    #    (The SI-01 byte-compare against f29dcb0 is retired for P01/P09: the
    #    inspected material itself is this round's change target.)
    raw_arr = np.array(STONE["img"])
    green_px = 0
    for gr in _GREEN_SIGNATURES:
        green_px += int(np.sum((raw_arr[:, :, 0] == gr[0]) & (raw_arr[:, :, 1] == gr[1]) & (raw_arr[:, :, 2] == gr[2])))
    require("ALL", "raw_material_no_window_green", f"raw block green-window pixels = {green_px} == 0, src={STONE_SRC}", green_px == 0)

    # 3. P10B final frame must be byte-identical to P01 (idle handoff, kept from SI-01)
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
                tgt = _target_abs(pose, art)
                lens = mg["lens_center_abs"]
                off = math.hypot(lens[0] - tgt[0], lens[1] - tgt[1])
                inside = math.hypot(lens[0] - tgt[0], lens[1] - tgt[1]) <= MAG["lens_radius"] - 1
                require(pid, "lens_covers_surface_detail", f"lens->surface detail {off:.1f}px, detail inside glass={inside}", off <= 6 and inside)
                require(pid, "lens_not_at_face", f"lens y {lens[1]:.0f} >= 108", lens[1] >= 108)
                # SI-02: lens must be see-through (derived hollow lens + zoom patch)
                hollow = derive_hollow_magnifier()
                hollow_mask = alpha_mask(hollow["img"])
                lcx, lcy = int(round(hollow["lens_center"][0])), int(round(hollow["lens_center"][1]))
                glass_open = int(np.sum(~hollow_mask[lcy - 5:lcy + 6, lcx - 5:lcx + 5]))
                patch = art.get("lens_patch")
                require(pid, "lens_see_through", f"hollow glass open px in centre 11x10={glass_open}, zoom patch={'on' if patch else 'missing'}", glass_open >= 80 and patch is not None)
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
            tgt = _target_abs(pose, art)
            target = (pose["flashlight"]["aim"] if not isinstance(pose["flashlight"]["aim"], str) else tgt)
            off_t = math.hypot(target[0] - tgt[0], target[1] - tgt[1])
            require(pid, "beam_hits_surface", f"beam target->surface detail {off_t:.1f}px <= 3", off_t <= 3)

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
        stone_variant_rot180()["surface_detail_target"][0] - STONE["surface_detail_target"][0],
        stone_variant_rot180()["surface_detail_target"][1] - STONE["surface_detail_target"][1],
    )
    require("P06", "real_orientation_change", f"pixel diff {diff:.0%} of stone, surface target moved {moved:.1f}px", diff > 0.4 and moved >= 3.0)

    # P10 release contact on both tools
    for tool, side in (("flashlight", "l"), ("magnifier", "r")):
        pl = results["P10"]["placements"][tool]
        mask = alpha_mask(_prop_alone(pl)) & (np.arange(CANVAS[1])[:, None] < TABLE_TOP_BACK_Y)
        wrist = results["P10"]["hands"][side]["wrist"]
        overlap = _overlap_count(_fingertip_mask(CANVAS, wrist), mask)
        require("P10", f"release_contact_{side}", f"{overlap}px fingertip-on-tool >= {RELEASE_CONTACT_MIN}", overlap >= RELEASE_CONTACT_MIN)

    # SI-03: no jade-family green anywhere in the FULL fx layers of P05/P06/P09.
    # The pale flashlight beam palette is allowlisted; everything else green
    # (old sparkles, jade accents, undefined effects) is a violation.
    for pid in ("P05", "P06", "P09"):
        fx_arr = np.array(results[pid]["layers"]["fx"])
        greenish = _is_green_dominant(fx_arr)
        allowed = np.zeros_like(greenish)
        for bc in BEAM_COLOURS:
            allowed |= (fx_arr[:, :, 0] == bc[0]) & (fx_arr[:, :, 1] == bc[1]) & (fx_arr[:, :, 2] == bc[2])
        green_violations = int(np.sum(greenish & ~allowed))
        amber = int(np.sum((fx_arr[:, :, 0] == 245) & (fx_arr[:, :, 1] == 158) & (fx_arr[:, :, 2] == 11)))
        require(pid, "fx_no_jade_green", f"full-fx green-dominant px outside beam palette={green_violations} (must be 0), amber marker px={amber} (>=1)", green_violations == 0 and amber >= 1)

    # SI-03: P09's happy expression must be composed WITHOUT the atlas jade
    # accent — no green-dominant pixel anywhere in the body layer ...
    body_arr = np.array(results["P09"]["layers"]["body"])
    body_green = int(np.sum(_is_green_dominant(body_arr)))
    require("P09", "happy_expression_jade_accent_stripped", f"body-layer green-dominant px={body_green} (must be 0)", body_green == 0)
    # ... and nowhere in the full composed frame except the legit scene sign
    fr_arr = np.array(results["P09"]["frame"])
    frame_green = _is_green_dominant(fr_arr)
    sign = np.zeros_like(frame_green)
    sign[v3.SIGN_POS[1]:v3.SIGN_POS[1] + 56, v3.SIGN_POS[0]:v3.SIGN_POS[0] + 84] = True
    frame_violations = int(np.sum(frame_green & ~sign))
    require("P09", "frame_green_only_scene_sign", f"frame green-dominant px outside sign box={frame_violations} (must be 0)", frame_violations == 0)

    # P09 preliminary-verdict semantics (SI-02, kept)
    bubble_ok = (ROOT / BUBBLE_PRELIMINARY).exists()
    require("P09", "preliminary_verdict_bubble", f"derived bubble={'on' if bubble_ok else 'missing'}", bubble_ok)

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
        ("P03 flashlight grip + surface beam", pose_images["P03"], (255, 88, 360, 140)),
        ("P05 stone support + surface beam", pose_images["P05"], (195, 78, 345, 145)),
        ("P07B storage draw-out", pose_images["P07B"], (285, 78, 375, 140)),
        ("P08 magnifier handle + skin zoom", pose_images["P08"], (205, 100, 310, 160)),
    ]
    sheet = Image.new("RGBA", (20 + len(regions) * 345, 360), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 14), "STONE INSPECTION HAND / PROP CONTACT (SI-03 FINAL)", fill=(245, 248, 250, 255), font=default_font())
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
    draw.text((20, 14), "STONE INSPECTION STORAGE OCCLUSION CHECK (SI-03 FINAL, RAW STONE)", fill=(245, 248, 250, 255), font=default_font())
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
    draw.text((18, 14), "STONE INSPECTION STORYBOARD · 12 KEY POSES (SI-03 FINAL, RAW STONE)", fill=(245, 248, 250, 255), font=default_font())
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
    alternate_pose["marker"] = None
    alternate_image = build_pose(alternate_pose)["frame"]
    sheet = Image.new("RGBA", (660, 230), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "P09 EXPRESSION CANDIDATES (PRELIMINARY VERDICT, SI-03 FINAL)", fill=(245, 248, 250, 255), font=default_font())
    for i, (label, image) in enumerate((("happy · primary", pose_images["P09"]), ("confused · alternate", alternate_image))):
        thumb = image.resize((300, 175), Image.Resampling.NEAREST)
        x = 18 + i * 320
        sheet.alpha_composite(thumb, (x, 40))
        draw.text((x, 214), label, fill=(230, 235, 242, 255), font=default_font())
    sheet.save(DOC_PREVIEW_DIR / "stone_inspection_expression_options.png")


def make_material_semantics_sheet() -> None:
    """SI-02 material board: windowed stone NOT used vs raw block in use."""
    win = Image.open(ROOT / "assets/gems/rough_stones/win_small_peek.png").convert("RGBA")
    raw = STONE["img"]
    cell = 300
    sheet = Image.new("RGBA", (3 * cell + 20, 300), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "STONE INSPECTION MATERIAL SEMANTICS (SI-03 FINAL): UNCUT ROUGH STONE", fill=(245, 248, 250, 255), font=default_font())

    def cell_img(img: Image.Image) -> Image.Image:
        return img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)

    # panel 1: windowed stone (rejected)
    x = 10
    draw.rectangle((x, 42, x + cell - 10, 258), outline=(78, 90, 108, 255), width=1)
    sheet.alpha_composite(cell_img(win), (x + 60, 60))
    draw.text((x + 12, 228), "win_small_peek (windowed)", fill=(235, 239, 245, 255), font=default_font())
    draw.text((x + 12, 240), "NOT used: already-cut semantics", fill=(226, 106, 106, 255), font=default_font())

    # panel 2: raw stone (in use) with detail target overlay
    x = 10 + cell
    draw.rectangle((x, 42, x + cell - 10, 258), outline=(120, 200, 150, 255), width=1)
    raw_big = cell_img(raw)
    sheet.alpha_composite(raw_big, (x + 60, 60))
    # draw the detail zone + target marker over the enlarged stone
    dx0, dy0, dx1, dy1 = STONE["detail_zone"]
    sc = 4
    draw.rectangle((x + 60 + dx0 * sc, 60 + dy0 * sc, x + 60 + dx1 * sc, 60 + dy1 * sc), outline=(245, 158, 11, 255), width=1)
    tx, ty = STONE["surface_detail_target"]
    mx, my = x + 60 + int(tx * sc), 60 + int(ty * sc)
    draw.polygon([(mx, my - 10), (mx + 8, my), (mx, my + 10), (mx - 8, my)], outline=(245, 158, 11, 255), width=1)
    draw.text((x + 12, 228), "raw_medium_block (IN USE)", fill=(187, 247, 208, 255), font=default_font())
    draw.text((x + 12, 240), "amber box = detail zone, mark = target", fill=(245, 158, 11, 255), font=default_font())

    # panel 3: through-the-lens zoom patch (what P08 shows inside the glass)
    x = 10 + 2 * cell
    draw.rectangle((x, 42, x + cell - 10, 258), outline=(78, 90, 108, 255), width=1)
    patch = magnified_surface_patch(raw, STONE["surface_detail_target"])["img"]
    sheet.alpha_composite(cell_img(patch), (x + 30, 55))
    draw.text((x + 12, 228), "magnifier lens content (2x zoom)", fill=(235, 239, 245, 255), font=default_font())
    draw.text((x + 12, 240), "NEAREST zoom, hard alpha kept", fill=(187, 247, 208, 255), font=default_font())
    sheet.save(DOC_PREVIEW_DIR / "stone_inspection_material_semantics.png")


def make_before_after_sheet() -> None:
    """SI-01 output vs SI-02 output side-by-side for every reworked pose."""
    before_ref = "89bd771"  # SI-01 review-fix commit (windowed-stone semantics)
    reworked = ["P03", "P05", "P06", "P08", "P09"]
    cell_w, cell_h = 260, 158
    sheet = Image.new("RGBA", (2 * cell_w + 20, 42 + len(reworked) * cell_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "SI-02 BEFORE (89bd771, windowed stone) / AFTER (raw stone)", fill=(245, 248, 250, 255), font=default_font())
    for row, pid in enumerate(reworked):
        y = 42 + row * cell_h
        old_img = None
        try:
            blob = subprocess.run(
                ["git", "show", f"{before_ref}:assets/animations/stone_inspection_preview/{pid}.png"],
                capture_output=True, check=True,
            ).stdout
            import io
            old_img = Image.open(io.BytesIO(blob)).convert("RGBA")
        except Exception:
            old_img = None
        new_img = Image.open(PREVIEW_DIR / f"{pid}.png").convert("RGBA")
        for col, (label, img) in enumerate((("SI-01", old_img), ("SI-02", new_img))):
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
    derive_preliminary_bubble()  # P09 bubble must exist before build_pose loads it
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
                "src": STONE_SRC,
                "inspection_target_abs": [round(v, 1) for v in art["inspection_target"]],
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
                "target_abs": [round(v, 1) for v in art["inspection_target"]],
            }
        pose_meta.append(meta)

    report = run_checks(results)

    make_contact_sheet(
        [(f"{p['id']} {p.get('label', p['title'])}", pose_images[p["id"]]) for p in POSES],
        DOC_PREVIEW_DIR / "stone_inspection_overview.png",
        5,
        (300, 195),
        "STONE INSPECTION · 12 KEY POSE OVERVIEW (SI-03 FINAL, RAW STONE)",
    )
    make_hand_detail(pose_images)
    make_occlusion_sheet(pose_images)
    make_storyboard_sheet(pose_images)
    make_expression_options(pose_images)
    make_before_after_sheet()
    make_material_semantics_sheet()

    (PREVIEW_DIR / "pose_layers.json").write_text(
        json.dumps({
            "canvas_size": list(CANVAS),
            "review_fix": "SI-03",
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
                    "src": STONE_SRC,
                    "surface_detail_target_local_1.35x": [round(v, 1) for v in STONE["surface_detail_target"]],
                    "detail_zone_local_1.35x": list(STONE["detail_zone"]),
                    "detail_rule": "interior darkest-12% luminance cluster (outline eroded 2px, bottom-5 ground shadow excluded)",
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

    print(f"generated {len(POSES)} key poses, {len(POSES) * len(LAYER_ROLES)} layer sources and 7 audit sheets")
    width = max(len(r['pose'] + r['check']) for r in report.rows) + 2
    for r in report.rows:
        print(f"{(r['pose'] + ' ' + r['check']).ljust(width)} {r['status']}  {r['detail']}")
    failed = report.failed
    print(f"checks: {len(report.rows) - failed}/{len(report.rows)} passed, {failed} failed")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
