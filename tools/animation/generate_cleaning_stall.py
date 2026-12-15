# -*- coding: utf-8 -*-
"""Canonical 480x280 `cleaning_stall` one-shot animation generator (Phase J2-B).

Produces the 38-frame `cleaning_stall` animation:
  - Segment A (F001-F009): Draw `prop_work_glove` from behind the table, tug cuff on,
    and ready both hands beside the scrap waste.
  - Segment B (F010-F022): Sweep `scrap_table_debris` together with `split_pair_dud_gray`,
    lift both clear of the tabletop, dump into the behind-table waste bin (`rear_props`),
    and emit settling dust.
  - Segment C (F023-F031): Wipe the grey runner cloth clean with `fx_stone_dust` puffs,
    pat the clean table twice, and finish with a clean `happy` smile (jade accent stripped).
  - Segment D (F032-F038): Stow the work glove back behind the table, blink, and settle
    to an exact byte-identical `assets/animations/idle/frames/F001.png` handoff.

Design contract:
  - Native 480x280 RGBA canvas (logical_size [480, 280], runtime sprite.scale = 1x).
  - Hard binary alpha {0, 255}, NEAREST pixel sampling, zero anti-aliased edges.
  - Strict Z-order: stool -> legs -> body (y<160) -> rear_props -> scene_table ->
    table_props -> held_props -> arms_fg -> fx.
  - Re-renders every frame from explicit pose parameters; supports `--out-dir`,
    `--preview-dir`, and `--no-previews` for isolated verification.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools"
DEFAULT_OUT_DIR = ROOT / "assets" / "animations" / "cleaning_stall"
DEFAULT_PREVIEW_DIR = ROOT / "docs" / "animations" / "previews"
BASE_FPS = 8

sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_stone_cutting_v3 as v3  # noqa: E402
import generate_idle as idle_gen  # noqa: E402
import stone_inspection_common as kp  # noqa: E402

CANVAS_W = v3.CANVAS_W
CANVAS_H = v3.CANVAS_H

GLOVE_SRC = "assets/props/prop_work_glove.png"
DUD_SRC = "assets/gems/rough_stones/split_pair_dud_gray.png"
DEBRIS_SRC = "assets/gems/rough_stones/scrap_table_debris.png"
DUST_SRC = "assets/effects/fx_stone_dust.png"

GLOVE_SCALE = 1.35
DUD_SCALE = 1.35
DEBRIS_SCALE = 1.40

DUD_REST_POS = (196, 108)
DEBRIS_REST_POS = (268, 122)
GLOVE_STOW_X = 306


def _scale_nearest(rel_path: str, scale: float) -> Image.Image:
    im = Image.open(ROOT / rel_path).convert("RGBA")
    w = int(round(im.width * scale))
    h = int(round(im.height * scale))
    return kp.hard_alpha(im.resize((w, h), Image.Resampling.NEAREST))


GLOVE_IMG = _scale_nearest(GLOVE_SRC, GLOVE_SCALE)
GLOVE_SIZE = GLOVE_IMG.size  # 38x38
GLOVE_CUFF_LOCAL = (14.0 * GLOVE_SCALE, 22.0 * GLOVE_SCALE)
GLOVE_PALM_LOCAL = (14.0 * GLOVE_SCALE, 14.0 * GLOVE_SCALE)

DUD_IMG = _scale_nearest(DUD_SRC, DUD_SCALE)       # 65x43
DEBRIS_IMG = _scale_nearest(DEBRIS_SRC, DEBRIS_SCALE)  # 50x28
DUST_1X = kp.hard_alpha(Image.open(ROOT / DUST_SRC).convert("RGBA"))
DUST_SMALL = kp.hard_alpha(DUST_1X.resize((24, 18), Image.Resampling.NEAREST))


def _opaque_bbox(im: Image.Image) -> tuple[int, int, int, int]:
    a = np.array(im)[:, :, 3] >= 128
    ys, xs = np.where(a)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


DUD_BBOX = _opaque_bbox(DUD_IMG)
DEBRIS_BBOX = _opaque_bbox(DEBRIS_IMG)


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _lerp_pt(p0: tuple[float, float], p1: tuple[float, float], t: float) -> tuple[int, int]:
    return (int(round(_lerp(p0[0], p1[0], t))), int(round(_lerp(p0[1], p1[1], t))))


def _place_glove(deg: float, cuff_world: tuple[int, int]) -> dict[str, Any]:
    """Rotate `GLOVE_IMG` by `deg` so its cuff anchor lands exactly at `cuff_world`."""
    new_size = kp.rotated_size(GLOVE_SIZE[0], GLOVE_SIZE[1], deg) if abs(deg % 360) > 1e-9 else GLOVE_SIZE
    rot = kp.rotate_hard(GLOVE_IMG, deg) if abs(deg % 360) > 1e-9 else GLOVE_IMG
    cuff_rot = kp.xform_point(GLOVE_CUFF_LOCAL, deg, GLOVE_SIZE, new_size)
    palm_rot = kp.xform_point(GLOVE_PALM_LOCAL, deg, GLOVE_SIZE, new_size)
    pos = (int(round(cuff_world[0] - cuff_rot[0])), int(round(cuff_world[1] - cuff_rot[1])))
    return {
        "img": rot,
        "pos": pos,
        "deg": round(deg, 1),
        "cuff_abs": (int(round(pos[0] + cuff_rot[0])), int(round(pos[1] + cuff_rot[1]))),
        "palm_abs": (int(round(pos[0] + palm_rot[0])), int(round(pos[1] + palm_rot[1]))),
    }


def _render_face_160(face: str) -> Image.Image:
    if face in ("neutral", "blink_half", "blink_closed", "glance_desk", "glance_soft_smile"):
        return idle_gen.render_idle_face_160(face)
    im = kp.hard_alpha(v3.render_flork_expression(face))
    if face == "happy":
        im = kp.strip_jade_accent(im)
    return im


def _render_body_and_legs(face: str, strip_l: bool, strip_r: bool, crouch_y: int = 0) -> tuple[Image.Image, Image.Image, tuple[int, int], tuple[int, int]]:
    char_160 = _render_face_160(face)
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


def _draw_3finger_hand(draw: ImageDraw.ImageDraw, wrist: tuple[int, int], angle_rad: float, length: int = 7) -> None:
    draw.ellipse([wrist[0] - 2, wrist[1] - 2, wrist[0] + 2, wrist[1] + 2], fill=v3.COLOR_OUTLINE)
    for da in (-0.42, 0.0, 0.42):
        tip_x = wrist[0] + int(round(math.cos(angle_rad + da) * length))
        tip_y = wrist[1] + int(round(math.sin(angle_rad + da) * length))
        draw.line([wrist, (tip_x, tip_y)], fill=v3.COLOR_OUTLINE, width=2)


def _draw_arm(
    draw: ImageDraw.ImageDraw,
    shoulder: tuple[int, int],
    wrist: tuple[int, int],
    bend: tuple[int, int],
    draw_fingers: bool = True,
    hand_ang: float | None = None,
    side: str = "r",
) -> None:
    elbow_x, elbow_y = v3._compute_elbow(shoulder, wrist, bend[0], bend[1])
    if side == "r":
        elbow_x = max(shoulder[0] + 16, elbow_x)
    else:
        elbow_x = min(shoulder[0] - 14, elbow_x)
    elbow = (elbow_x, elbow_y)
    kp._draw_thick_limb(draw, shoulder, elbow, width=4)
    kp._draw_thick_limb(draw, elbow, wrist, width=4)
    if draw_fingers:
        ang = math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0]) if hand_ang is None else hand_ang
        _draw_3finger_hand(draw, wrist, ang)


def _build_frame_specs() -> list[dict[str, Any]]:
    """Build deterministic 38-frame timeline for `cleaning_stall`."""
    specs: list[dict[str, Any]] = []

    def add(
        fid: str,
        duration_ms: int,
        phase: str,
        face: str,
        glove_state: str,
        waste_state: str,
        events: list[dict[str, Any]] | None = None,
        crouch_y: int = 0,
        arm_l: dict[str, Any] | None = None,
        arm_r: dict[str, Any] | None = None,
        glove_pos: tuple[int, int] | None = None,
        glove_deg: float = 0.0,
        dud_pos: tuple[int, int] | None = DUD_REST_POS,
        debris_pos: tuple[int, int] | None = DEBRIS_REST_POS,
        dust: list[tuple[tuple[int, int], bool]] | None = None,
        idle_exact: str | None = None,
        caption: str = "",
    ) -> None:
        specs.append(
            {
                "fid": fid,
                "duration_ms": duration_ms,
                "phase": phase,
                "face": face,
                "glove_state": glove_state,
                "waste_state": waste_state,
                "events": events or [],
                "crouch_y": crouch_y,
                "arm_l": arm_l,
                "arm_r": arm_r,
                "glove_pos": glove_pos,
                "glove_deg": glove_deg,
                "dud_pos": dud_pos,
                "debris_pos": debris_pos,
                "dust": dust or [],
                "idle_exact": idle_exact,
                "caption": caption,
            }
        )

    # --- Segment A: F001-F009 (Draw work glove from behind table & put it on) ---
    add(
        "F001", 180, "action_start", "glance_desk", "stowed", "on_table",
        events=[{"type": "action_start", "note": "察看桌面废石与碎渣"}],
        caption="F01 spot waste on table",
    )
    for i, gy, cy in [(2, 134, 1), (3, 120, 2), (4, 108, 1)]:
        gwrist = (318, gy)
        add(
            f"F{i:03d}", 125, "draw_glove", "neutral", "drawing", "on_table",
            crouch_y=cy,
            arm_r={"layer": "rear", "wrist": gwrist, "bend": (14, 8), "fingers": False},
            glove_pos=gwrist,
            glove_deg=0.0,
            events=[{"type": "glove_drawing"}] if i == 2 else [],
            caption=f"F{i:02d} draw glove behind table",
        )
    add(
        "F005", 130, "don_glove", "focus_smile", "held", "on_table",
        arm_r={"layer": "fg", "wrist": (308, 114), "bend": (14, 10), "fingers": False},
        glove_pos=(308, 114),
        glove_deg=12.0,
        events=[{"type": "glove_equipped"}],
        caption="F05 lift glove clear of edge",
    )
    add(
        "F006", 140, "don_glove", "focus_smile", "held", "on_table",
        arm_l={"layer": "fg", "wrist": (286, 116), "bend": (-8, 12), "fingers": True, "ang": 0.15},
        arm_r={"layer": "fg", "wrist": (298, 112), "bend": (12, 10), "fingers": False},
        glove_pos=(298, 112),
        glove_deg=18.0,
        caption="F06 left hand tugs cuff on",
    )
    add(
        "F007", 140, "don_glove", "focus_smile", "held", "on_table",
        arm_l={"layer": "fg", "wrist": (283, 120), "bend": (-8, 12), "fingers": True, "ang": 0.35},
        arm_r={"layer": "fg", "wrist": (294, 114), "bend": (12, 10), "fingers": False},
        glove_pos=(294, 114),
        glove_deg=24.0,
        caption="F07 tighten cuff fit",
    )
    add(
        "F008", 125, "reach_waste", "focus_smile", "held", "on_table",
        arm_l={"layer": "fg", "wrist": (228, 126), "bend": (-10, 12), "fingers": True, "ang": 0.7},
        arm_r={"layer": "fg", "wrist": (316, 126), "bend": (10, 12), "fingers": False},
        glove_pos=(316, 126),
        glove_deg=42.0,
        caption="F08 move gloved hand right",
    )
    add(
        "F009", 125, "reach_waste", "focus_smile", "held", "on_table",
        arm_l={"layer": "fg", "wrist": (200, 134), "bend": (-12, 12), "fingers": True, "ang": 0.2},
        arm_r={"layer": "fg", "wrist": (324, 134), "bend": (10, 12), "fingers": False},
        glove_pos=(324, 134),
        glove_deg=60.0,
        caption="F09 ready at debris edge",
    )

    # --- Segment B: F010-F022 (Contact, sweep debris into dud pile, lift & dump rear) ---
    for i, lx, rx, deg in [(10, (198, 136), (320, 138), 72.0), (11, (197, 136), (315, 138), 78.0)]:
        add(
            f"F{i:03d}", 125, "contact_waste", "focus_smile", "held", "on_table",
            arm_l={"layer": "fg", "wrist": lx, "bend": (-12, 12), "fingers": True, "ang": 0.05},
            arm_r={"layer": "fg", "wrist": rx, "bend": (10, 12), "fingers": False},
            glove_pos=rx,
            glove_deg=deg,
            events=[{"type": "contact_waste"}] if i == 11 else [],
            caption=f"F{i:02d} contact waste pile",
        )

    # F012-F016: Sweep debris smoothly left toward dud stone (x=268 -> x=228)
    for idx, fnum in enumerate(range(12, 17)):
        t = idx / 4.0
        deb_x = int(round(_lerp(DEBRIS_REST_POS[0], 228, t)))
        deb_y = int(round(_lerp(DEBRIS_REST_POS[1], 121, t)))
        dud_x = int(round(_lerp(DUD_REST_POS[0], 204, t)))
        cuff_pos = (deb_x + 47, 138)
        lx_pos = (dud_x + 2, 136)
        dust_list = []
        if fnum in (13, 14, 15):
            dust_list = [((deb_x + 24, 122 - (fnum - 13) * 3), fnum == 14)]
        add(
            f"F{fnum:03d}", 120, "sweep_waste", "focus_smile", "held", "sweeping",
            crouch_y=1,
            arm_l={"layer": "fg", "wrist": lx_pos, "bend": (-12, 12), "fingers": True, "ang": 0.05},
            arm_r={"layer": "fg", "wrist": cuff_pos, "bend": (10, 12), "fingers": False},
            glove_pos=cuff_pos,
            glove_deg=76.0,
            dud_pos=(dud_x, DUD_REST_POS[1]),
            debris_pos=(deb_x, deb_y),
            dust=dust_list,
            events=[{"type": "sweep_debris"}] if fnum == 12 else [],
            caption=f"F{fnum:02d} sweep debris left",
        )

    # F017-F019: Lift gathered waste clear of tabletop (held_props)
    lift_waypoints = [
        (17, (204, 102), (228, 115), 2, 58.0),
        (18, (203, 91), (227, 104), 1, 44.0),
        (19, (202, 81), (226, 94), 0, 32.0),
    ]
    for fnum, dpos, bpos, cy, gdeg in lift_waypoints:
        lw = (dpos[0] + 6, dpos[1] + 24)
        rw = (dpos[0] + 58, dpos[1] + 26)
        add(
            f"F{fnum:03d}", 130, "lift_waste", "focus_smile", "held", "lifting",
            crouch_y=cy,
            arm_l={"layer": "fg", "wrist": lw, "bend": (-12, 10), "fingers": True, "ang": -0.15},
            arm_r={"layer": "fg", "wrist": rw, "bend": (12, 10), "fingers": False},
            glove_pos=rw,
            glove_deg=gdeg,
            dud_pos=dpos,
            debris_pos=bpos,
            events=[{"type": "lift_waste"}] if fnum == 17 else [],
            caption=f"F{fnum:02d} lift waste clear of table",
        )

    # F020-F021: Carry behind table edge into rear waste bin (`rear_props`), F022: cleared
    dump_waypoints = [
        (20, (201, 93), (225, 106), 1, 20.0),
        (21, (201, 112), (225, 125), 2, 12.0),
    ]
    for fnum, dpos, bpos, cy, gdeg in dump_waypoints:
        lw = (dpos[0] + 8, dpos[1] + 20)
        rw = (dpos[0] + 56, dpos[1] + 20)
        add(
            f"F{fnum:03d}", 130, "dump_waste", "focus_smile", "held", "dumping_rear",
            crouch_y=cy,
            arm_l={"layer": "rear", "wrist": lw, "bend": (-10, 8), "fingers": False},
            arm_r={"layer": "rear", "wrist": rw, "bend": (10, 8), "fingers": False},
            glove_pos=rw,
            glove_deg=gdeg,
            dud_pos=dpos,
            debris_pos=bpos,
            events=[{"type": "waste_dumped_rear"}] if fnum == 21 else [],
            caption=f"F{fnum:02d} dump into rear bin",
        )
    add(
        "F022", 140, "dump_waste", "neutral", "held", "cleared",
        crouch_y=1,
        arm_r={"layer": "fg", "wrist": (232, 122), "bend": (10, 12), "fingers": False},
        glove_pos=(232, 122),
        glove_deg=24.0,
        dud_pos=None,
        debris_pos=None,
        dust=[((208, 104), True)],
        events=[{"type": "table_waste_cleared"}],
        caption="F22 waste cleared behind table",
    )

    # --- Segment C: F023-F031 (Wipe runner cloth left-to-right, pat twice, happy smile) ---
    wipe_xs = [226, 242, 258, 274, 290]
    for idx, fnum in enumerate(range(23, 28)):
        wx = wipe_xs[idx]
        tilt = -18.0 + idx * 9.0
        dust_list = []
        if fnum == 24:
            dust_list = [((wx - 24, 125), False)]
        elif fnum == 26:
            dust_list = [((wx - 24, 124), True)]
        elif fnum == 27:
            dust_list = [((wx - 24, 124), False)]
        add(
            f"F{fnum:03d}", 120, "wipe_table", "focus_smile", "held", "cleared",
            crouch_y=1,
            arm_r={"layer": "fg", "wrist": (wx, 134), "bend": (10, 12), "fingers": False},
            glove_pos=(wx, 134),
            glove_deg=tilt,
            dud_pos=None,
            debris_pos=None,
            dust=dust_list,
            events=[{"type": "wipe_cloth"}] if fnum == 23 else [],
            caption=f"F{fnum:02d} wipe runner cloth",
        )

    pat_specs = [
        (28, (262, 134), 1, "focus_smile", 130, [], "F28 pat cloth 1"),
        (29, (262, 126), 0, "happy", 120, [((254, 120), False)], "F29 lift hand & dust"),
        (30, (262, 134), 1, "happy", 130, [((268, 122), True)], "F30 pat cloth 2"),
        (31, (266, 126), 0, "happy", 240, [], "F31 satisfied clean finish"),
    ]
    for fnum, wpos, cy, face, dur, dust_list, cap in pat_specs:
        add(
            f"F{fnum:03d}", dur, "pat_clean", face, "held", "cleared",
            crouch_y=cy,
            arm_r={"layer": "fg", "wrist": wpos, "bend": (12, 12), "fingers": False},
            glove_pos=wpos,
            glove_deg=10.0,
            dud_pos=None,
            debris_pos=None,
            dust=dust_list,
            events=[{"type": "stall_clean_verified"}] if fnum == 31 else [],
            caption=cap,
        )

    # --- Segment D: F032-F038 (Stow glove behind table, blink, settle to idle F001) ---
    add(
        "F032", 125, "stow_glove", "neutral", "held", "cleared",
        arm_r={"layer": "fg", "wrist": (294, 112), "bend": (12, 10), "fingers": False},
        glove_pos=(294, 112),
        glove_deg=6.0,
        dud_pos=None,
        debris_pos=None,
        caption="F32 move glove toward stow",
    )
    add(
        "F033", 125, "stow_glove", "neutral", "held", "cleared",
        arm_r={"layer": "fg", "wrist": (314, 106), "bend": (12, 10), "fingers": False},
        glove_pos=(314, 106),
        glove_deg=0.0,
        dud_pos=None,
        debris_pos=None,
        caption="F33 align above rear edge",
    )
    add(
        "F034", 125, "stow_glove", "neutral", "drawing", "cleared",
        crouch_y=1,
        arm_r={"layer": "rear", "wrist": (318, 112), "bend": (14, 8), "fingers": False},
        glove_pos=(318, 112),
        glove_deg=0.0,
        dud_pos=None,
        debris_pos=None,
        events=[{"type": "glove_stowing"}],
        caption="F34 slip glove behind table",
    )
    add(
        "F035", 125, "stow_glove", "neutral", "drawing", "cleared",
        crouch_y=2,
        arm_r={"layer": "rear", "wrist": (318, 126), "bend": (14, 8), "fingers": False},
        glove_pos=(318, 126),
        glove_deg=0.0,
        dud_pos=None,
        debris_pos=None,
        caption="F35 tuck glove out of sight",
    )
    add(
        "F036", 140, "settle_idle", "blink_half", "stowed", "cleared",
        dud_pos=None,
        debris_pos=None,
        idle_exact="blink_half",
        events=[{"type": "glove_stowed"}],
        caption="F36 blink settle",
    )
    add(
        "F037", 180, "settle_idle", "neutral", "stowed", "cleared",
        dud_pos=None,
        debris_pos=None,
        idle_exact="neutral",
        caption="F37 rest neutral",
    )
    add(
        "F038", 240, "handoff_idle", "neutral", "stowed", "cleared",
        dud_pos=None,
        debris_pos=None,
        idle_exact="neutral",
        events=[{"type": "action_complete"}],
        caption="F38 idle handoff (== idle F01)",
    )
    return specs


FRAME_SPECS = _build_frame_specs()


def compose_cleaning_frame(spec: dict[str, Any]) -> dict[str, Any]:
    """Compose one 480x280 cleaning_stall frame and its clean source layers."""
    if spec.get("idle_exact") is not None:
        exact = idle_gen.compose_idle_frame(
            {
                "fid": spec["fid"],
                "face": spec["idle_exact"],
                "breath_dy": 0,
                "duration_ms": spec["duration_ms"],
                "phase": spec["phase"],
                "events": spec["events"],
                "caption": spec["caption"],
            }
        )
        empty = kp.blank()
        return {
            "frame": exact["frame"],
            "layers": {
                "stool": exact["layers"]["stool"],
                "legs": exact["layers"]["legs"],
                "body": exact["layers"]["body"],
                "rear_props": empty,
                "scene_table": exact["layers"]["scene_table"],
                "table_props": empty,
                "held_props": empty,
                "arms_fg": empty,
                "fx": empty,
            },
            "spec": spec,
            "meta": {
                "fid": spec["fid"],
                "phase": spec["phase"],
                "face": spec["face"],
                "glove_state": spec["glove_state"],
                "waste_state": spec["waste_state"],
                "glove_layer": "none",
                "waste_layer": "none",
            },
        }

    arm_l = spec.get("arm_l")
    arm_r = spec.get("arm_r")
    strip_l = arm_l is not None
    strip_r = arm_r is not None
    body_layer, legs_layer, shoulder_l, shoulder_r = _render_body_and_legs(
        spec["face"], strip_l=strip_l, strip_r=strip_r, crouch_y=spec.get("crouch_y", 0)
    )

    stool_layer = kp.blank()
    stool_layer.alpha_composite(v3.img_stool_2x, v3.STOOL_POS)

    scene_table_layer = kp.blank()
    scene_table_layer.alpha_composite(v3.img_table_wood_2x, v3.TABLE_POS)
    scene_table_layer.alpha_composite(v3.img_table_runner_2x, v3.TABLE_POS)
    scene_table_layer.alpha_composite(v3.img_sign, v3.SIGN_POS)

    rear_props = kp.blank()
    table_props = kp.blank()
    held_props = kp.blank()
    arms_fg = kp.blank()
    fx_layer = kp.blank()

    # Rear-layer arms (behind table when reaching into stow/waste bin)
    rear_draw = ImageDraw.Draw(rear_props)
    if arm_l and arm_l.get("layer") == "rear":
        _draw_arm(
            rear_draw, shoulder_l, arm_l["wrist"], arm_l["bend"],
            draw_fingers=arm_l.get("fingers", False), hand_ang=arm_l.get("ang"), side="l",
        )
    if arm_r and arm_r.get("layer") == "rear":
        _draw_arm(
            rear_draw, shoulder_r, arm_r["wrist"], arm_r["bend"],
            draw_fingers=arm_r.get("fingers", False), hand_ang=arm_r.get("ang"), side="r",
        )

    # Waste items (dud stone + table debris)
    w_state = spec["waste_state"]
    waste_layer_name = "none"
    dud_pos = spec.get("dud_pos")
    debris_pos = spec.get("debris_pos")
    if w_state in ("on_table", "sweeping"):
        waste_layer_name = "table"
        if dud_pos is not None:
            table_props.alpha_composite(DUD_IMG, dud_pos)
        if debris_pos is not None:
            table_props.alpha_composite(DEBRIS_IMG, debris_pos)
    elif w_state == "lifting":
        waste_layer_name = "held"
        if dud_pos is not None:
            held_props.alpha_composite(DUD_IMG, dud_pos)
        if debris_pos is not None:
            held_props.alpha_composite(DEBRIS_IMG, debris_pos)
    elif w_state == "dumping_rear":
        waste_layer_name = "rear"
        if dud_pos is not None:
            rear_props.alpha_composite(DUD_IMG, dud_pos)
        if debris_pos is not None:
            rear_props.alpha_composite(DEBRIS_IMG, debris_pos)

    # Foreground arms (drawn before held glove so glove cuff covers wrist cleanly)
    fg_draw = ImageDraw.Draw(arms_fg)
    if arm_l and arm_l.get("layer") == "fg":
        _draw_arm(
            fg_draw, shoulder_l, arm_l["wrist"], arm_l["bend"],
            draw_fingers=arm_l.get("fingers", True), hand_ang=arm_l.get("ang"), side="l",
        )
    if arm_r and arm_r.get("layer") == "fg":
        _draw_arm(
            fg_draw, shoulder_r, arm_r["wrist"], arm_r["bend"],
            draw_fingers=arm_r.get("fingers", False), hand_ang=arm_r.get("ang"), side="r",
        )

    # Work glove
    g_state = spec["glove_state"]
    glove_layer_name = "none"
    g_meta: dict[str, Any] | None = None
    if g_state == "drawing" and spec.get("glove_pos") is not None:
        glove_layer_name = "rear"
        g_placed = _place_glove(spec.get("glove_deg", 0.0), spec["glove_pos"])
        rear_props.alpha_composite(g_placed["img"], g_placed["pos"])
        g_meta = {"pos": list(g_placed["pos"]), "deg": g_placed["deg"], "cuff_abs": list(g_placed["cuff_abs"])}
    elif g_state == "held" and spec.get("glove_pos") is not None:
        g_placed = _place_glove(spec.get("glove_deg", 0.0), spec["glove_pos"])
        if arm_r and arm_r.get("layer") == "rear":
            glove_layer_name = "rear"
            rear_props.alpha_composite(g_placed["img"], g_placed["pos"])
        else:
            glove_layer_name = "fg"
            arms_fg.alpha_composite(g_placed["img"], g_placed["pos"])
        g_meta = {"pos": list(g_placed["pos"]), "deg": g_placed["deg"], "cuff_abs": list(g_placed["cuff_abs"])}

    # Dust particles (fx layer, composited behind foreground arms/gloves so cuff is never covered)
    for dpos, use_small in spec.get("dust", []):
        fx_layer.alpha_composite(DUST_SMALL if use_small else DUST_1X, dpos)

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
    frame.alpha_composite(kp.hard_alpha(fx_layer))
    frame.alpha_composite(kp.hard_alpha(arms_fg))
    frame = kp.hard_alpha(frame)

    return {
        "frame": frame,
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
        "spec": spec,
        "meta": {
            "fid": spec["fid"],
            "phase": spec["phase"],
            "face": spec["face"],
            "glove_state": g_state,
            "waste_state": w_state,
            "glove_layer": glove_layer_name,
            "waste_layer": waste_layer_name,
            "glove": g_meta,
            "dud_pos": list(dud_pos) if dud_pos is not None else None,
            "debris_pos": list(debris_pos) if debris_pos is not None else None,
        },
    }


def write_manifest(out_dir: Path, specs: list[dict[str, Any]]) -> dict[str, Any]:
    total_ms = sum(int(s["duration_ms"]) for s in specs)
    frames_entries = [
        {
            "file": f"frames/{s['fid']}.png",
            "duration_ms": int(s["duration_ms"]),
            "phase": s["phase"],
            "events": s["events"],
        }
        for s in specs
    ]
    manifest = {
        "schema_version": "1.0",
        "id": "cleaning_stall",
        "display_name": "清扫摊位",
        "description": (
            f"Flork 老板戴工作手套清扫桌面切垮废石与碎渣（{len(specs)} 帧 / {total_ms} ms）："
            "桌后取手套戴好 → 扫拢废石碎渣并倾倒入桌后废料筐 → 擦拭灰桌布拍灰微笑 → 收回手套无缝接回 idle。"
        ),
        "playback_mode": "one_shot",
        "base_fps": BASE_FPS,
        "priority": 10,
        "interruptible": False,
        "on_complete": "idle",
        "canvas_size": [CANVAS_W, CANVAS_H],
        "logical_size": [CANVAS_W, CANVAS_H],
        "anchor": "bottom_center",
        "trigger": {
            "type": "manual",
            "hotkey": "X",
            "ui_visible": True,
            "order": 30,
        },
        "frames": frames_entries,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def _load_font(size: int) -> ImageFont.ImageFont:
    for candidate in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\segoeui.ttf"):
        if Path(candidate).is_file():
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                pass
    return ImageFont.load_default()


def generate_previews(results: list[dict[str, Any]], out_dir: Path, preview_dir: Path) -> None:
    preview_dir.mkdir(parents=True, exist_ok=True)
    font_title = _load_font(16)
    font_sub = _load_font(11)

    durations = [int(r["spec"]["duration_ms"]) for r in results]
    gif_frames = []
    for r in results:
        bg = Image.new("RGBA", (CANVAS_W, CANVAS_H), (241, 245, 249, 255))
        bg.alpha_composite(r["frame"])
        gif_frames.append(bg.convert("RGB").quantize(colors=96, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE))
    for gif_path in (out_dir / "cleaning_stall_preview.gif", preview_dir / "cleaning_stall_preview.gif"):
        gif_frames[0].save(
            gif_path,
            save_all=True,
            append_images=gif_frames[1:],
            duration=durations,
            loop=0,
            disposal=2,
        )

    # 1x Contact sheet (5 cols x 8 rows)
    cols = 5
    rows = math.ceil(len(results) / cols)
    pad = 14
    label_h = 24
    header_h = 46
    w1 = pad + cols * (CANVAS_W + pad)
    h1 = header_h + rows * (CANVAS_H + label_h + pad) + pad
    sheet_1x = Image.new("RGBA", (w1, h1), (24, 28, 36, 255))
    dr1 = ImageDraw.Draw(sheet_1x)
    total_ms = sum(durations)
    dr1.text(
        (pad, 13),
        f"FLORK CLEANING_STALL — 1x NATIVE 480x280 CONTACT SHEET ({len(results)} frames / {total_ms} ms)",
        fill=(248, 250, 252, 255),
        font=font_title,
    )
    for idx, r in enumerate(results):
        row, col = divmod(idx, cols)
        x = pad + col * (CANVAS_W + pad)
        y = header_h + row * (CANVAS_H + label_h + pad)
        dr1.rectangle([x, y, x + CANVAS_W, y + CANVAS_H], fill=(241, 245, 249, 255), outline=(71, 85, 105, 255), width=1)
        sheet_1x.alpha_composite(r["frame"], (x, y))
        s = r["spec"]
        dr1.text(
            (x + 4, y + CANVAS_H + 4),
            f"{s['fid']} ({s['duration_ms']}ms)  {s['caption']}",
            fill=(203, 213, 225, 255),
            font=font_sub,
        )
    sheet_1x.save(preview_dir / "cleaning_stall_contact_sheet_1x.png")

    # 2x NEAREST zoomed comparison of 8 key frames
    key_indices = [2, 5, 10, 13, 18, 25, 30, 37]  # F03, F06, F11, F14, F19, F26, F31, F38
    crop_box = (160, 34, 370, 184)  # 210x150 -> 420x300 at 2x
    cw, ch = (crop_box[2] - crop_box[0]) * 2, (crop_box[3] - crop_box[1]) * 2
    z_cols, z_rows = 4, 2
    zw = pad + z_cols * (cw + pad)
    zh = header_h + z_rows * (ch + label_h + pad) + pad
    sheet_2x = Image.new("RGBA", (zw, zh), (24, 28, 36, 255))
    dr2 = ImageDraw.Draw(sheet_2x)
    dr2.text(
        (pad, 13),
        "FLORK CLEANING_STALL — 2x NEAREST ZOOM (draw / don / contact / sweep / lift / wipe / happy / idle)",
        fill=(248, 250, 252, 255),
        font=font_title,
    )
    for slot, ridx in enumerate(key_indices):
        r = results[ridx]
        s = r["spec"]
        row, col = divmod(slot, z_cols)
        x = pad + col * (cw + pad)
        y = header_h + row * (ch + label_h + pad)
        dr2.rectangle([x, y, x + cw, y + ch], fill=(241, 245, 249, 255), outline=(71, 85, 105, 255), width=1)
        patch = r["frame"].crop(crop_box).resize((cw, ch), Image.Resampling.NEAREST)
        sheet_2x.alpha_composite(patch, (x, y))
        dr2.text(
            (x + 4, y + ch + 4),
            f"{s['fid']} [{s['glove_state']}/{s['waste_state']}] {s['face']}",
            fill=(203, 213, 225, 255),
            font=font_sub,
        )
    sheet_2x.save(preview_dir / "cleaning_stall_zoom_2x.png")


def run_checks(results: list[dict[str, Any]], out_dir: Path, manifest: dict[str, Any]) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []

    def add(name: str, detail: str, ok: bool) -> None:
        checks.append({"check": name, "detail": detail, "status": "PASS" if ok else "FAIL"})

    # 1. Hard alpha {0, 255} & 480x280 on all frames
    bad_alpha = []
    for r in results:
        p = out_dir / "frames" / f"{r['spec']['fid']}.png"
        arr = np.array(Image.open(p).convert("RGBA"))
        if arr.shape[:2] != (CANVAS_H, CANVAS_W) or not set(np.unique(arr[:, :, 3]).tolist()).issubset({0, 255}):
            bad_alpha.append(r["spec"]["fid"])
    add("hard_alpha_480x280", f"{len(results)} frames 480x280, bad={bad_alpha or 'none'}", not bad_alpha)

    # 2. Static scene (table/runner/sign, stool) & under-table legs 0px drift; torso clipped y>=160
    ref_table = np.array(results[0]["layers"]["scene_table"])
    ref_stool = np.array(results[0]["layers"]["stool"])
    ref_legs = np.array(results[0]["layers"]["legs"])
    drift = []
    leaks = []
    for r in results:
        if (
            not np.array_equal(np.array(r["layers"]["scene_table"]), ref_table)
            or not np.array_equal(np.array(r["layers"]["stool"]), ref_stool)
            or not np.array_equal(np.array(r["layers"]["legs"]), ref_legs)
        ):
            drift.append(r["spec"]["fid"])
        if int((np.array(r["layers"]["body"])[v3.TORSO_CLIP_Y:, :, 3] > 0).sum()) > 0:
            leaks.append(r["spec"]["fid"])
    add("static_scene_and_feet_zero_drift", f"drift={drift or 'none'}", not drift)
    add("torso_under_table_clean", f"torso pixels y>={v3.TORSO_CLIP_Y}: {leaks or 'none'}", not leaks)

    # 3. No jade sparkle accent anywhere in cleaning_stall
    jade_hits = []
    for r in results:
        arr = np.array(r["frame"])
        is_jade = (arr[:, :, 3] == 255) & (arr[:, :, 0] == 16) & (arr[:, :, 1] == 185) & (arr[:, :, 2] == 129)
        if int(is_jade.sum()) > 0:
            jade_hits.append(r["spec"]["fid"])
    add("no_jade_sparkle_leak", f"jade hits={jade_hits or 'none'}", not jade_hits)

    # 4. Glove lifecycle continuity: stowed -> drawing -> held -> drawing -> stowed
    valid_glove_transitions = {
        ("stowed", "stowed"),
        ("stowed", "drawing"),
        ("drawing", "drawing"),
        ("drawing", "held"),
        ("drawing", "stowed"),
        ("held", "held"),
        ("held", "drawing"),
    }
    bad_g_trans = []
    table_gloves = []
    for i, r in enumerate(results):
        gs = r["meta"]["glove_state"]
        if r["meta"]["glove_layer"] == "table":
            table_gloves.append(r["spec"]["fid"])
        if i > 0:
            prev_gs = results[i - 1]["meta"]["glove_state"]
            if (prev_gs, gs) not in valid_glove_transitions:
                bad_g_trans.append(f"{results[i-1]['spec']['fid']}->{r['spec']['fid']}:{prev_gs}->{gs}")
    g_ok = (
        results[0]["meta"]["glove_state"] == "stowed"
        and results[-1]["meta"]["glove_state"] == "stowed"
        and not bad_g_trans
        and not table_gloves
    )
    add("glove_lifecycle_continuity", f"bad_trans={bad_g_trans or 'none'}, table={table_gloves or 'none'}", g_ok)

    # 5. Waste lifecycle continuity: on_table -> sweeping -> lifting -> dumping_rear -> cleared
    valid_waste_transitions = {
        ("on_table", "on_table"),
        ("on_table", "sweeping"),
        ("sweeping", "sweeping"),
        ("sweeping", "lifting"),
        ("lifting", "lifting"),
        ("lifting", "dumping_rear"),
        ("dumping_rear", "dumping_rear"),
        ("dumping_rear", "cleared"),
        ("cleared", "cleared"),
    }
    bad_w_trans = []
    table_waste_after_clear = []
    for i, r in enumerate(results):
        ws = r["meta"]["waste_state"]
        if ws == "cleared" and int((np.array(r["layers"]["table_props"])[:, :, 3] > 0).sum()) > 0:
            table_waste_after_clear.append(r["spec"]["fid"])
        if i > 0:
            prev_ws = results[i - 1]["meta"]["waste_state"]
            if (prev_ws, ws) not in valid_waste_transitions:
                bad_w_trans.append(f"{results[i-1]['spec']['fid']}->{r['spec']['fid']}:{prev_ws}->{ws}")
    w_ok = (
        results[0]["meta"]["waste_state"] == "on_table"
        and results[-1]["meta"]["waste_state"] == "cleared"
        and not bad_w_trans
        and not table_waste_after_clear
    )
    add("waste_lifecycle_continuity", f"bad_trans={bad_w_trans or 'none'}, cleared_leftover={table_waste_after_clear or 'none'}", w_ok)

    # 6. Exact byte-identical handoff to canonical idle F001
    idle_f01 = (ROOT / "assets/animations/idle/frames/F001.png").read_bytes()
    end_bytes = (out_dir / "frames" / f"{results[-1]['spec']['fid']}.png").read_bytes()
    add("idle_handoff_byte_identical", f"{results[-1]['spec']['fid']} == idle/F001.png bytes", end_bytes == idle_f01)

    # 7. Manifest contract
    frames = manifest.get("frames", [])
    m_ok = (
        manifest.get("id") == "cleaning_stall"
        and manifest.get("playback_mode") == "one_shot"
        and manifest.get("on_complete") == "idle"
        and manifest.get("canvas_size") == [CANVAS_W, CANVAS_H]
        and manifest.get("logical_size") == [CANVAS_W, CANVAS_H]
        and manifest.get("anchor") == "bottom_center"
        and len(frames) == len(results)
        and all((out_dir / fr["file"]).is_file() and int(fr["duration_ms"]) > 0 for fr in frames)
    )
    add("manifest_registry_contract", f"{len(frames)} frames, total={sum(int(fr['duration_ms']) for fr in frames)}ms", m_ok)

    return checks


def generate_cleaning_stall(
    out_dir: Path = DEFAULT_OUT_DIR,
    preview_dir: Path | None = DEFAULT_PREVIEW_DIR,
    write_previews: bool = True,
) -> dict[str, Any]:
    frames_dir = out_dir / "frames"
    layers_dir = out_dir / "layers"
    frames_dir.mkdir(parents=True, exist_ok=True)
    layers_dir.mkdir(parents=True, exist_ok=True)
    (layers_dir / ".gdignore").write_text("", encoding="utf-8")

    expected_pngs = {f"{s['fid']}.png" for s in FRAME_SPECS}
    for old_png in frames_dir.glob("F*.png"):
        if old_png.name not in expected_pngs:
            old_png.unlink()

    results: list[dict[str, Any]] = []
    for spec in FRAME_SPECS:
        art = compose_cleaning_frame(spec)
        fid = spec["fid"]
        art["frame"].save(frames_dir / f"{fid}.png")
        f_layer_dir = layers_dir / fid
        f_layer_dir.mkdir(parents=True, exist_ok=True)
        for lname, limg in art["layers"].items():
            limg.save(f_layer_dir / f"{lname}.png")
        results.append(art)

    manifest = write_manifest(out_dir, FRAME_SPECS)
    if write_previews and preview_dir is not None:
        generate_previews(results, out_dir, preview_dir)

    checks = run_checks(results, out_dir, manifest)
    meta = {
        "id": "cleaning_stall",
        "canvas_size": [CANVAS_W, CANVAS_H],
        "base_fps": BASE_FPS,
        "frame_count": len(results),
        "total_duration_ms": sum(int(s["duration_ms"]) for s in FRAME_SPECS),
        "frame_hashes": {
            s["fid"]: hashlib.sha256((frames_dir / f"{s['fid']}.png").read_bytes()).hexdigest()
            for s in FRAME_SPECS
        },
        "frames": [r["meta"] for r in results],
        "checks": checks,
    }
    (out_dir / "cleaning_stall_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate canonical 480x280 Flork cleaning_stall animation.")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Output directory for cleaning_stall assets")
    parser.add_argument("--preview-dir", type=Path, default=DEFAULT_PREVIEW_DIR, help="Output directory for preview artifacts")
    parser.add_argument("--no-previews", action="store_true", help="Skip generating GIF/contact sheets")
    args = parser.parse_args()

    meta = generate_cleaning_stall(args.out_dir, args.preview_dir, write_previews=not args.no_previews)
    print(f"generated cleaning_stall: {meta['frame_count']} frames, {meta['total_duration_ms']} ms -> {args.out_dir}")
    failed = 0
    for c in meta["checks"]:
        print(f"  {c['check'].ljust(34)} {c['status']}  {c['detail']}")
        if c["status"] != "PASS":
            failed += 1
    print(f"checks: {len(meta['checks']) - failed}/{len(meta['checks'])} passed, {failed} failed")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
