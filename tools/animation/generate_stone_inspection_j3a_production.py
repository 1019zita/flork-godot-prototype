# -*- coding: utf-8 -*-
"""J3-A production: full stone_inspection frame-by-frame animation.

Produces the complete 73-frame one-shot (segments A-F: A10, B8, C10, D9, E16, F20)
from the accepted key-pose design and the J3-A0 confirmed FX rules, using
per-frame parameter composition — every frame re-renders arms, grips, stone
orientation, beam, magnifier lens content and occlusion from its own pose
parameters; nothing is pixel-interpolated between poses.

Tool lifecycle follows J3-A1 (stowed behind table -> drawing -> held ->
drawing -> stowed behind table; flashlight returns to stowed before the
magnifier is drawn; neither tool ever rests on the tabletop).

Shared anchors and composition primitives live in the formal module
`tools/animation/stone_inspection_common.py`, and the `"PROMISING?"` verdict
bubble lives in `assets/dialogue_bubbles/bubble_preliminary_look.png`. Writes
ONLY into the configured output directory (default
`assets/animations/stone_inspection/`) and preview directory without touching
other canonical animations.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools"
OUT_DIR = ROOT / "assets" / "animations" / "stone_inspection"
FRAMES_DIR = OUT_DIR / "frames"
LAYERS_DIR = OUT_DIR / "layers"
PREVIEW_DIR = ROOT / "docs" / "animations" / "previews"
BASE_FPS = 6
BASE_MS = round(1000 / BASE_FPS)

sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # tools/animation
import stone_inspection_common as kp  # noqa: E402  formal shared helpers

CANVAS = (480, 280)

# --- confirmed J3-A0 beam palette (see-through pixel trapezoid) --------------
BEAM_OUTER = (244, 208, 120, 255)
BEAM_MID = (252, 228, 168, 255)
BEAM_INNER = (255, 244, 220, 255)
BEAM_PALETTE = (BEAM_OUTER[:3], BEAM_MID[:3], BEAM_INNER[:3])
BEAM_LEN = 64
BEAM_W0 = 6
BEAM_W1 = 30
BEAM_COVER_MAX = 0.55
LIT_PATCH_INNER = (255, 244, 220, 255)
LIT_PATCH_MID = (252, 228, 168, 255)

STONE_REST = kp.STONE_REST                      # (218, 110)
HELD_CENTER = (kp.STONE_REST[0] + kp.STONE["size"][0] / 2 - 1.5,
               90 + kp.STONE["size"][1] / 2 - 2.0)  # held stone visual centre (~240.5, 109.5)
STONE_CONTENT_REST = (STONE_REST[0] + kp.STONE["bbox"][0] - 1, STONE_REST[1] + kp.STONE["bbox"][1] - 1,
                      STONE_REST[0] + kp.STONE["bbox"][2] + 1, STONE_REST[1] + kp.STONE["bbox"][3] + 1)
PAN_POINTS = ((252, 136), (241, 138))           # segment B initial-lighting pan points (on the skin)
INSPECT_PAN = ((243, 131), (252, 130))          # segment F lens inspection pans
TARGET_REST = (STONE_REST[0] + kp.STONE["surface_detail_target"][0],
               STONE_REST[1] + kp.STONE["surface_detail_target"][1])
FLASH_TABLE = (300, 124)                        # accepted tabletop flashlight spot
MAG_TABLE = (286, 124)                          # accepted tabletop magnifier spot (P09)
FLASH_STOW = (240, 112)                         # accepted P10 release spot
MAG_STOW = (306, 95)                            # accepted P10 release spot (flipped)
MAG_DRAW = (306, 92)                            # accepted P07B draw-out spot (flipped)

AIM_WRIST = (316, 116)                          # accepted P03 aiming hand
AIM_HANG = kp.HAND_R_AIM["ang"]                 # fist wrapping the aimed flashlight


# ---------------------------------------------------------------------------
# composition helpers
# ---------------------------------------------------------------------------

def blank() -> Image.Image:
    return kp.blank()


def compose_layers(layers: dict[str, Image.Image]) -> Image.Image:
    frame = blank()
    frame.alpha_composite(kp.v3.img_stool_2x, kp.v3.STOOL_POS)
    frame.alpha_composite(layers["legs"])
    frame.alpha_composite(layers["body"])
    frame.alpha_composite(layers["rear_props"])
    frame.alpha_composite(layers["scene_table"])
    frame.alpha_composite(layers["table_props"])
    frame.alpha_composite(layers["held_props"])
    frame.alpha_composite(layers["arms_fg"])
    frame.alpha_composite(layers["fx"])
    return kp.hard_alpha(frame)


def body_for(expr: str, hands: dict[str, Any]) -> Image.Image:
    rendered = kp.v3.render_character_layers(
        expr_id=expr,
        arm_l_pose="custom_none" if hands.get("l") else "down",
        arm_r_pose="custom_none" if hands.get("r") else "down",
    )
    body = kp.hard_alpha(rendered["body"])
    if expr == "happy":  # SI-03: the atlas jade sparkle accent never appears here
        body = kp._strip_jade_accent(body)
    return body


def legs_for(expr: str, hands: dict[str, Any]) -> Image.Image:
    return kp.hard_alpha(kp.v3.render_character_layers(
        expr_id=expr,
        arm_l_pose="custom_none" if hands.get("l") else "down",
        arm_r_pose="custom_none" if hands.get("r") else "down",
    )["legs"])


def arms_layer(hands: dict[str, Any], thumbs: dict[str, dict[str, Any]] | None = None) -> Image.Image:
    layer = kp.render_arms_layer(hands)
    if thumbs:
        draw = ImageDraw.Draw(layer)
        for side, spec in thumbs.items():
            kp_draw_thumb(draw, spec["palm"], spec["tip"])
    return kp.hard_alpha(layer)


def kp_draw_thumb(draw: ImageDraw.ImageDraw, palm: tuple[int, int], tip: tuple[int, int]) -> None:
    draw.line([palm, tip], fill=kp.v3.COLOR_OUTLINE, width=2)
    draw.ellipse([tip[0] - 3, tip[1] - 2, tip[0] + 3, tip[1] + 2], fill=kp.HAND_FILL, outline=kp.v3.COLOR_OUTLINE, width=1)


def place_flashlight(deg: float, wrist: tuple[int, int], aim_target: tuple[float, float] | None = None) -> dict[str, Any]:
    """Flashlight carried in the right hand: grip anchor on the wrist.

    With aim_target the rotation is solved so the emitter points at the target
    (accepted P03 rule); otherwise the explicit deg is used (carry/swing frames).
    """
    if aim_target is not None:
        placed = kp.place_rotated_aiming(kp.FLASH, False, wrist, aim_target)
        placed["deg"] = round(placed["deg"], 1)
        return placed
    img = kp.FLASH["img"]
    size = img.size
    grip = kp.FLASH["grip_anchor"]
    emitter = kp.FLASH["beam_origin"]
    new_size = kp.rotated_size(size[0], size[1], deg) if abs(deg % 360) > 1e-9 else size
    rot = kp.rotate_hard(img, deg) if abs(deg % 360) > 1e-9 else img
    grip_rot = kp.xform_point(grip, deg, size, new_size)
    pos = (int(round(wrist[0] - grip_rot[0])), int(round(wrist[1] - grip_rot[1])))
    emitter_abs = tuple(v + p for v, p in zip(kp.xform_point(emitter, deg, size, new_size), pos))
    return {"img": rot, "pos": pos, "deg": round(deg, 1), "flip": False,
            "grip_anchor_abs": tuple(v + p for v, p in zip(grip_rot, pos)),
            "beam_origin_abs": emitter_abs, "aim_unit": (1.0, 0.0)}


def stone_rotated(theta: float, center: tuple[float, float]) -> dict[str, Any]:
    """Raw stone rotated by theta about its visual centre (genuine re-render)."""
    rot = kp.rotate_hard(kp.STONE["img"], theta)
    pos = (int(round(center[0] - rot.width / 2)), int(round(center[1] - rot.height / 2)))
    tgt_local = kp.xform_point(kp.STONE["surface_detail_target"], theta, kp.STONE["size"], rot.size)
    return {"img": rot, "pos": pos, "theta": round(theta, 1),
            "target_abs": (tgt_local[0] + pos[0], tgt_local[1] + pos[1])}


def draw_beam(fx: Image.Image, emitter: tuple[float, float], unit: tuple[float, float],
              ignite: bool = False) -> tuple[float, float]:
    """Confirmed J3-A0 see-through pixel trapezoid beam."""
    draw = ImageDraw.Draw(fx)
    ux, uy = unit
    sx, sy = emitter[0] + ux * 2, emitter[1] + uy * 2
    pxx, pyy = -uy, ux
    shells = (
        (BEAM_LEN, BEAM_W0, BEAM_W1, BEAM_OUTER, "edge"),
        (BEAM_LEN * 0.85, BEAM_W0 * 0.7, BEAM_W1 * 0.72, BEAM_MID, "checker"),
        (BEAM_LEN * 0.5, BEAM_W0 * 0.5, BEAM_W1 * 0.35, BEAM_INNER, "solid"),
    )

    def _slice(a: tuple[float, float], b: tuple[float, float], color: tuple[int, int, int, int], mode: str) -> None:
        if mode == "solid":
            draw.line([a, b], fill=color, width=1)
            return
        ax, ay = a
        bx, by = b
        steps = max(abs(int(bx) - int(ax)), abs(int(by) - int(ay)))
        if steps == 0:
            draw.point((int(ax), int(ay)), fill=color)
            return
        for k in range(steps + 1):
            t = k / steps
            px = int(round(ax + (bx - ax) * t))
            py = int(round(ay + (by - ay) * t))
            if mode == "checker" and k % 2 == 0:
                draw.point((px, py), fill=color)
            elif mode == "edge" and k in (0, steps):
                draw.point((px, py), fill=color)

    front = (0.0, 0.0)
    for shell_len, w_back, w_front, color, mode in shells:
        steps = max(2, int(round(shell_len)))
        for i in range(steps):
            t = i / max(1, steps - 1)
            half = (w_back + (w_front - w_back) * t) / 2
            half = max(1, int(round(half / 2)) * 2)
            if mode == "edge" and i % 2 == 1:
                continue
            cx = sx + ux * i
            cy = sy + uy * i
            _slice((cx + pxx * half, cy + pyy * half),
                   (cx - pxx * half, cy - pyy * half), color, mode)
            if i == steps - 1:
                front = (cx, cy)
    if ignite:
        for k in (-1, 0, 1):
            draw.point((sx + ux * 1 + pxx * k, sy + uy * 1 + pyy * k), fill=BEAM_INNER)
    return front


def draw_lit_patch(fx: Image.Image, target: tuple[float, float]) -> None:
    draw = ImageDraw.Draw(fx)
    x, y = int(round(target[0])), int(round(target[1]))
    draw.ellipse([x - 4, y - 2, x + 4, y + 2], fill=LIT_PATCH_INNER)
    draw.ellipse([x - 2, y - 1, x + 2, y + 1], fill=LIT_PATCH_MID)


def magnifier_placed(lens_center: tuple[float, float], stone_at: tuple[int, int] | None,
                     zoom: bool) -> dict[str, Any]:
    """Flipped magnifier with its lens centred at lens_center; optional zoom.

    zoom=True composes the confirmed 2x NEAREST patch of the stone surface
    under the lens (content follows the lens position, J3-A0 M03 rule);
    zoom=False keeps the opaque lens (transit frames off the stone).
    """
    lens_local = kp.mirror_point(kp.MAG["lens_center"], kp.MAG["size"])
    pos = (int(round(lens_center[0] - lens_local[0])), int(round(lens_center[1] - lens_local[1])))
    placed = kp.place_fixed(kp.MAG, True, 0, pos)
    handle = placed["handle_grip_anchor_abs"]
    out: dict[str, Any] = {"placed": placed, "pos": pos, "lens_center": lens_center,
                           "handle_abs": handle, "zoom": False}
    if zoom and stone_at is not None:
        local = (lens_center[0] - stone_at[0], lens_center[1] - stone_at[1])
        patch = kp.magnified_surface_patch(kp.STONE["img"], local)
        hollow = kp.derive_hollow_magnifier()
        held = blank()
        held.alpha_composite(patch["img"],
                             (int(round(pos[0] + hollow["lens_center"][0] - patch["img"].width / 2)),
                              int(round(pos[1] + hollow["lens_center"][1] - patch["img"].height / 2))))
        held.alpha_composite(hollow["img"], pos)
        out["held_img"] = kp.hard_alpha(held)
        out["patch"] = patch
        out["zoom"] = True
    else:
        out["held_img"] = placed["img"]
    return out


def lens_over_stone(lens_center: tuple[float, float], stone_pos: tuple[int, int]) -> bool:
    x0, y0, x1, y1 = STONE_CONTENT_REST
    dx = stone_pos[0] - STONE_REST[0]
    dy = stone_pos[1] - STONE_REST[1]
    return (x0 + dx) <= lens_center[0] <= (x1 + dx) and (y0 + dy) <= lens_center[1] <= (y1 + dy)


# ---------------------------------------------------------------------------
# frame table — 73 frames (A10, B8, C10, D9, E16, F20), explicit per-frame params
# ---------------------------------------------------------------------------

# --- frame table — 73 frames, six segments, anchor-driven hands -------------
#
# Hand rules (anchor-driven: wrists are derived from the object's own
# per-frame geometry so hands stay glued to what they hold):
#   hands.r = {"role": "aim"}            flashlight grip on the wrist (by construction)
#   hands.r = {"role": "magnifier_handle", "dy": -1}   snap to the handle anchor
#   hands.r = {"role": "magnifier_stow_grip"}          snap above the handle (over the edge)
#   hands.l = {"role": "stone_support"}  lower-left flank of the current stone silhouette
#   hands.l = {"role": "stone_press"}    palm on the stone top (place-down frames)
#   hands.l = {"role": "stone_touch"}    fingertips on the stone upper-left (first contact)
#   hands.l = {"role": "stone_scoop"}    hand at the stone lower-left (scoop under)
# Static wrists are used only for genuine reach/approach frames (not touching yet).

PAN_POINTS = ((252, 136), (241, 138))           # segment B initial-lighting pan points (on the skin)
TARGET_REST = (STONE_REST[0] + kp.STONE["surface_detail_target"][0],
               STONE_REST[1] + kp.STONE["surface_detail_target"][1])
FLASH_TABLE = (300, 124)                        # accepted tabletop flashlight spot
MAG_TABLE = (286, 124)                          # accepted tabletop magnifier spot (P09)
FLASH_STOW = (240, 112)                         # accepted P10 release spot
MAG_STOW = (306, 95)                            # accepted P10 release spot (flipped)
MAG_DRAW = (306, 92)                            # accepted P07B draw-out spot (flipped)

AIM_WRIST = (316, 116)                          # accepted P03 aiming hand
AIM_HANG = kp.HAND_R_AIM["ang"]                 # fist wrapping the aimed flashlight
STORAGE_HOLD_WRIST = (265, 116)                 # accepted P02 grip on the stowed flashlight
OPEN_RELEASE = {"ang": math.pi / 2, "spread": 0.62, "mode": "open"}

FRAMES: list[dict[str, Any]] = []


def F(seg: str, expr: str, **kw: Any) -> None:
    fid = f"{seg}{kw.pop('idx'):02d}"
    FRAMES.append({"seg": seg, "fid": fid, "expr": expr, **kw})


# --- Segment A: take out the flashlight (unlit) — 10 frames -----------------
F("A", "neutral_closed", idx=1, idle=True)
F("A", "neutral_closed", idx=2, hands={"r": {"wrist": (278, 104), "ang": math.pi / 2}}, flash_stow=True)
F("A", "neutral_closed", idx=3, hands={"r": {"wrist": (268, 112), "ang": math.pi / 2}}, flash_stow=True)
F("A", "neutral_closed", idx=4, hands={"r": {"role": "stow_grip"}}, flash_stow=True)
F("A", "neutral_closed", idx=5, hands={"r": {"role": "stow_grip"}}, flash_stow=(240, 98))
# researcher note: no orientation sweep - the flashlight leaves storage already
# aimed at the stone (re-orientation happens behind the table edge), the hand
# simply carries it up-right along the aim corridor
F("A", "neutral_closed", idx=6, hands={"r": {"role": "aim"}}, flash_aim=TARGET_REST, carry_wrist=(272, 112))
F("A", "neutral_closed", idx=7, hands={"r": {"role": "aim"}}, flash_aim=TARGET_REST, carry_wrist=(284, 110))
F("A", "neutral_closed", idx=8, hands={"r": {"role": "aim"}}, flash_aim=TARGET_REST, carry_wrist=(294, 108))
F("A", "neutral_closed", idx=9, hands={"r": {"role": "aim"}}, flash_aim=TARGET_REST, carry_wrist=(306, 112))
F("A", "neutral_closed", idx=10, hands={"r": {"role": "aim"}}, flash_aim=TARGET_REST)

# --- Segment B: press the button + ignite + first lighting pan — 8 frames ---
F("B", "focus_smile", idx=1, hands={"r": {"role": "aim"}}, flash_aim=TARGET_REST,
  thumb={"r": {"phase": 0.72}})
F("B", "focus_smile", idx=2, hands={"r": {"role": "aim"}}, flash_aim=TARGET_REST,
  thumb={"r": {"phase": 1.0}})
F("B", "focus_smile", idx=3, hands={"r": {"role": "aim"}}, flash_aim=TARGET_REST,
  thumb={"r": {"phase": 1.0}}, press_hold=True)
F("B", "focus_smile", idx=4, hands={"r": {"role": "aim"}}, flash_aim=TARGET_REST,
  thumb={"r": {"phase": 1.0}}, beam={"ignite": True, "target": TARGET_REST})
F("B", "focus_smile", idx=5, hands={"r": {"role": "aim"}}, flash_aim=TARGET_REST,
  thumb={"r": {"phase": 1.0}}, beam={"target": TARGET_REST}, lit=True)
F("B", "focus_smile", idx=6, hands={"r": {"role": "aim"}}, flash_aim=PAN_POINTS[0],
  thumb={"r": {"phase": 1.0}}, beam={"target": PAN_POINTS[0]}, lit=True)
F("B", "focus_smile", idx=7, hands={"r": {"role": "aim"}}, flash_aim=PAN_POINTS[1],
  thumb={"r": {"phase": 1.0}}, beam={"target": PAN_POINTS[1]}, lit=True)
F("B", "focus_smile", idx=8, hands={"r": {"role": "aim"}}, flash_aim=TARGET_REST,
  thumb={"r": {"phase": 1.0}}, beam={"target": TARGET_REST}, lit=True, marker=True)

# --- Segment C: lift the stone with the left hand, beam follows — 10 frames --
LIFT_PATH = ((217, 104), (216, 96), (216, 90))
for i, (seg_idx, stone_y) in enumerate([(1, None), (2, None), (3, None),
                                        (4, LIFT_PATH[0]), (5, LIFT_PATH[1]), (6, LIFT_PATH[2])]):
    l_role = "stone_scoop" if seg_idx == 3 else ("stone_touch" if seg_idx == 2 else "stone_support")
    tgt = (TARGET_REST if stone_y is None else
           (stone_y[0] + kp.STONE["surface_detail_target"][0], stone_y[1] + kp.STONE["surface_detail_target"][1]))
    F("C", "focus_smile", idx=seg_idx,
      hands={"l": {"role": l_role}, "r": {"role": "aim"}},
      flash_aim=tgt, thumb={"r": {"phase": 1.0}}, beam={"target": tgt}, lit=True,
      stone_lift=(stone_y if stone_y is not None else STONE_REST),
      stone_on_table=(stone_y is None))
for i, off in ((7, (-2, -2)), (8, (2, -3)), (9, (0, -6))):
    F("C", "focus_smile", idx=i, hands={"l": {"role": "stone_support"}, "r": {"role": "aim"}},
      flash_aim=(TARGET_REST[0] + off[0], TARGET_REST[1] + off[1]), thumb={"r": {"phase": 1.0}},
      beam={"target": (TARGET_REST[0] + off[0], TARGET_REST[1] + off[1])}, lit=True,
      stone_held=(216, 90, 0.0))
F("C", "focus_smile", idx=10, hands={"l": {"role": "stone_support"}, "r": {"role": "aim"}},
  flash_aim=(TARGET_REST[0], TARGET_REST[1] - 7), thumb={"r": {"phase": 1.0}},
  beam={"target": (TARGET_REST[0], TARGET_REST[1] - 7)}, lit=True, marker=True,
  stone_held=(216, 90, 0.0))

# --- Segment D: turn the stone to its other side — 9 frames -----------------
HELD_CENTER = (216 + kp.STONE["size"][0] / 2, 90 + kp.STONE["size"][1] / 2)
for i, theta in enumerate((0.0, 30.0, 60.0, 90.0, 120.0, 150.0, 180.0)):
    rot = stone_rotated(theta, HELD_CENTER)
    expr = "focus_smile" if i == 0 else "skeptical"
    F("D", expr, idx=i + 1, hands={"l": {"role": "stone_support"}, "r": {"role": "aim"}},
      flash_aim=rot["target_abs"], thumb={"r": {"phase": 1.0}},
      beam={"target": rot["target_abs"]}, lit=True, marker=(i == 0 or i == 7),
      stone_held=(216, 90, theta))
F("D", "skeptical", idx=8, hands={"l": {"role": "stone_support"}, "r": {"role": "aim"}},
  flash_aim=(TARGET_REST[0] - 8, TARGET_REST[1] - 10), thumb={"r": {"phase": 1.0}},
  beam={"target": (TARGET_REST[0] - 8, TARGET_REST[1] - 10)}, lit=True,
  stone_held=(216, 90, 180.0))
F("D", "skeptical", idx=9, hands={"l": {"role": "stone_support"}, "r": {"role": "aim"}},
  flash_aim=(TARGET_REST[0] - 6, TARGET_REST[1] - 11), thumb={"r": {"phase": 1.0}},
  beam={"target": (TARGET_REST[0] - 6, TARGET_REST[1] - 11)}, lit=True, marker=True,
  stone_held=(216, 90, 180.0))

# --- Segment E: toggle off, stone down, flashlight STOW (no table), magnifier out — 16
# Tool lifecycle (J3-A1): flashlight stowed(A01) -> drawing(A02-A05) -> held(A06-E07)
# -> drawing(E08-E11: carried to the slot, release contact) -> stowed(E12+, fully hidden);
# magnifier stowed(A01-E13) -> drawing(E14) -> held(E15-F16) -> drawing(F17-F18) -> stowed(F19+).
# No tool ever rests on the tabletop.
F("E", "skeptical", idx=1, hands={"l": {"role": "stone_support"}, "r": {"role": "aim"}},
  flash_aim=(TARGET_REST[0] - 6, TARGET_REST[1] - 11), thumb={"r": {"phase": 1.0}},
  beam={"target": (TARGET_REST[0] - 6, TARGET_REST[1] - 11)}, lit=True, marker=True,
  stone_held=(216, 90, 180.0))
F("E", "skeptical", idx=2, hands={"l": {"role": "stone_support"}, "r": {"role": "aim"}},
  flash_aim=(TARGET_REST[0] - 6, TARGET_REST[1] - 11), thumb={"r": {"phase": 1.0}},
  stone_held=(216, 90, 180.0))
F("E", "neutral_closed", idx=3, hands={"l": {"role": "stone_support"}, "r": {"role": "aim"}},
  flash_aim=(TARGET_REST[0] - 6, TARGET_REST[1] - 11), stone_held=(216, 90, 180.0))
F("E", "neutral_closed", idx=4, hands={"l": {"role": "stone_support"}, "r": {"role": "aim"}},
  flash_aim=(TARGET_REST[0] - 6, TARGET_REST[1] - 11), stone_rot_down=(135.0, (234, 116)))
F("E", "neutral_closed", idx=5, hands={"l": {"role": "stone_support"}, "r": {"role": "aim"}},
  flash_aim=(TARGET_REST[0] - 6, TARGET_REST[1] - 11), stone_rot_down=(90.0, (227, 120)))
F("E", "neutral_closed", idx=6, hands={"l": {"role": "stone_support"}, "r": {"role": "aim"}},
  flash_aim=(TARGET_REST[0] - 6, TARGET_REST[1] - 11), stone_rot_down=(45.0, (222, 114)))
F("E", "neutral_closed", idx=7, hands={"l": {"role": "stone_press"}, "r": {"role": "aim"}},
  flash_aim=(TARGET_REST[0] - 6, TARGET_REST[1] - 11), stone_table=True)
F("E", "neutral_closed", idx=8, hands={"l": {"wrist": (234, 104), "ang": 1.35},
                                       "r": {"role": "aim"}}, flash_carry=(-171.7, (300, 116)),
  stone_table=True)
F("E", "neutral_closed", idx=9, hands={"r": {"role": "aim"}}, flash_carry=(-171.7, (282, 116)),
  stone_table=True)
F("E", "neutral_closed", idx=10, hands={"r": {"role": "aim"}}, flash_carry=(-171.7, (265, 116)),
  stone_table=True)
F("E", "neutral_closed", idx=11, hands={"r": {"wrist": (265, 116), **OPEN_RELEASE}},
  flash_stow_release=FLASH_STOW, stone_table=True)
F("E", "neutral_closed", idx=12, hands={"r": {"wrist": (278, 110), "ang": math.pi / 2}}, stone_table=True, flash_fully_stowed=True)
F("E", "neutral_closed", idx=13, hands={"r": {"wrist": (346, 115), "ang": math.pi / 2}}, stone_table=True, flash_fully_stowed=True)
F("E", "neutral_closed", idx=14, hands={"r": {"role": "magnifier_stow_grip"}},
  magnifier_stow_grip=MAG_DRAW, stone_table=True)
F("E", "neutral_closed", idx=15, hands={"r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_carry=((298, 100), True), stone_table=True)
F("E", "neutral_closed", idx=16, hands={"r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_carry=((280, 108), True), stone_table=True)

# --- Segment F: inspect, verdict, magnifier STOW (no table), idle — 20 frames -
F("F", "confused", idx=1, hands={"r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_carry=((276, 104), True), stone_table=True)
F("F", "confused", idx=2, hands={"r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_carry=((260, 110), True), stone_table=True)
F("F", "confused", idx=3, hands={"l": {"role": "stone_stabilize"},
                                 "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((252, 120), True), stone_table=True)
F("F", "confused", idx=4, hands={"l": {"role": "stone_stabilize"},
                                 "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((247.8, 129.2), True), stone_table=True)
F("F", "confused", idx=5, hands={"l": {"role": "stone_stabilize"},
                                 "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((243, 131), True), stone_table=True)
F("F", "confused", idx=6, hands={"l": {"role": "stone_stabilize"},
                                 "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((252, 130), True), stone_table=True)
F("F", "confused", idx=7, hands={"l": {"role": "stone_stabilize"},
                                 "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((247.8, 129.2), True), stone_table=True)
F("F", "happy", idx=8, hands={"l": {"role": "stone_stabilize"},
                              "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((247.8, 129.2), True), stone_table=True)
F("F", "happy", idx=9, hands={"l": {"role": "stone_stabilize"},
                              "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((247.8, 124), True), stone_table=True, bubble=True, bubble_dy=0)
F("F", "happy", idx=10, hands={"l": {"role": "stone_stabilize"},
                               "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((247.8, 124), True), stone_table=True, bubble=True, bubble_dy=-2)
F("F", "happy", idx=11, hands={"l": {"role": "stone_stabilize"},
                               "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((247.8, 124), True), stone_table=True, bubble=True, bubble_dy=-3)
F("F", "happy", idx=12, hands={"l": {"role": "stone_stabilize"},
                               "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((247.8, 124), True), stone_table=True, bubble=True, bubble_dy=-2)
F("F", "happy", idx=13, hands={"l": {"role": "stone_stabilize"},
                               "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((247.8, 124), True), stone_table=True, bubble=True, bubble_dy=0)
F("F", "happy", idx=14, hands={"l": {"role": "stone_stabilize"},
                               "r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_inspect=((247.8, 124), True), stone_table=True, bubble=True, bubble_dy=-2)
F("F", "neutral_closed", idx=15, hands={"r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_carry=((258, 112), True), stone_table=True)
F("F", "neutral_closed", idx=16, hands={"r": {"role": "magnifier_handle", "dy": -1}},
  magnifier_carry=((276, 104), True), stone_table=True)
F("F", "neutral_closed", idx=17, hands={"r": {"wrist": (318, 99), **OPEN_RELEASE}},
  magnifier_stow_release=(306, 100), stone_table=True)
F("F", "neutral_closed", idx=18, hands={"r": {"wrist": (318, 104), **OPEN_RELEASE}},
  magnifier_stow_release=(306, 106), stone_table=True)
F("F", "neutral_closed", idx=19, hands={"r": {"wrist": (300, 108), "ang": math.pi / 2}}, stone_table=True, magnifier_fully_stowed=True)
F("F", "neutral_closed", idx=20, idle=True, flash_fully_stowed=True, magnifier_fully_stowed=True)


def compose_frame(spec: dict[str, Any]) -> dict[str, Any]:
    """Render one frame; hands are resolved from the placed object anchors."""
    expr = spec["expr"]
    hands: dict[str, Any] = {}
    thumbs: dict[str, dict[str, Any]] = {}
    for side in ("l", "r"):
        spec_h = spec.get("hands", {}).get(side)
        if spec_h:
            hands[side] = dict(spec_h)

    layers = {
        "legs": legs_for(expr, hands),
        "body": body_for(expr, hands),
        "rear_props": blank(),
        "scene_table": blank(),
        "table_props": blank(),
        "held_props": blank(),
        "arms_fg": blank(),
        "fx": blank(),
    }
    layers["scene_table"].alpha_composite(kp.v3.img_table_wood_2x, kp.v3.TABLE_POS)
    layers["scene_table"].alpha_composite(kp.v3.img_table_runner_2x, kp.v3.TABLE_POS)
    layers["scene_table"].alpha_composite(kp.v3.img_sign, kp.v3.SIGN_POS)

    meta: dict[str, Any] = {"seg": spec["seg"], "fid": spec["fid"], "expr": expr}

    # --- stone (first: the left-hand anchors derive from its silhouette) ------
    stone_pos = STONE_REST
    stone_img = kp.STONE["img"]
    if spec.get("stone_table"):
        layers["table_props"].alpha_composite(stone_img, STONE_REST)
        meta["stone"] = {"layer": "table", "pos": list(STONE_REST), "theta": 0.0}
    elif spec.get("stone_lift") is not None:
        sp = spec["stone_lift"]
        if sp[1] != STONE_REST[1]:  # airborne while being lifted
            layers["held_props"].alpha_composite(stone_img, sp)
            meta["stone"] = {"layer": "held", "pos": list(sp), "theta": 0.0}
        else:
            layers["table_props"].alpha_composite(stone_img, sp)
            meta["stone"] = {"layer": "table", "pos": list(sp), "theta": 0.0}
        stone_pos = sp
    elif spec.get("stone_held") is not None:
        sx, sy, theta = spec["stone_held"]
        rot = stone_rotated(theta, HELD_CENTER)
        layers["held_props"].alpha_composite(rot["img"], rot["pos"])
        stone_pos, stone_img = rot["pos"], rot["img"]
        meta["stone"] = {"layer": "held", "pos": list(rot["pos"]), "theta": theta}
    elif spec.get("stone_rot_down") is not None:
        theta, center = spec["stone_rot_down"]
        rot = stone_rotated(theta, center)
        layers["held_props"].alpha_composite(rot["img"], rot["pos"])
        stone_pos, stone_img = rot["pos"], rot["img"]
        meta["stone"] = {"layer": "held", "pos": list(rot["pos"]), "theta": theta}
    else:
        layers["table_props"].alpha_composite(stone_img, STONE_REST)
        meta["stone"] = {"layer": "table", "pos": list(STONE_REST), "theta": 0.0}

    # per-frame stone geometry (content bbox in canvas space) for hand anchors
    s_arr = np.array(stone_img)
    s_mask = s_arr[:, :, 3] >= 128
    sys_, sxs_ = np.where(s_mask)
    sb = {"x0": STONE_REST[0] - 8 + int(sxs_.min()) if False else int(sxs_.min()) + stone_pos[0],
          "x1": int(sxs_.max()) + stone_pos[0],
          "y0": int(sys_.min()) + stone_pos[1],
          "y1": int(sys_.max()) + stone_pos[1]}
    stone_target_abs = (stone_pos[0] + kp.STONE["surface_detail_target"][0],
                        stone_pos[1] + kp.STONE["surface_detail_target"][1])
    if spec.get("stone_held") is not None:
        rot = stone_rotated(spec["stone_held"][2], HELD_CENTER)
        stone_target_abs = rot["target_abs"]
    elif spec.get("stone_rot_down") is not None:
        rot = stone_rotated(spec["stone_rot_down"][0], spec["stone_rot_down"][1])
        stone_target_abs = rot["target_abs"]
    meta["stone"]["target_abs"] = [round(v, 1) for v in stone_target_abs]

    # --- resolve anchor-driven hands -----------------------------------------
    for side in ("l", "r"):
        h = hands.get(side)
        if not h or "role" not in h:
            continue
        role = h["role"]
        if side == "r" and role in ("magnifier_handle", "magnifier_stow_grip", "magnifier_handle_table"):
            continue  # resolved in the second pass, after the magnifier is placed
        if side == "l":
            if role == "stone_support":       # lower-left flank of this frame's silhouette
                hands[side]["wrist"] = (sb["x0"] + 1, sb["y1"] + 2)
                hands[side]["ang"] = -1.15
            elif role == "stone_press":        # palm on the stone top
                hands[side]["wrist"] = (sb["x0"] + 11, sb["y0"] - 5)
                hands[side]["ang"] = 1.35
            elif role == "stone_touch":        # fingertips on the upper-left
                hands[side]["wrist"] = (sb["x0"] + 4, sb["y0"] + 8)
                hands[side]["ang"] = 1.1
            elif role == "stone_scoop":        # at the lower-left (scooping under)
                hands[side]["wrist"] = (sb["x0"] + 1, sb["y1"] - 2)
                hands[side]["ang"] = 1.2
            elif role == "stone_stabilize":    # press the left face (P08 rule)
                hands[side]["wrist"] = (sb["x0"] + 1, sb["y0"] + 14)
                hands[side]["ang"] = 1.35
            elif role == "aim":                # flashlight grip on this hand's wrist
                if spec.get("carry_wrist") is not None:
                    hands[side]["wrist"] = spec["carry_wrist"]
                elif spec.get("flash_carry") is not None:
                    hands[side]["wrist"] = spec["flash_carry"][1]
                else:
                    hands[side].setdefault("wrist", AIM_WRIST)
                hands[side].setdefault("ang", AIM_HANG)
            elif role == "flash_table_grip":   # grip the tabletop flashlight tube
                hands[side]["wrist"] = (FLASH_TABLE[0] + int(kp.FLASH["grip_anchor"][0]),
                                        FLASH_TABLE[1] + int(kp.FLASH["grip_anchor"][1]) - 2)
                hands[side]["ang"] = math.pi / 2
        else:
            if role == "stow_grip":            # on the stowed flashlight tube top
                hands[side]["wrist"] = STORAGE_HOLD_WRIST
                hands[side]["ang"] = math.pi / 2
            elif role == "flash_table_grip":   # on the tabletop flashlight grip
                hands[side]["wrist"] = (FLASH_TABLE[0] + int(kp.FLASH["grip_anchor"][0]),
                                        FLASH_TABLE[1] + int(kp.FLASH["grip_anchor"][1]) - 2)
                hands[side]["ang"] = math.pi / 2
            elif role == "magnifier_handle":   # on the handle anchor of the placed magnifier
                handle = spec.get("_magnifier_handle_abs")
                if handle:
                    dy = h.get("dy", -1)
                    hands[side]["wrist"] = (int(round(handle[0])), int(round(handle[1])) + dy)
                    hands[side]["ang"] = AIM_HANG
            elif role == "magnifier_stow_grip":  # curled over the edge onto the handle
                handle = spec.get("_magnifier_handle_abs")
                hands[side]["wrist"] = (int(round(handle[0])), int(round(handle[1])) - 4)
                hands[side]["ang"] = math.pi / 2

            elif role == "magnifier_table_release":
                handle_local = kp.mirror_point(kp.MAG["handle_grip_anchor"], kp.MAG["size"])
                hands[side]["wrist"] = (int(MAG_TABLE[0] + handle_local[0]) - 26, MAG_TABLE[1] - 2)
                hands[side]["ang"] = math.pi / 2
            elif role == "aim":
                if spec.get("flash_carry") is not None:
                    hands[side]["wrist"] = spec["flash_carry"][1]
                else:
                    hands[side].setdefault("wrist", AIM_WRIST)
                hands[side].setdefault("ang", AIM_HANG)

    # --- flashlight -----------------------------------------------------------
    flash_meta = None
    if spec.get("flash_stow"):
        stow_pos = spec["flash_stow"] if isinstance(spec["flash_stow"], tuple) else (240, 106)
        layers["rear_props"].alpha_composite(kp.FLASH["img"], stow_pos)
        flash_meta = {"layer": "rear", "pos": list(stow_pos), "deg": 0.0}
    elif spec.get("flash_carry") is not None:
        deg, wrist = spec["flash_carry"]
        placed = place_flashlight(deg, wrist)
        layers["held_props"].alpha_composite(placed["img"], placed["pos"])
        flash_meta = {"layer": "held", "pos": list(placed["pos"]), "deg": placed["deg"],
                      "grip_abs": list(placed["grip_anchor_abs"]), "emitter_abs": list(placed["beam_origin_abs"])}
    elif spec.get("flash_aim") is not None:
        placed = place_flashlight(0.0, hands["r"]["wrist"], spec["flash_aim"])
        layers["held_props"].alpha_composite(placed["img"], placed["pos"])
        flash_meta = {"layer": "held", "pos": list(placed["pos"]), "deg": placed["deg"],
                      "grip_abs": list(placed["grip_anchor_abs"]), "emitter_abs": list(placed["beam_origin_abs"])}
    elif spec.get("flash_table"):
        layers["table_props"].alpha_composite(kp.FLASH["img"], FLASH_TABLE)
        flash_meta = {"layer": "table", "pos": list(FLASH_TABLE), "deg": 0.0}
    elif spec.get("flash_grip_table"):
        # fresh composition: re-paste the tabletop flashlight body, otherwise it
        # vanishes from the grip frame (review finding)
        layers["table_props"].alpha_composite(kp.FLASH["img"], FLASH_TABLE)
        flash_meta = {"layer": "table", "pos": list(FLASH_TABLE), "deg": 0.0, "gripped": True}
    elif spec.get("flash_stow_release"):
        # J3-A1: the release-contact frame - the flashlight sits in the stow slot
        # behind the edge (top strip visible, below occluded) while the fingers open
        layers["rear_props"].alpha_composite(kp.FLASH["img"], spec["flash_stow_release"])
        flash_meta = {"layer": "rear", "pos": list(spec["flash_stow_release"]), "deg": 0.0}
    meta["flashlight"] = flash_meta

    # --- beam ---------------------------------------------------------------
    beam_meta = None
    if spec.get("beam"):
        b = spec["beam"]
        target = b["target"]
        if flash_meta and flash_meta.get("emitter_abs"):
            emitter = flash_meta["emitter_abs"]
            unit = _aim_unit(emitter, target)
            draw_beam(layers["fx"], emitter, unit, ignite=b.get("ignite", False))
            if spec.get("lit"):
                draw_lit_patch(layers["fx"], target)
            beam_meta = {"on": True, "target_abs": [round(v, 1) for v in target],
                         "emitter_abs": [round(v, 1) for v in emitter],
                         "unit": [round(u, 3) for u in unit], "ignite": b.get("ignite", False)}
        else:
            beam_meta = {"on": False, "reason": "no held flashlight"}
    meta["beam"] = beam_meta
    if spec.get("marker") and beam_meta and beam_meta["on"]:
        kp.draw_inspection_marker(layers["fx"], spec["beam"]["target"])

    # --- magnifier ------------------------------------------------------------
    mag_meta = None
    if spec.get("magnifier_stow_grip"):
        spot = spec["magnifier_stow_grip"]
        placed = magnifier_at_lens(None, True, zoom=False, force_pos=spot)
        layers["rear_props"].alpha_composite(kp.flip_hard(kp.MAG["img"]), spot)
        handle_abs = placed["handle_abs"]
        spec["_magnifier_handle_abs"] = handle_abs
        mag_meta = {"layer": "rear", "pos": list(spot), "flip": True, "zoom": False,
                    "handle_abs": [round(v, 1) for v in handle_abs]}
    elif spec.get("magnifier_carry") is not None:
        center, flip = spec["magnifier_carry"]
        placed = magnifier_at_lens(center, flip, zoom=False)
        layers["held_props"].alpha_composite(placed["held_img"], (0, 0))
        spec["_magnifier_handle_abs"] = placed["handle_abs"]
        mag_meta = {"layer": "held", "pos": list(placed["pos"]), "flip": flip, "zoom": False,
                    "lens_center": list(placed["lens_center"]),
                    "handle_abs": [round(v, 1) for v in placed["handle_abs"]]}
    elif spec.get("magnifier_inspect") is not None:
        center, zoom = spec["magnifier_inspect"]
        placed = magnifier_at_lens(center, True, zoom=zoom, stone_at=STONE_REST)
        layers["held_props"].alpha_composite(placed["held_img"], (0, 0))
        spec["_magnifier_handle_abs"] = placed["handle_abs"]
        mag_meta = {"layer": "held", "pos": list(placed["pos"]), "flip": True,
                    "zoom": placed["zoom"], "lens_center": list(center),
                    "handle_abs": [round(v, 1) for v in placed["handle_abs"]]}
    elif spec.get("magnifier_table"):
        # researcher revision: the handle keeps pointing to the lower-right for
        # the whole animation - the tabletop magnifier uses the mirrored pose
        layers["table_props"].alpha_composite(kp.flip_hard(kp.MAG["img"]), MAG_TABLE)
        handle_local = kp.mirror_point(kp.MAG["handle_grip_anchor"], kp.MAG["size"])
        handle_abs = (MAG_TABLE[0] + handle_local[0], MAG_TABLE[1] + handle_local[1])
        spec["_magnifier_handle_abs"] = handle_abs
        mag_meta = {"layer": "table", "pos": list(MAG_TABLE), "flip": True, "zoom": False,
                    "handle_abs": [round(v, 1) for v in handle_abs]}
    elif spec.get("magnifier_grip_table"):
        # fresh composition: the tabletop magnifier body must be re-pasted here,
        # otherwise it vanishes from this frame (review finding)
        layers["table_props"].alpha_composite(kp.flip_hard(kp.MAG["img"]), MAG_TABLE)
        handle_local = kp.mirror_point(kp.MAG["handle_grip_anchor"], kp.MAG["size"])
        handle_abs = (MAG_TABLE[0] + handle_local[0], MAG_TABLE[1] + handle_local[1])
        spec["_magnifier_handle_abs"] = handle_abs
        mag_meta = {"layer": "table", "pos": list(MAG_TABLE), "flip": True, "zoom": False,
                    "gripped": True, "handle_abs": [round(v, 1) for v in handle_abs]}
    elif spec.get("magnifier_stow_release"):
        layers["rear_props"].alpha_composite(kp.flip_hard(kp.MAG["img"]), spec["magnifier_stow_release"])
        mag_meta = {"layer": "rear", "pos": list(spec["magnifier_stow_release"]), "flip": True, "zoom": False}
    meta["magnifier"] = mag_meta

    # --- re-resolve anchor-driven hands that depended on placed props ---------
    for side in ("l", "r"):
        h = hands.get(side)
        if not h or "role" not in h:
            continue
        role = h["role"]
        if side == "r" and role in ("magnifier_handle", "magnifier_stow_grip", "magnifier_handle_table"):
            handle = spec.get("_magnifier_handle_abs")  # always the flipped/actual anchor
            if handle:
                if role == "magnifier_handle":
                    dy = h.get("dy", -1)
                    hands[side]["wrist"] = (int(round(handle[0])), int(round(handle[1])) + dy)
                    hands[side]["ang"] = AIM_HANG
                elif role == "magnifier_stow_grip":
                    hands[side]["wrist"] = (int(round(handle[0])), int(round(handle[1])) - 4)
                    hands[side]["ang"] = math.pi / 2
                else:  # magnifier_handle_table
                    hands[side]["wrist"] = (int(round(handle[0])), int(round(handle[1])) - 1)
                    hands[side]["ang"] = math.pi / 2

    # --- thumb ------------------------------------------------------------------
    if spec.get("thumb"):
        for side, t in spec["thumb"].items():
            if hands.get(side):
                wrist = hands[side]["wrist"]
                placed = (place_flashlight(0.0, wrist, spec["flash_aim"])
                          if spec.get("flash_aim") else
                          place_flashlight(spec.get("flash_carry", (0.0, wrist))[0], wrist))
                button = j3_button_abs(placed)
                phase = t["phase"]
                tip = (int(round(wrist[0] + (button[0] - wrist[0]) * phase)),
                       int(round(wrist[1] + (button[1] - wrist[1]) * phase)))
                thumbs[side] = {"palm": (int(wrist[0]), int(wrist[1])), "tip": tip,
                                "button": button, "tip_dist": math.dist(tip, button)}

    arms = arms_layer(hands, thumbs)
    # grip illusion (researcher request): when a hand touches the stone from the
    # side/under, the overlapping part hides behind the stone silhouette
    l_role = hands.get("l", {}).get("role")
    if l_role in ("stone_support", "stone_touch", "stone_scoop", "stone_stabilize"):
        s_mask_canvas = np.zeros((280, 480), dtype=bool)
        sm = np.array(stone_img)[:, :, 3] >= 200
        s_mask_canvas[stone_pos[1]:stone_pos[1] + sm.shape[0], stone_pos[0]:stone_pos[0] + sm.shape[1]] = sm
        arr = np.array(arms)
        cut = s_mask_canvas & (arr[:, :, 3] > 0)
        arr[cut] = 0
        arms = kp.hard_alpha(Image.fromarray(arr, mode="RGBA"))
    layers["arms_fg"] = arms

    # --- fx extras ------------------------------------------------------------
    if spec.get("bubble"):
        dy = int(spec.get("bubble_dy", 0))
        layers["fx"].alpha_composite(Image.open(ROOT / kp.BUBBLE_PRELIMINARY).convert("RGBA"),
                                     (kp.v3.BUBBLE_POS[0], kp.v3.BUBBLE_POS[1] + dy))

    frame = compose_layers(layers)
    # J3-A1 tool lifecycle states (stowed / drawing / held; "table" is illegal)
    def _tool_state(layer: str | None, fully_hidden: bool) -> str:
        if fully_hidden:
            return "stowed"
        if layer == "held":
            return "held"
        if layer == "rear":
            return "drawing"  # visible at the back edge, in transit
        return "stowed"

    fl_state = "stowed"
    if flash_meta:
        fl_state = _tool_state(flash_meta.get("layer"), False)
    if spec.get("idle") or spec.get("flash_fully_stowed"):
        fl_state = "stowed"
    mg_state = "stowed"
    if mag_meta and mag_meta.get("layer") == "held":
        mg_state = "held"
    elif mag_meta and mag_meta.get("layer") == "rear":
        mg_state = "drawing"
    if spec.get("idle") or spec.get("magnifier_fully_stowed"):
        mg_state = "stowed"
    meta["tool_states"] = {"flashlight": fl_state, "magnifier": mg_state}

    meta["hands"] = {s2: {"wrist": list(h["wrist"])} for s2, h in hands.items()}
    meta["thumbs"] = {s2: {"tip": list(t["tip"]), "button": [round(v, 1) for v in t["button"]],
                           "tip_dist": round(t["tip_dist"], 1)} for s2, t in thumbs.items()}
    return {"frame": frame, "layers": layers, "meta": meta}


def _aim_unit(emitter: tuple[float, float], target: tuple[float, float]) -> tuple[float, float]:
    vx, vy = target[0] - emitter[0], target[1] - emitter[1]
    ln = math.hypot(vx, vy)
    return (vx / ln, vy / ln)


def j3_button_abs(placed: dict[str, Any]) -> tuple[float, float]:
    """Tail-cap button anchor mapped through the flashlight placement."""
    img = kp.FLASH["img"]
    size = img.size
    deg = placed["deg"]
    new_size = kp.rotated_size(size[0], size[1], deg) if abs(deg % 360) > 1e-9 else size
    rel = kp.xform_point(_BUTTON_LOCAL, deg, size, new_size)
    return (rel[0] + placed["pos"][0], rel[1] + placed["pos"][1])


def magnifier_at_lens(lens_center: tuple[float, float] | None, flip: bool, zoom: bool,
                      stone_at: tuple[int, int] | None = None,
                      force_pos: tuple[int, int] | None = None) -> dict[str, Any]:
    lens_local = kp.mirror_point(kp.MAG["lens_center"], kp.MAG["size"]) if flip else kp.MAG["lens_center"]
    if force_pos is not None:
        pos = force_pos
        lens_center = (pos[0] + lens_local[0], pos[1] + lens_local[1])
    else:
        pos = (int(round(lens_center[0] - lens_local[0])), int(round(lens_center[1] - lens_local[1])))
    placed = kp.place_fixed(kp.MAG, flip, 0, pos)
    handle = placed["handle_grip_anchor_abs"]
    out: dict[str, Any] = {"placed": placed, "pos": pos, "lens_center": lens_center,
                           "handle_abs": handle, "zoom": False}
    held = blank()
    if zoom and stone_at is not None:
        local = (lens_center[0] - stone_at[0], lens_center[1] - stone_at[1])
        patch = kp.magnified_surface_patch(kp.STONE["img"], local)
        hollow = kp.derive_hollow_magnifier()
        held.alpha_composite(patch["img"],
                             (int(round(pos[0] + hollow["lens_center"][0] - patch["img"].width / 2)),
                              int(round(pos[1] + hollow["lens_center"][1] - patch["img"].height / 2))))
        held.alpha_composite(hollow["img"], pos)
        out["patch"] = patch
        out["zoom"] = True
        out["local"] = local
    else:
        held.alpha_composite(placed["img"], pos)
    out["held_img"] = kp.hard_alpha(held)  # full canvas, already positioned -> paste at (0, 0)
    return out


def _measure_button() -> tuple[float, float]:
    arr = np.array(kp.FLASH["img"])
    red = (arr[:, :, 3] == 255) & (arr[:, :, 0] > 150) & (arr[:, :, 1] < 110)
    ys, xs = np.where(red)
    return (float(xs.mean()), float(ys.mean()))


_BUTTON_LOCAL = _measure_button()


# ---------------------------------------------------------------------------
# production checks
# ---------------------------------------------------------------------------

class CheckReport:
    def __init__(self) -> None:
        self.rows: list[dict[str, Any]] = []

    def add(self, check: str, detail: str, ok: bool) -> None:
        self.rows.append({"check": check, "detail": detail, "status": "PASS" if ok else "FAIL"})

    @property
    def failed(self) -> int:
        return sum(1 for r in self.rows if r["status"] == "FAIL")


def _green_dominant(arr: np.ndarray) -> np.ndarray:
    g = arr[:, :, 1].astype(int)
    r = arr[:, :, 0].astype(int)
    b = arr[:, :, 2].astype(int)
    return (arr[:, :, 3] > 0) & (g - np.maximum(r, b) >= 15) & (g >= 60)


def validate_manifest_for_registry(
    manifest_data: Any,
    anim_dir: Path,
    expected_files: list[str] | None = None,
    assets_root: Path | None = None,
) -> tuple[bool, list[str], int]:
    """Validate a manifest dict against scripts/animation_registry.gd rules.

    Returns (ok, errors, total_duration_ms).
    """
    errors: list[str] = []
    if not isinstance(manifest_data, dict):
        return False, ["manifest root must be a JSON object"], 0

    anim_id = str(manifest_data.get("id", "")).strip()
    if not anim_id:
        errors.append("missing or empty 'id'")

    playback_mode = str(manifest_data.get("playback_mode", "")).strip()
    if playback_mode not in ("loop", "one_shot", "hold"):
        errors.append(f"invalid playback_mode '{playback_mode}'")

    base_fps = manifest_data.get("base_fps", 8.0)
    if isinstance(base_fps, bool) or not isinstance(base_fps, (int, float)) or float(base_fps) <= 0.0:
        errors.append(f"invalid base_fps {base_fps!r} (must be > 0)")

    raw_frames = manifest_data.get("frames")
    if not isinstance(raw_frames, list) or len(raw_frames) == 0:
        errors.append("'frames' must be a non-empty array")
        return False, errors, 0

    expected_size = manifest_data.get("canvas_size")
    check_size = (
        isinstance(expected_size, list)
        and len(expected_size) == 2
        and all(not isinstance(v, bool) and isinstance(v, int) and v > 0 for v in expected_size)
    )
    resolved_root = (assets_root or (ROOT / "assets")).resolve()
    resolved_anim_dir = anim_dir.resolve()
    total_duration_ms = 0
    seen_files: list[str] = []

    for idx, fr in enumerate(raw_frames, start=1):
        if not isinstance(fr, dict):
            errors.append(f"frame {idx} must be an object")
            continue

        raw_file = fr.get("file")
        if not isinstance(raw_file, str) or not raw_file.strip():
            errors.append(f"frame {idx} missing non-empty 'file'")
            continue
        rel_file = raw_file.strip().replace("\\", "/")
        if rel_file.startswith("/") or ":" in rel_file:
            errors.append(f"frame {idx} invalid path '{rel_file}'")
            continue

        resolved_path = (resolved_anim_dir / rel_file).resolve()
        try:
            resolved_path.relative_to(resolved_root)
        except ValueError:
            errors.append(f"frame {idx} path escapes assets root: '{rel_file}'")
            continue

        if not resolved_path.is_file():
            errors.append(f"frame {idx} file not found: '{rel_file}'")
            continue

        dur_val = fr.get("duration_ms")
        if isinstance(dur_val, bool) or not isinstance(dur_val, (int, float)) or float(dur_val) <= 0.0:
            errors.append(f"frame {idx} invalid duration_ms={dur_val!r} (must be > 0)")
            continue
        dur_ms = int(round(float(dur_val)))
        total_duration_ms += dur_ms
        seen_files.append(rel_file)

        if check_size:
            with Image.open(resolved_path) as im:
                if list(im.size) != expected_size:
                    errors.append(f"frame {idx} size {list(im.size)} != canvas_size {expected_size}")

    if expected_files is not None and seen_files != expected_files:
        errors.append(
            f"frame file list mismatch: got {len(seen_files)} entries, expected {len(expected_files)} ordered entries"
        )

    return len(errors) == 0, errors, total_duration_ms


def run_checks(
    results: list[dict[str, Any]],
    manifest_path: Path,
    out_dir: Path | None = None,
    frames_dir: Path | None = None,
) -> CheckReport:
    report = CheckReport()
    target_out = out_dir or OUT_DIR
    target_frames = frames_dir or (target_out / "frames")
    assets_root = ROOT / "assets" if target_out.resolve() == OUT_DIR.resolve() else target_out.parent.resolve()

    def require(check: str, detail: str, ok: bool) -> None:
        report.add(check, detail, ok)

    # 1. every frame decodes, hard alpha, correct canvas
    bad: list[str] = []
    for r in results:
        arr = np.array(Image.open(target_frames / f"{r['meta']['global_fid']}.png").convert("RGBA"))
        if arr.shape[:2] != (280, 480) or not set(np.unique(arr[:, :, 3]).tolist()).issubset({0, 255}):
            bad.append(r["meta"]["fid"])
    require("frames_hard_alpha_canvas", f"{len(bad)} violation(s)" if bad else f"{len(results)} frames decode, 480x280, alpha in {{0,255}}", not bad)

    # 2. frame order / segment completeness
    ids = [r["meta"]["fid"] for r in results]
    segs: dict[str, list[int]] = {}
    for fid in ids:
        segs.setdefault(fid[:1], []).append(int(fid[1:]))
    contiguous = all(nums == list(range(1, len(nums) + 1)) for nums in segs.values())
    require("frame_order_complete", f"{len(ids)} frames, segments {sorted(segs.items())}, contiguous={contiguous}", contiguous and len(ids) == 73)

    # 3. toggle semantics: beam exactly where the states demand it
    beam_on_ids = {r["meta"]["fid"] for r in results if r["meta"]["beam"] and r["meta"]["beam"]["on"]}
    expect_on = {f"B{i:02d}" for i in range(4, 9)} | {f"C{i:02d}" for i in range(1, 11)} | {f"D{i:02d}" for i in range(1, 10)} | {"E01"}
    wrong = sorted(beam_on_ids ^ expect_on)
    require("toggle_semantics", f"beam on frames {sorted(beam_on_ids)} match the press/ignite/2nd-press plan", not wrong)

    # 4. beam origin at the real emitter on every beam-on frame
    worst = 0.0
    for r in results:
        b = r["meta"]["beam"]
        if not (b and b["on"]):
            continue
        fx = np.array(r["layers"]["fx"])
        unit = b["unit"]
        ys, xs = np.where(fx[:, :, 3] > 0)
        if not len(xs):
            worst = 999
            continue
        proj = xs * unit[0] + ys * unit[1]
        near = proj <= proj.min() + 2.0
        c = (float(xs[near].mean()), float(ys[near].mean()))
        worst = max(worst, math.hypot(c[0] - b["emitter_abs"][0], c[1] - b["emitter_abs"][1]))
    require("beam_origin_at_emitter", f"worst beam-start offset across {len(beam_on_ids)} beam frames = {worst:.1f}px <= 4", worst <= 4)

    # 5. see-through coverage on the stable-beam frames
    worst_cov = 0.0
    for r in results:
        b = r["meta"]["beam"]
        if not (b and b["on"]) or b.get("ignite"):
            continue
        fx = np.array(r["layers"]["fx"])
        mask = np.zeros(fx.shape[:2], dtype=bool)
        for c in BEAM_PALETTE:
            mask |= (fx[:, :, 0] == c[0]) & (fx[:, :, 1] == c[1]) & (fx[:, :, 2] == c[2])
        cone = (BEAM_W0 + BEAM_W1) / 2 * BEAM_LEN
        worst_cov = max(worst_cov, mask.sum() / cone)
    require("beam_see_through", f"worst stable-beam coverage = {worst_cov:.2f} <= {BEAM_COVER_MAX}", worst_cov <= BEAM_COVER_MAX)

    # 6. no jade green in any fx layer
    green = sum(int(np.sum(_green_dominant(np.array(r["layers"]["fx"])))) for r in results)
    require("fx_no_jade_green", f"green-dominant px across all fx layers = {green} (must be 0)", green == 0)

    # 7. press semantics: thumb tip on the button exactly at B02/B03 and E02
    press_frames = {"B02", "B03", "E02"}
    bad_press = []
    for r in results:
        fid = r["meta"]["fid"]
        thumbs = r["meta"]["thumbs"]
        if fid in press_frames:
            if "r" not in thumbs or thumbs["r"]["tip_dist"] > 2:
                bad_press.append(fid)
    require("thumb_press_semantics", f"press frames {sorted(press_frames)} with thumb on button: {len(bad_press)} violation(s)", not bad_press)

    # 8. stone support continuity during lift/hold/turn (C04-C10, D01-D09, E01-E05)
    bad_support = []
    for r in results:
        fid = r["meta"]["fid"]
        m = r["meta"]
        if not (fid.startswith(("C0", "D0", "E0")) and m["stone"]["layer"] == "held"):
            continue
        sp = m["hands"].get("l", {}).get("wrist")
        if sp is None:
            bad_support.append(fid)
            continue
        stone_mask = alpha_of(r["layers"]["held_props"])
        ys, xs = np.where(stone_mask)
        if not len(xs):
            bad_support.append(fid)
            continue
        box = (max(0, sp[0] - 9), max(0, sp[1] - 9))
        box = (box[0], box[1], min(480, box[0] + 19), min(280, box[1] + 19))
        overlap = int(np.sum(stone_mask[box[1]:box[3], box[0]:box[2]] > 0))
        if overlap < 2:
            bad_support.append(fid)
    require("stone_support_continuity", f"held-stone frames without left-hand contact: {sorted(set(bad_support)) or 'none'}", not bad_support)

    # 9. magnifier zoom: lens content provenance on every zoom frame
    worst_prov = 0
    zoom_frames = 0
    for r in results:
        mm = r["meta"]["magnifier"]
        if not (mm and mm.get("zoom")):
            continue
        zoom_frames += 1
        held = np.array(r["layers"]["held_props"])
        local = (mm["lens_center"][0] - STONE_REST[0], mm["lens_center"][1] - STONE_REST[1])
        x0 = max(0, int(round(local[0])) - 8)
        y0 = max(0, int(round(local[1])) - 8)
        crop = kp.STONE["img"].crop((x0, y0, min(kp.STONE["img"].width, x0 + 16), min(kp.STONE["img"].height, y0 + 16)))
        crop = crop.resize((crop.width * 2, crop.height * 2), Image.Resampling.NEAREST)
        ca = np.array(kp.hard_alpha(crop))
        # extract the 32x32 patch window from held_props (same paste rule as compose)
        hollow = kp.derive_hollow_magnifier()
        lc = hollow["lens_center"]
        px0 = mm["pos"][0] + int(round(lc[0])) - 16
        py0 = mm["pos"][1] + int(round(lc[1])) - 16
        window = held[py0:py0 + 32, px0:px0 + 32]
        if window.shape[:2] != (32, 32):
            worst_prov += 1
            continue
        yy, xx = np.mgrid[0:32, 0:32]
        inside = ((xx - 16) ** 2 + (yy - 16) ** 2) <= (kp.MAG["lens_radius"] - 1) ** 2
        # exclude the magnifier's own opaque pixels (ring dips inside the ideal
        # disc at hand-drawn spots) - the comparison must cover the pure glass
        harr = np.array(hollow["img"])  # local 52x36 image pasted at pos
        ry0, rx0 = py0 - mm["pos"][1], px0 - mm["pos"][0]
        ry1, rx1 = ry0 + 32, rx0 + 32
        if ry0 < 0 or rx0 < 0 or ry1 > harr.shape[0] or rx1 > harr.shape[1]:
            worst_prov += 1
            continue
        ring = harr[ry0:ry1, rx0:rx1, 3] > 0
        compare = inside & ~ring
        px_match = ((window[:, :, 0] == ca[:, :, 0]) & (window[:, :, 1] == ca[:, :, 1])
                    & (window[:, :, 2] == ca[:, :, 2]) & compare)
        if int(np.sum(px_match)) < int(np.sum(compare)) - 4:
            worst_prov += 1
    require("lens_zoom_provenance", f"{zoom_frames} zoom frames, {worst_prov} with mismatched lens content (must be 0)", worst_prov == 0)

    # 10. zoom gate: the lens shows zoomed content only over the stone
    bad_zoom = []
    for r in results:
        mm = r["meta"]["magnifier"]
        if not (mm and mm.get("lens_center")):
            continue
        over = lens_over_stone(tuple(mm["lens_center"]), STONE_REST)
        if mm["zoom"] != over:
            bad_zoom.append(r["meta"]["fid"])
    require("lens_zoom_gate", f"zoom flag matches over-stone state: {len(bad_zoom)} violation(s)", not bad_zoom)

    # 11. P08 corridor: some frame settles at the accepted lens centre
    settle = [r for r in results
              if (r["meta"].get("magnifier") or {}).get("lens_center")
              and math.dist(tuple(r["meta"]["magnifier"]["lens_center"]), (247.8, 129.2)) <= 1
              and r["meta"]["magnifier"].get("zoom")]
    ok08 = bool(settle) and all(r["meta"]["magnifier"].get("flip") for r in settle)
    require("P08_settle_exists", f"settle frames {[r['meta']['global_fid'] for r in settle]} at the accepted P08 lens centre (flipped)", ok08)

    # 12. idle handoff: F073 is byte-identical to F001, and outside the single
    # raw stone bbox F001 matches canonical idle/frames/F001.png pixel-for-pixel
    first_path = target_frames / "F001.png"
    last_path = target_frames / f"F{len(results):03d}.png"
    same_endpoints = first_path.read_bytes() == last_path.read_bytes()
    idle_f01_path = ROOT / "assets/animations/idle/frames/F001.png"
    idle_aligned = False
    if idle_f01_path.is_file():
        f01_arr = np.array(Image.open(first_path).convert("RGBA"))
        idle_arr = np.array(Image.open(idle_f01_path).convert("RGBA"))
        diff = np.any(f01_arr != idle_arr, axis=2)
        dys, dxs = np.where(diff)
        idle_aligned = (
            len(dxs) > 0
            and int(dxs.min()) >= 218
            and int(dxs.max()) <= 268
            and int(dys.min()) >= 110
            and int(dys.max()) <= 154
        )
    require(
        "idle_handoff",
        f"F{len(results):03d} == F001 bytes ({same_endpoints}); non-stone pixels match canonical idle/F001 ({idle_aligned})",
        same_endpoints and idle_aligned,
    )

    # 13. manifest structure & AnimationRegistry contract checks
    m = json.loads(manifest_path.read_text(encoding="utf-8"))
    trig = m.get("trigger") if isinstance(m.get("trigger"), dict) else {}
    ok_m = (
        m.get("schema_version") == "1.0"
        and m.get("id") == "stone_inspection"
        and m.get("playback_mode") == "one_shot"
        and m.get("on_complete") == "idle"
        and m.get("canvas_size") == [480, 280]
        and m.get("logical_size") == [480, 280]
        and m.get("anchor") == "bottom_center"
        and not isinstance(m.get("base_fps"), bool)
        and isinstance(m.get("base_fps"), int)
        and m.get("base_fps") > 0
        and trig.get("type") == "manual"
        and trig.get("hotkey") == "i"
        and trig.get("ui_visible") is True
        and isinstance(m.get("frames"), list)
        and len(m.get("frames")) > 0
    )
    require(
        "manifest_structure",
        f"schema 1.0, id=stone_inspection, one_shot, on_complete=idle, base_fps={m.get('base_fps')}, hotkey={trig.get('hotkey')!r}, frames={len(m.get('frames', [])) if isinstance(m.get('frames'), list) else 'missing'}",
        ok_m,
    )

    expected_frame_files = [f"frames/{r['meta']['global_fid']}.png" for r in results]
    actual_frame_files = [
        fr.get("file") if isinstance(fr, dict) else None
        for fr in (m.get("frames") if isinstance(m.get("frames"), list) else [])
    ]
    frames_complete_ok = (
        len(actual_frame_files) == len(results) == 73
        and actual_frame_files == expected_frame_files
    )
    require(
        "manifest_frames_complete",
        f"{len(actual_frame_files)} ordered frame entries ({actual_frame_files[0] if actual_frame_files else 'none'}..{actual_frame_files[-1] if actual_frame_files else 'none'}) match {len(results)} produced frames",
        frames_complete_ok,
    )

    reg_ok, reg_errors, total_ms = validate_manifest_for_registry(
        m, target_out, expected_files=expected_frame_files, assets_root=assets_root
    )
    expected_total_ms = sum(
        int(round(float(fr["duration_ms"])))
        for fr in (m.get("frames") if isinstance(m.get("frames"), list) else [])
        if isinstance(fr, dict) and not isinstance(fr.get("duration_ms"), bool) and isinstance(fr.get("duration_ms"), (int, float))
    )
    total_ok = reg_ok and total_ms == expected_total_ms and total_ms == len(results) * BASE_MS
    require(
        "manifest_frames_valid",
        f"all {len(results)} files resolve & exist, valid duration_ms={BASE_MS}, total_duration_ms={total_ms}ms ({total_ms / 1000:.3f}s)"
        if total_ok
        else f"errors={reg_errors}, total_ms={total_ms}, expected_total_ms={expected_total_ms}",
        total_ok,
    )

    # negative-case self-check: validator must reject missing/empty frames, missing file, invalid duration_ms
    neg_cases: list[tuple[str, dict[str, Any]]] = [
        ("missing_frames", {k: v for k, v in m.items() if k != "frames"}),
        ("empty_frames", {**m, "frames": []}),
        ("missing_file", {**m, "frames": [{"duration_ms": BASE_MS}]}),
        ("zero_duration", {**m, "frames": [{"file": "frames/F001.png", "duration_ms": 0}]}),
        ("negative_duration", {**m, "frames": [{"file": "frames/F001.png", "duration_ms": -10}]}),
        ("non_numeric_duration", {**m, "frames": [{"file": "frames/F001.png", "duration_ms": "167"}]}),
        ("bool_duration", {**m, "frames": [{"file": "frames/F001.png", "duration_ms": True}]}),
        ("missing_png_file", {**m, "frames": [{"file": "frames/F999.png", "duration_ms": BASE_MS}]}),
    ]
    neg_failed: list[str] = []
    for case_name, bad_manifest in neg_cases:
        c_ok, _c_errs, _c_ms = validate_manifest_for_registry(bad_manifest, target_out, assets_root=assets_root)
        if c_ok:
            neg_failed.append(case_name)
    require(
        "manifest_negative_cases",
        f"{len(neg_cases) - len(neg_failed)}/{len(neg_cases)} invalid manifest cases rejected"
        if not neg_failed
        else f"unexpectedly accepted: {neg_failed}",
        not neg_failed,
    )

    # 14. J3-A1 tool lifecycle: no table placement, valid states, continuity, order
    VALID_TOOL_STATES = {"stowed", "drawing", "held"}
    bad_table = [r["meta"]["global_fid"] for r in results
                 if (r["meta"].get("flashlight") or {}).get("layer") == "table"
                 or (r["meta"].get("magnifier") or {}).get("layer") == "table"]
    require("no_table_placement", f"frames with a tool on the tabletop = {bad_table or 'none'} (must be none)", not bad_table)

    bad_state = []
    for r in results:
        for tool in ("flashlight", "magnifier"):
            st = r["meta"]["tool_states"][tool]
            if st not in VALID_TOOL_STATES:
                bad_state.append((r["meta"]["global_fid"], tool, st))
    require("tool_state_valid", f"invalid tool states: {bad_state or 'none'}", not bad_state)

    fl_states = [(r["meta"]["global_fid"], r["meta"]["tool_states"]["flashlight"]) for r in results]
    mg_states = [(r["meta"]["global_fid"], r["meta"]["tool_states"]["magnifier"]) for r in results]

    def _continuity_ok(states: list[tuple[str, str]]) -> bool:
        prev = None
        for _fid, st in states:
            if prev == "held" and st == "stowed":
                return False  # must pass through drawing
            if prev == "stowed" and st == "held":
                return False
            prev = st
        return True

    require("flashlight_state_continuity", f"flashlight transitions {[(f, s) for f, s in fl_states if s != 'stowed']}", _continuity_ok(fl_states))
    require("magnifier_state_continuity", f"magnifier transitions {[(f, s) for f, s in mg_states if s != 'stowed']}", _continuity_ok(mg_states))

    # tool order: the flashlight returns to stowed BEFORE the magnifier is drawn;
    # the magnifier is held for inspection; the magnifier is stowed before the end
    fl_first_stowed_after_use = next((fid for fid, st in fl_states if st == "stowed" and fid > "F010"), None)
    mg_first_drawing = next((fid for fid, st in mg_states if st == "drawing"), None)
    mg_held_frames = [fid for fid, st in mg_states if st == "held"]
    mg_stowed_before_end = mg_states[-1][1] == "stowed"
    order_ok = (fl_first_stowed_after_use is not None and mg_first_drawing is not None
                and fl_first_stowed_after_use < mg_first_drawing
                and bool(mg_held_frames) and mg_stowed_before_end)
    require("tool_order", f"flashlight stowed at {fl_first_stowed_after_use} < magnifier drawn at {mg_first_drawing}; magnifier held {mg_held_frames}; ends stowed={mg_stowed_before_end}", order_ok)

    # tabletop absence: neither tool ever renders in the tabletop spots
    stray = []
    for r in results:
        tp = np.array(r["layers"]["table_props"])
        for spot, w, hgt in ((FLASH_TABLE, 56, 28), (MAG_TABLE, 52, 36)):
            region = tp[spot[1]:spot[1] + hgt, spot[0]:spot[0] + w, 3]
            if int((region > 0).sum()) > 0:
                stray.append((r["meta"]["global_fid"], spot))
    require("tabletop_absence", f"tabletop tool pixels found: {stray or 'none'} (must be none)", not stray)

    # magnifier visible frames keep the mirrored (handle lower-right) orientation
    mg_visible = [r for r in results if (r["meta"].get("magnifier") or {}).get("layer") in ("held", "rear", "table")]
    bad_flip = [r["meta"]["global_fid"] for r in mg_visible if r["meta"]["magnifier"].get("flip") is not True]
    require("magnifier_flip_continuity", f"{len(mg_visible)} visible magnifier frames, non-mirrored: {bad_flip or 'none'}", not bad_flip)

    # 15. generator output stays isolated from other canonical animations
    protected_dirs = [ROOT / "assets/animations/idle"] + sorted(
        (ROOT / "assets/animations").glob("stone_cutting_v3_*")
    )
    resolved_out = target_out.resolve()
    disjoint = all(
        not str(resolved_out).startswith(str(p.resolve()))
        for p in protected_dirs
        if p.exists()
    )
    require(
        "protected_baselines_isolated",
        f"output dir {target_out.name}/ is isolated from idle and {len(protected_dirs) - 1} V3 directories",
        disjoint,
    )

    return report


def alpha_of(layer: Image.Image) -> np.ndarray:
    return np.array(layer)[:, :, 3] > 0


# ---------------------------------------------------------------------------
# manifest, sheets, gif
# ---------------------------------------------------------------------------

SEGMENT_META = [
    ("A", "取出手电（未开灯）", "idle reach, hook, lift from storage (already aimed), carry up-right to aim hold"),
    ("B", "按键开灯 + 初步照射", "thumb approach/press, ignite, stable beam, skin pan, detail lock"),
    ("C", "托石 + 打灯观察", "left hand scoops the stone up, beam follows the rising stone"),
    ("D", "转石查看另一面", "genuine 30-degree-step rotation 0-180, beam re-aims each step"),
    ("E", "关灯放石 + 收手电回桌下 + 取放大镜", "second press toggles beam off, stone set down, flashlight stowed behind table, magnifier drawn"),
    ("F", "放大镜检查 + 初判 + 收放大镜回桌下", "lens pans over skin with 2x zoom, PROMISING? (6f), magnifier stowed behind table, idle"),
]


def write_manifest(results: list[dict[str, Any]], out_dir: Path | None = None) -> Path:
    target_out = out_dir or OUT_DIR
    frames_entries = [
        {
            "file": f"frames/{r['meta']['global_fid']}.png",
            "duration_ms": BASE_MS,
            "phase": r["meta"]["seg_fid"],
        }
        for r in results
    ]
    total_duration_ms = sum(fr["duration_ms"] for fr in frames_entries)
    manifest = {
        "schema_version": "1.0",
        "id": "stone_inspection",
        "display_name": "鉴石（未加工原石打灯与放大观察）",
        "description": (f"{len(results)} 帧 one_shot 鉴石动作（{BASE_FPS} fps，实测总时长 {total_duration_ms} ms / 约 {total_duration_ms / 1000:.2f} 秒）："
                        "自桌下取出未开灯手电、拇指按尾帽开关点亮、"
                        "透光像素梯形光束照射未加工原石表面、左手托起原石、30 度步进转石查看另一面、"
                        "第二按关闭光束、放回原石并将手电直接收回桌下、"
                        "再从桌下取出放大镜以 2x 局部放大查看皮壳细节、"
                        "PROMISING? 初步判断（6 帧弹跳）后将放大镜直接收回桌下并回到 idle（全程工具不放桌面）。"),
        "playback_mode": "one_shot",
        "base_fps": BASE_FPS,
        "priority": 12,
        "interruptible": False,
        "on_complete": "idle",
        "canvas_size": [480, 280],
        "logical_size": [480, 280],
        "anchor": "bottom_center",
        "trigger": {"type": "manual", "hotkey": "i", "ui_visible": True, "order": 17},
        "frames": frames_entries,
        "segments": {seg: {"frames": f"{seg}01-{seg}{sum(1 for r in results if r['meta']['seg'] == seg):02d}",
                           "label": label, "note": note}
                     for seg, label, note in SEGMENT_META},
        "fx_rules": {
            "beam": "see-through pixel trapezoid, 3 warm layers, 2px staircase edges, dithered boundary",
            "magnifier": "hollow lens + 2x NEAREST stone-skin patch, content tracks lens position",
            "toggle": "beam OFF until the first tail-button press (B02/B03), OFF again after the second press (E02/E03)",
        },
    }
    path = target_out / "manifest.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def make_contact_sheet(results: list[dict[str, Any]], preview_dir: Path | None = None) -> None:
    target_preview = preview_dir or PREVIEW_DIR
    cell_w, cell_h = 250, 170
    cols = 8
    rows = math.ceil(len(results) / cols)
    sheet = Image.new("RGBA", (cols * cell_w, 42 + rows * cell_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), f"STONE INSPECTION J3-A · {len(results)}-FRAME CONTACT SHEET (segments A-F)", fill=(245, 248, 250, 255), font=default_font())
    for i, r in enumerate(results):
        row, col = divmod(i, cols)
        x, y = col * cell_w, 42 + row * cell_h
        draw.rectangle((x + 6, y + 6, x + cell_w - 6, y + cell_h - 6), outline=(78, 90, 108, 255), width=1)
        sheet.alpha_composite(r["frame"].resize((236, 138), Image.Resampling.NEAREST), (x + 7, y + 10))
        draw.text((x + 10, y + 150), f"{r['meta']['fid']} {r['meta']['seg']}", fill=(160, 215, 190, 255), font=default_font())
    sheet.save(target_preview / "stone_inspection_j3a_contact_sheet.png")


def make_segment_breakdown(results: list[dict[str, Any]], preview_dir: Path | None = None) -> None:
    target_preview = preview_dir or PREVIEW_DIR
    row_h = 150
    sheet = Image.new("RGBA", (1060, 42 + len(SEGMENT_META) * row_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), f"STONE INSPECTION J3-A · SEGMENT BREAKDOWN ({len(results)} FRAMES)", fill=(245, 248, 250, 255), font=default_font())
    for ridx, (seg, label, note) in enumerate(SEGMENT_META):
        seg_results = [r for r in results if r["meta"]["seg"] == seg]
        y = 42 + ridx * row_h
        pick = seg_results[::max(1, len(seg_results) // 5)][:5]
        for i, r in enumerate(pick):
            x = 18 + i * 210
            sheet.alpha_composite(r["frame"].resize((200, 117), Image.Resampling.NEAREST), (x, y))
            draw.text((x, y + 120), r["meta"]["fid"], fill=(160, 215, 190, 255), font=default_font())
        draw.text((18, y + row_h - 22), f"Segment {seg}: {label} — {note}", fill=(235, 239, 245, 255), font=default_font())
    sheet.save(target_preview / "stone_inspection_j3a_segment_breakdown.png")


def make_gif(results: list[dict[str, Any]], preview_dir: Path | None = None) -> None:
    target_preview = preview_dir or PREVIEW_DIR
    frames = [r["frame"].quantize(colors=64) for r in results]
    frames[0].save(target_preview / "stone_inspection_j3a_preview.gif", save_all=True,
                   append_images=frames[1:], duration=BASE_MS, loop=0, disposal=2)


def default_font():
    from PIL import ImageFont
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def generate_production(
    out_dir: Path | None = None,
    preview_dir: Path | None = None,
    write_previews: bool = True,
) -> CheckReport:
    target_out = out_dir or OUT_DIR
    target_frames = target_out / "frames"
    target_layers = target_out / "layers"
    target_preview = preview_dir or PREVIEW_DIR

    target_frames.mkdir(parents=True, exist_ok=True)
    target_layers.mkdir(parents=True, exist_ok=True)
    if write_previews:
        target_preview.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, Any]] = []
    for gidx, spec in enumerate(FRAMES, start=1):
        art = compose_frame(spec)
        global_fid = f"F{gidx:03d}"
        kp.save_hard(art["frame"], target_frames / f"{global_fid}.png")
        lay_dir = target_layers / global_fid
        for name, layer in art["layers"].items():
            kp.save_hard(layer, lay_dir / f"{name}.png")
        art["meta"]["global_fid"] = global_fid
        art["meta"]["seg_fid"] = spec["fid"]
        results.append(art)

    manifest_path = write_manifest(results, out_dir=target_out)
    manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
    total_duration_ms = sum(int(round(float(fr["duration_ms"]))) for fr in manifest_data["frames"])
    report = run_checks(results, manifest_path, out_dir=target_out, frames_dir=target_frames)

    if write_previews:
        make_contact_sheet(results, preview_dir=target_preview)
        make_segment_breakdown(results, preview_dir=target_preview)
        make_gif(results, preview_dir=target_preview)

    (target_out / "j3a_production.json").write_text(json.dumps({
        "stage": "J3-A",
        "base_fps": BASE_FPS,
        "frame_duration_ms": BASE_MS,
        "frame_count": len(results),
        "total_duration_ms": total_duration_ms,
        "segments": {seg: {"label": label} for seg, label, _n in SEGMENT_META},
        "frames": [r["meta"] for r in results],
        "checks": report.rows,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate canonical 73-frame stone_inspection production assets.")
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR, help="Output directory for frames/, layers/, manifest.json")
    parser.add_argument("--preview-dir", type=Path, default=PREVIEW_DIR, help="Output directory for preview sheets and GIF")
    parser.add_argument("--skip-previews", action="store_true", help="Skip generating preview sheets and GIF")
    args = parser.parse_args()

    report = generate_production(
        out_dir=args.out_dir,
        preview_dir=args.preview_dir,
        write_previews=not args.skip_previews,
    )

    print(f"generated {len(FRAMES)} frames + manifest in {args.out_dir}")
    for r in report.rows:
        print(f"{r['check'].ljust(34)} {r['status']}  {r['detail']}")
    failed = report.failed
    print(f"checks: {len(report.rows) - failed}/{len(report.rows)} passed, {failed} failed")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
