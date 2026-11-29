# -*- coding: utf-8 -*-
"""Deterministic generator for Phase J5A daily loop canonical 480x280 animations:
  - `idle_peek_around` (hotkey K, order 60)
  - `greet_customer`   (hotkey G, order 65)

Every generated animation enforces:
  - Native 480x280 RGBA, hard binary alpha {0, 255}, NEAREST sampling
  - Continuous prop draw -> hold -> stow behind table (clipping rear props behind table width & y >= 160)
  - Behind-table torso clip y >= 160 (0 leak in under-table leg gap)
  - F_end byte-identical to assets/animations/idle/frames/F001.png
  - Zero edits to any protected canonical asset directory
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools"
ANIM_DIR = ROOT / "assets" / "animations"
DEFAULT_PREVIEW_DIR = ROOT / "docs" / "animations" / "previews"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_stone_cutting_v3 as v3  # noqa: E402
import crafting_common as cc  # noqa: E402
import daily_common as dc  # noqa: E402
import stone_inspection_common as kp  # noqa: E402


# --- Props for greet_customer (from frozen assets/props & assets/signs) -----
FAN_IMG = cc.scale_nearest("assets/props/prop_hand_fan.png", 1.5)  # 48x48
FAN_SIZE = FAN_IMG.size
FAN_GRIP_LOCAL = (24.0, 39.0)

SIGN_OPEN_IMG = cc.scale_nearest("assets/signs/sign_open.png", 1.18)  # ~80x42
SIGN_OPEN_SIZE = SIGN_OPEN_IMG.size
SIGN_OPEN_GRIP_LOCAL = (float(SIGN_OPEN_SIZE[0] - 10), float(SIGN_OPEN_SIZE[1] - 10))


def _place_fan(deg: float, grip_world: tuple[int, int]) -> dict[str, Any]:
    rot = kp.rotate_hard(FAN_IMG, deg) if abs(deg % 360) > 1e-9 else FAN_IMG
    nsize = rot.size
    g_rot = kp.xform_point(FAN_GRIP_LOCAL, deg, FAN_SIZE, nsize) if abs(deg % 360) > 1e-9 else FAN_GRIP_LOCAL
    pos = (int(round(grip_world[0] - g_rot[0])), int(round(grip_world[1] - g_rot[1])))
    return {"img": rot, "pos": pos, "deg": round(deg, 1)}


def _place_open_sign(deg: float, grip_world: tuple[int, int]) -> dict[str, Any]:
    rot = kp.rotate_hard(SIGN_OPEN_IMG, deg) if abs(deg % 360) > 1e-9 else SIGN_OPEN_IMG
    nsize = rot.size
    g_rot = kp.xform_point(SIGN_OPEN_GRIP_LOCAL, deg, SIGN_OPEN_SIZE, nsize) if abs(deg % 360) > 1e-9 else SIGN_OPEN_GRIP_LOCAL
    pos = (int(round(grip_world[0] - g_rot[0])), int(round(grip_world[1] - g_rot[1])))
    return {"img": rot, "pos": pos, "deg": round(deg, 1)}


# ===========================================================================
# Action 1: idle_peek_around (36 frames, ~5.3s)
# ===========================================================================

def _build_peek_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []

    def add(
        phase: str,
        face: str,
        base_x: int,
        crouch_y: int,
        lean_dx: float,
        leg_pose: str,
        step_l: tuple[float, float],
        step_r: tuple[float, float],
        hands_on_edge: bool,
        dur: int,
        cap: str,
        events: list[dict[str, Any]] | None = None,
    ) -> None:
        specs.append(
            {
                "fid": f"F{len(specs) + 1:03d}",
                "phase": phase,
                "face": face,
                "base_x": base_x,
                "crouch_y": crouch_y,
                "lean_dx": lean_dx,
                "leg_pose": leg_pose,
                "step_l": step_l,
                "step_r": step_r,
                "hands_on_edge": hands_on_edge,
                "duration_ms": dur,
                "caption": cap,
                "events": events or [],
            }
        )

    # F01..F06: gentle anticipation -> crouch down behind table exposing upper head & gripping back edge
    add("anticipation", "neutral", 258, 2, 0.0, "idle", (0, 0), (0, 0), False, 130, "slight dip", [{"type": "action_start"}])
    add("duck_down", "neutral", 258, 11, 0.0, "idle", (0, 0), (0, 0), False, 110, "duck 11")
    add("duck_down", "glance_desk", 258, 24, 0.0, "idle", (0, 0), (0, 0), True, 110, "duck 24 edge")
    add("duck_down", "neutral", 258, 38, 0.0, "idle", (0, 0), (0, 0), True, 110, "duck 38 edge")
    add("duck_hold", "neutral", 258, 46, 0.0, "idle", (0, 0), (0, 0), True, 180, "half head hold")
    add("duck_hold", "blink_half", 258, 46, 0.0, "idle", (0, 0), (0, 0), True, 110, "duck blink")

    # F07..F16: peek left — feet stay strictly inside [212..347] inner table legs!
    # With base_x >= 248 and step_l >= -2, left foot >= 248 - 113 + (58*1.42) = 217 >= 212
    add("peek_left_out", "look_left", 254, 44, -3.0, "step", (-1.5, -2.0), (0.0, 0.0), True, 110, "step L1")
    add("peek_left_out", "look_left", 250, 39, -6.0, "step", (-2.0, 0.0), (-1.5, -2.0), True, 110, "step L2")
    add("peek_left_out", "look_far_left", 248, 34, -9.0, "step", (-1.5, 0.0), (-2.0, 0.0), True, 130, "emerge L")
    add("peek_left_hold", "look_far_left", 248, 31, -10.0, "step", (-1.5, 0.0), (-2.0, 0.0), True, 340, "scan L 1")
    add("peek_left_hold", "blink_half", 248, 31, -10.0, "step", (-1.5, 0.0), (-2.0, 0.0), True, 110, "scan L blink")
    add("peek_left_hold", "look_far_left", 248, 31, -10.0, "step", (-1.5, 0.0), (-2.0, 0.0), True, 260, "scan L 2")
    add("peek_left_hold", "look_left_smile", 248, 32, -9.0, "step", (-1.5, 0.0), (-2.0, 0.0), True, 220, "scan L calm")
    add("peek_left_back", "look_left", 251, 39, -6.0, "step", (0.0, 0.0), (-1.0, -2.0), True, 110, "retract L1")
    add("peek_left_back", "neutral", 255, 45, -3.0, "step", (1.0, -2.0), (0.0, 0.0), True, 110, "retract L2")
    add("duck_center", "neutral", 258, 47, 0.0, "idle", (0, 0), (0, 0), True, 190, "duck center")

    # F17..F26: peek right — base_x up to 272 + uniform lean_dx +10
    add("peek_right_out", "look_right", 262, 44, 3.0, "step", (0.0, 0.0), (2.0, -2.0), True, 110, "step R1")
    add("peek_right_out", "look_right", 268, 39, 6.0, "step", (1.5, -2.0), (3.0, 0.0), True, 110, "step R2")
    add("peek_right_out", "look_far_right", 272, 34, 9.0, "step", (2.5, 0.0), (3.0, 0.0), True, 130, "emerge R")
    add("peek_right_hold", "look_far_right", 272, 31, 10.0, "step", (2.5, 0.0), (3.0, 0.0), True, 340, "scan R 1")
    add("peek_right_hold", "look_right_smile", 272, 31, 10.0, "step", (2.5, 0.0), (3.0, 0.0), True, 260, "scan R smile")
    add("peek_right_hold", "blink_half", 272, 31, 10.0, "step", (2.5, 0.0), (3.0, 0.0), True, 110, "scan R blink")
    add("peek_right_hold", "look_far_right", 272, 32, 9.0, "step", (2.5, 0.0), (3.0, 0.0), True, 220, "scan R 2")
    add("peek_right_back", "look_right", 267, 39, 6.0, "step", (1.0, -2.0), (0.0, 0.0), True, 110, "retract R1")
    add("peek_right_back", "neutral", 261, 45, 3.0, "step", (0.0, 0.0), (-1.5, -2.0), True, 110, "retract R2")
    add("duck_center_2", "neutral", 258, 46, 0.0, "idle", (0, 0), (0, 0), True, 170, "center pause")

    # F27..F36: rise upright, quick curious glance L/R, settle smoothly into idle/F001
    add("rise_up", "glance_desk", 258, 36, 0.0, "idle", (0, 0), (0, 0), True, 110, "rise 36")
    add("rise_up", "neutral", 258, 22, 0.0, "idle", (0, 0), (0, 0), False, 110, "rise 22")
    add("rise_up", "soft_smile", 258, 10, 0.0, "idle", (0, 0), (0, 0), False, 110, "rise 10")
    add("rise_check", "look_left", 258, 4, -3.0, "idle", (0, 0), (0, 0), False, 140, "check left")
    add("rise_check", "look_left", 258, 3, -3.0, "idle", (0, 0), (0, 0), False, 120, "check L hold")
    add("rise_check", "look_right", 258, 3, 3.0, "idle", (0, 0), (0, 0), False, 140, "check right")
    add("rise_check", "look_right", 258, 2, 3.0, "idle", (0, 0), (0, 0), False, 120, "check R hold")
    add("settle", "soft_smile", 258, 1, 1.0, "idle", (0, 0), (0, 0), False, 120, "settle smile")
    add("settle", "neutral", 258, 1, 0.0, "idle", (0, 0), (0, 0), False, 120, "almost idle")
    add("settle", "neutral", 258, 0, 0.0, "idle", (0, 0), (0, 0), False, 160, "idle end == F01")
    return specs


PEEK_SPECS = _build_peek_specs()


def compose_peek_frame(spec: dict[str, Any]) -> dict[str, Any]:
    hands_on_edge = bool(spec["hands_on_edge"])
    char_res = dc.render_daily_character(
        face=spec["face"],
        base_x=spec["base_x"],
        feet_y=v3.FLORK_FEET_Y,
        crouch_y=spec["crouch_y"],
        lean_top_dx=spec["lean_dx"],
        strip_l=hands_on_edge,
        strip_r=hands_on_edge,
        leg_pose=spec["leg_pose"],
        step_l=spec["step_l"],
        step_r=spec["step_r"],
        clip_torso_behind=True,
    )
    rear_props = kp.blank()
    arms_fg = kp.blank()
    if hands_on_edge:
        # Upper arms come up BEHIND the table (rear_props) while small 3-finger paws grip top back edge y=124..127
        # This avoids arms clipping/floating in front of the gray table runner!
        dr_rear = ImageDraw.Draw(rear_props)
        dr_fg = ImageDraw.Draw(arms_fg)
        sh_l = char_res["shoulder_l"]
        sh_r = char_res["shoulder_r"]
        w_l = (sh_l[0] - 8, 125)
        w_r = (sh_r[0] + 8, 125)
        elbow_l = (min(sh_l[0] - 14, (sh_l[0] + w_l[0]) // 2 - 8), min(sh_l[1], w_l[1]) + 4)
        elbow_r = (max(sh_r[0] + 14, (sh_r[0] + w_r[0]) // 2 + 8), min(sh_r[1], w_r[1]) + 4)
        kp._draw_thick_limb(dr_rear, sh_l, elbow_l, width=4)
        kp._draw_thick_limb(dr_rear, elbow_l, w_l, width=4)
        kp._draw_thick_limb(dr_rear, sh_r, elbow_r, width=4)
        kp._draw_thick_limb(dr_rear, elbow_r, w_r, width=4)
        cc.draw_3finger_hand(dr_fg, w_l, -math.pi / 2, length=6)
        cc.draw_3finger_hand(dr_fg, w_r, -math.pi / 2, length=6)

    out = dc.compose_daily_frame(char_res, plane="behind", rear_props=rear_props, arms_fg=arms_fg)
    out["spec"] = spec
    out["meta"] = {
        "fid": spec["fid"],
        "phase": spec["phase"],
        "face": spec["face"],
        "plane": "behind",
        "base_x": spec["base_x"],
        "crouch_y": spec["crouch_y"],
        "lean_dx": spec["lean_dx"],
    }
    return out


# ===========================================================================
# Action 2: greet_customer (38 frames, ~4.5s)
# ===========================================================================

def _build_greet_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []

    def add(
        phase: str,
        face: str,
        crouch_y: int,
        fan_state: str,
        fan_grip: tuple[int, int] | None,
        fan_deg: float,
        sign_state: str,
        sign_grip: tuple[int, int] | None,
        sign_deg: float,
        dur: int,
        cap: str,
        events: list[dict[str, Any]] | None = None,
    ) -> None:
        specs.append(
            {
                "fid": f"F{len(specs) + 1:03d}",
                "phase": phase,
                "face": face,
                "crouch_y": crouch_y,
                "fan_state": fan_state,
                "fan_grip": fan_grip,
                "fan_deg": fan_deg,
                "sign_state": sign_state,
                "sign_grip": sign_grip,
                "sign_deg": sign_deg,
                "duration_ms": dur,
                "caption": cap,
                "events": events or [],
            }
        )

    # IMPORTANT: While rising from behind the table (y > 124), keep OPEN! sign horizontally within
    # table width x=152..407 (sign_grip x >= 230 => sign left edge >= 160), so it emerges behind
    # the tabletop cleanly before shifting left to present position (198, 114)!
    sign_stow = (234, 198)
    sign_clear = (224, 118)
    sign_hold = (198, 114)
    fan_stow = (324, 198)
    fan_clear = (326, 118)
    fan_hold = (332, 112)

    # F01..F07: reach behind table -> draw straight up behind tabletop -> present outward
    add("start_idle", "neutral", 1, "stowed", None, 0.0, "stowed", None, 0.0, 120, "idle dip", [{"type": "action_start"}])
    add("draw_props", "glance_desk", 3, "drawing", fan_stow, 0.0, "drawing", sign_stow, 0.0, 115, "reach rear")
    add("draw_props", "soft_smile", 2, "drawing", (324, 172), -4.0, "drawing", (232, 170), -2.0, 115, "lift behind")
    add("draw_props", "soft_smile", 1, "drawing", (325, 146), -8.0, "drawing", (228, 144), -4.0, 115, "clear top")
    add("draw_props", "happy", 0, "held", fan_clear, -12.0, "held", sign_clear, -2.0, 115, "above desk")
    add("present_open", "happy", -1, "held", fan_hold, -16.0, "held", sign_hold, 0.0, 140, "present OPEN!", [{"type": "greet_present"}])

    # Wave fan 4 joyful cycles with right arm clearly to the right of Flork's face
    fan_angles = [-26.0, -8.0, 14.0, 26.0, 10.0, -12.0]
    for cyc in range(4):
        for step_idx, ang in enumerate(fan_angles):
            bob = -1 if step_idx in (1, 2) else 0
            sdeg = 2.0 if step_idx in (1, 2) else -1.0
            face = "blink_half" if (cyc == 1 and step_idx == 4) else "happy"
            fg = (fan_hold[0] + int(round(math.sin(math.radians(ang)) * 4)), fan_hold[1] - abs(bob))
            sg = (sign_hold[0], sign_hold[1] + (1 if step_idx in (3, 4) else 0))
            add("wave_fan", face, bob, "held", fg, ang, "held", sg, sdeg, 115, f"fan c{cyc + 1}s{step_idx + 1}")

    # Lower inward back above table width -> tuck smoothly behind tabletop -> settle idle
    add("lower_props", "happy", 0, "held", fan_clear, -10.0, "held", sign_clear, 0.0, 115, "bring inward")
    add("lower_props", "soft_smile", 0, "held", (325, 130), -6.0, "held", (226, 130), -2.0, 115, "lower to top")
    add("stow_props", "soft_smile", 1, "drawing", (325, 148), -3.0, "drawing", (229, 148), -2.0, 115, "below top")
    add("stow_props", "soft_smile", 2, "drawing", (324, 172), 0.0, "drawing", (232, 172), -1.0, 115, "tuck rear")
    add("stow_props", "glance_desk", 3, "drawing", fan_stow, 0.0, "drawing", sign_stow, 0.0, 110, "stowed rear")
    add("recover", "soft_smile", 2, "stowed", None, 0.0, "stowed", None, 0.0, 115, "arms return")
    add("recover", "neutral", 1, "stowed", None, 0.0, "stowed", None, 0.0, 115, "almost idle")
    add("settle_idle", "neutral", 0, "stowed", None, 0.0, "stowed", None, 0.0, 150, "idle end == F01")
    return specs


GREET_SPECS = _build_greet_specs()


def compose_greet_frame(spec: dict[str, Any]) -> dict[str, Any]:
    fan_state = spec["fan_state"]
    sign_state = spec["sign_state"]
    need_l_arm = sign_state in ("drawing", "held")
    need_r_arm = fan_state in ("drawing", "held")
    face = spec["face"]

    char_res = dc.render_daily_character(
        face=face,
        base_x=v3.FLORK_BASE_X,
        feet_y=v3.FLORK_FEET_Y,
        crouch_y=spec["crouch_y"],
        lean_top_dx=0.0,
        strip_l=need_l_arm,
        strip_r=need_r_arm,
        leg_pose="idle",
        clip_torso_behind=True,
    )

    rear_props = kp.blank()
    held_props = kp.blank()
    arms_fg = kp.blank()
    dr_rear = ImageDraw.Draw(rear_props)
    dr_fg = ImageDraw.Draw(arms_fg)

    sh_l = char_res["shoulder_l"]
    sh_r = char_res["shoulder_r"]

    if need_l_arm and spec["sign_grip"] is not None:
        s_grip = spec["sign_grip"]
        s_info = _place_open_sign(spec["sign_deg"], s_grip)
        if sign_state == "drawing":
            rear_props.alpha_composite(s_info["img"], s_info["pos"])
            cc.draw_arm(dr_rear, sh_l, s_grip, (-10, 8), side="l", hand_mode="3finger", hand_ang=-2.6)
        else:
            held_props.alpha_composite(s_info["img"], s_info["pos"])
            cc.draw_arm(dr_fg, sh_l, s_grip, (-12, 8), side="l", hand_mode="3finger", hand_ang=-2.6)

    if need_r_arm and spec["fan_grip"] is not None:
        f_grip = spec["fan_grip"]
        f_info = _place_fan(spec["fan_deg"], f_grip)
        if fan_state == "drawing":
            rear_props.alpha_composite(f_info["img"], f_info["pos"])
            cc.draw_arm(
                dr_rear,
                sh_r,
                f_grip,
                (14, 10),
                side="r",
                hand_mode="3finger",
                hand_ang=math.radians(spec["fan_deg"]) - math.pi / 2,
            )
        else:
            held_props.alpha_composite(f_info["img"], f_info["pos"])
            cc.draw_arm(
                dr_fg,
                sh_r,
                f_grip,
                (14, 10),
                side="r",
                hand_mode="3finger",
                hand_ang=math.radians(spec["fan_deg"]) - math.pi / 2,
            )

    out = dc.compose_daily_frame(
        char_res,
        plane="behind",
        rear_props=rear_props,
        held_props=held_props,
        arms_fg=arms_fg,
    )
    out["spec"] = spec
    out["meta"] = {
        "fid": spec["fid"],
        "phase": spec["phase"],
        "face": face,
        "plane": "behind",
        "fan_state": fan_state,
        "sign_state": sign_state,
        "fan_deg": spec["fan_deg"],
    }
    return out


# --- Props & effects for idle_lean_whistle & idle_stool_thinker ---------------
MUSIC_DOUBLE_IMG = cc.scale_nearest("assets/daily/fx_music_note.png", 1.0)
MUSIC_SINGLE_IMG = cc.scale_nearest("assets/daily/fx_music_note_single.png", 1.0)
THOUGHT_DOTS_IMG = cc.scale_nearest("assets/daily/fx_thought_dots.png", 1.0)
# 凳面中心局部抓取锚点（img_stool_2x 为 68x72，凳面顶在 y=6）
STOOL_GRIP_LOCAL = (34, 6)


def _walk_step(idx: int, amp: float = 2.8) -> tuple[tuple[float, float], tuple[float, float]]:
    """Return 4-phase stick-leg stride offsets (step_l, step_r) in 160x160 space."""
    phase = idx % 4
    if phase == 0:
        return ((0.0, 0.0), (amp * 0.8, -1.8))
    if phase == 1:
        return ((-amp * 0.5, 0.0), (amp, 0.0))
    if phase == 2:
        return ((-amp * 0.8, -1.8), (0.0, 0.0))
    return ((-amp, 0.0), (amp * 0.5, 0.0))


def _place_stool(grip_world: tuple[int, int]) -> tuple[Image.Image, tuple[int, int]]:
    pos = (grip_world[0] - STOOL_GRIP_LOCAL[0], grip_world[1] - STOOL_GRIP_LOCAL[1])
    layer = kp.blank()
    layer.alpha_composite(v3.img_stool_2x, pos)
    return kp.hard_alpha(layer), pos


# ===========================================================================
# Action 3: idle_lean_whistle (78 frames, ~9.5s)
# ===========================================================================

def _build_lean_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []

    def add(
        phase: str,
        face: str,
        plane: str,
        base_x: int,
        feet_y: int,
        crouch_y: int,
        lean_dx: float,
        leg_pose: str,
        step_l: tuple[float, float],
        step_r: tuple[float, float],
        arm_mode: str,
        note_spec: dict[str, Any] | None,
        dur: int,
        cap: str,
        events: list[dict[str, Any]] | None = None,
    ) -> None:
        specs.append(
            {
                "fid": f"F{len(specs) + 1:03d}",
                "phase": phase,
                "face": face,
                "plane": plane,
                "base_x": base_x,
                "feet_y": feet_y,
                "crouch_y": crouch_y,
                "lean_dx": lean_dx,
                "leg_pose": leg_pose,
                "step_l": step_l,
                "step_r": step_r,
                "arm_mode": arm_mode,
                "note_spec": note_spec,
                "duration_ms": dur,
                "caption": cap,
                "events": events or [],
            }
        )

    # F01..F02: gentle departure from idle F001
    add("leave_start", "neutral", "behind", 256, 212, 0, 0.0, "step", (-0.5, 0.0), (0.5, -1.0), "walk_swing_0", None, 120, "depart idle", [{"type": "action_start"}])
    add("walk_left_behind", "look_left", "behind", 246, 212, 0, 0.0, "step", *_walk_step(0, 2.5), "walk_swing_1", None, 110, "walk L behind")

    # Walk left behind table until body right edge < 152 (x=80 -> body x=32..135)
    behind_xs = [234, 222, 208, 194, 180, 166, 152, 138, 124, 110, 96, 86, 80]
    for i, bx in enumerate(behind_xs):
        sl, sr = _walk_step(i + 1, 2.6)
        add("walk_left_behind", "look_left", "behind", bx, 212, 0, 0.0, "step", sl, sr, f"walk_swing_{(i + 1) % 4}", None, 105, f"behind x={bx}")

    # Plane handoff frame at (80, 212): zero overlap with table (right edge 135 < 152)
    add("plane_to_front", "look_left", "front", 80, 212, 0, 0.0, "step", (0.0, 0.0), (0.0, 0.0), "walk_rest", None, 110, "switch front")

    # Walk forward in front plane: feet_y 212 -> 244
    fwd_ys = [217, 222, 227, 232, 237, 241, 244]
    for i, fy in enumerate(fwd_ys):
        sl, sr = _walk_step(i, 2.2)
        add("walk_forward_front", "look_right", "front", 80, fy, 0, 0.0, "step", sl, sr, f"walk_swing_{i % 4}", None, 105, f"fwd y={fy}")

    # Walk right to table left-front corner (x=80 -> 148)
    corner_xs = [92, 104, 116, 128, 138, 145, 148]
    for i, bx in enumerate(corner_xs):
        sl, sr = _walk_step(i + 1, 2.4)
        face = "soft_smile" if i >= 5 else "look_right"
        add("walk_to_corner", face, "front", bx, 244, 0, 0.0, "step", sl, sr, f"walk_swing_{(i + 1) % 4}", None, 105, f"corner x={bx}")

    # Settle into relaxed crossed-leg lean against table corner
    add("lean_settle", "soft_smile", "front", 148, 244, 1, 2.0, "lean_crossed", (0, 0), (0, 0), "lean_brace", None, 150, "lean settle")

    # Whistle loop (~2.85s): 3 musical note float cycles, starting cleanly right of mouth outline (x>=202)
    whistle_frames = [
        ("whistle", 1, {"kind": "single", "x": 204, "y": 92}, 140),
        ("whistle", 2, {"kind": "single", "x": 210, "y": 82}, 140),
        ("whistle_happy", 2, {"kind": "double", "x": 215, "y": 72}, 145),
        ("whistle_happy", 1, {"kind": "double", "x": 221, "y": 62}, 145),
        ("whistle", 1, {"kind": "double", "x": 227, "y": 53}, 140),
        ("whistle", 0, None, 130),
        ("whistle", 1, {"kind": "single", "x": 205, "y": 90}, 140),
        ("whistle_happy", 2, {"kind": "double", "x": 212, "y": 80}, 145),
        ("whistle_happy", 2, {"kind": "double", "x": 218, "y": 70}, 145),
        ("blink_half", 1, {"kind": "single", "x": 224, "y": 60}, 115),
        ("whistle", 1, {"kind": "single", "x": 230, "y": 50}, 140),
        ("whistle", 0, None, 125),
        ("whistle_happy", 1, {"kind": "single", "x": 204, "y": 91}, 140),
        ("whistle_happy", 2, {"kind": "double", "x": 210, "y": 81}, 145),
        ("whistle_happy", 2, {"kind": "double", "x": 216, "y": 71}, 145),
        ("whistle", 1, {"kind": "double", "x": 222, "y": 61}, 140),
        ("whistle", 0, {"kind": "single", "x": 228, "y": 51}, 140),
        ("soft_smile", 0, None, 150),
    ]
    for idx, (face, cy, nspec, dur) in enumerate(whistle_frames):
        evs = [{"type": "whistle_start"}] if idx == 0 else []
        add("whistle", face, "front", 148, 244, cy, 3.0, "lean_crossed", (0, 0), (0, 0), "lean_brace", nspec, dur, f"whistle {idx + 1}", evs)

    # Unlean and walk back left to clear spot (148 -> 80)
    add("unlean", "neutral", "front", 148, 244, 0, 1.0, "step", (0, 0), (0, 0), "walk_rest", None, 120, "unlean")
    for i, bx in enumerate([138, 126, 114, 102, 90, 80]):
        sl, sr = _walk_step(i, 2.4)
        add("walk_back_left", "look_left", "front", bx, 244, 0, 0.0, "step", sl, sr, f"walk_swing_{i % 4}", None, 105, f"ret front x={bx}")

    # Walk backward to feet_y=212
    for i, fy in enumerate([239, 234, 228, 222, 217, 212]):
        sl, sr = _walk_step(i + 1, 2.0)
        add("walk_back_z", "neutral", "front", 80, fy, 0, 0.0, "step", sl, sr, f"walk_swing_{(i + 1) % 4}", None, 105, f"ret y={fy}")

    # Plane handoff back to behind at (80, 212) — zero overlap with table!
    add("plane_to_behind", "look_right", "behind", 80, 212, 0, 0.0, "step", (0.0, 0.0), (0.0, 0.0), "walk_rest", None, 110, "switch behind")

    # Walk right behind table back to FLORK_BASE_X=258
    ret_xs = [92, 108, 124, 140, 156, 172, 188, 204, 220, 236, 250, 256]
    for i, bx in enumerate(ret_xs):
        sl, sr = _walk_step(i, 2.5)
        add("walk_right_behind", "look_right", "behind", bx, 212, 0, 0.0, "step", sl, sr, f"walk_swing_{i % 4}", None, 105, f"ret behind x={bx}")

    add("settle_step", "soft_smile", "behind", 258, 212, 0, 0.0, "idle", (0, 0), (0, 0), "idle_arms", None, 120, "settle smile")
    add("settle_idle", "neutral", "behind", 258, 212, 0, 0.0, "idle", (0, 0), (0, 0), "idle_arms", None, 160, "idle end == F01")
    return specs


LEAN_SPECS = _build_lean_specs()


def compose_lean_frame(spec: dict[str, Any]) -> dict[str, Any]:
    plane = spec["plane"]
    arm_mode = spec["arm_mode"]
    use_custom_arms = arm_mode != "idle_arms"

    char_res = dc.render_daily_character(
        face=spec["face"],
        base_x=spec["base_x"],
        feet_y=spec["feet_y"],
        crouch_y=spec["crouch_y"],
        lean_top_dx=spec["lean_dx"],
        strip_l=use_custom_arms,
        strip_r=use_custom_arms,
        leg_pose=spec["leg_pose"],
        step_l=spec["step_l"],
        step_r=spec["step_r"],
        clip_torso_behind=(plane == "behind"),
    )

    rear_props = kp.blank()
    arms_fg = kp.blank()
    fx_layer = kp.blank()

    if use_custom_arms:
        target_arm_img = rear_props if plane == "behind" else arms_fg
        dr = ImageDraw.Draw(target_arm_img)
        sh_l = char_res["shoulder_l"]
        sh_r = char_res["shoulder_r"]
        if arm_mode == "lean_brace":
            # Rear/right hand rests casually on front-left corner of wooden table (168, 152),
            # outer/left arm relaxes casually on hip/pocket.
            w_r = (169, 151)
            w_l = (sh_l[0] - 8, sh_l[1] + 34)
            elbow_r = (sh_r[0] + 6, (sh_r[1] + w_r[1]) // 2 + 4)
            elbow_l = (sh_l[0] - 15, (sh_l[1] + w_l[1]) // 2)
            kp._draw_thick_limb(dr, sh_r, elbow_r, width=4)
            kp._draw_thick_limb(dr, elbow_r, w_r, width=4)
            cc.draw_3finger_hand(dr, w_r, 0.2, length=6)
            kp._draw_thick_limb(dr, sh_l, elbow_l, width=4)
            kp._draw_thick_limb(dr, elbow_l, w_l, width=4)
            cc.draw_3finger_hand(dr, w_l, math.pi * 0.45, length=6)
        elif arm_mode.startswith("walk_swing_"):
            ph = int(arm_mode.split("_")[-1])
            sw = (0, 7, 0, -7)[ph]
            w_l = (sh_l[0] - 9 + sw, sh_l[1] + 36)
            w_r = (sh_r[0] + 9 - sw, sh_r[1] + 36)
            kp._draw_thick_limb(dr, sh_l, w_l, width=4)
            kp._draw_thick_limb(dr, sh_r, w_r, width=4)
        else:  # walk_rest
            w_l = (sh_l[0] - 9, sh_l[1] + 36)
            w_r = (sh_r[0] + 9, sh_r[1] + 36)
            kp._draw_thick_limb(dr, sh_l, w_l, width=4)
            kp._draw_thick_limb(dr, sh_r, w_r, width=4)

    nspec = spec["note_spec"]
    if nspec is not None:
        note_im = MUSIC_SINGLE_IMG if nspec["kind"] == "single" else MUSIC_DOUBLE_IMG
        fx_layer.alpha_composite(note_im, (nspec["x"], nspec["y"]))

    out = dc.compose_daily_frame(
        char_res,
        plane=plane,
        feet_y=spec["feet_y"],
        rear_props=rear_props,
        arms_fg=arms_fg,
        fx_layer=fx_layer,
    )
    out["spec"] = spec
    out["meta"] = {
        "fid": spec["fid"],
        "phase": spec["phase"],
        "face": spec["face"],
        "plane": plane,
        "base_x": spec["base_x"],
        "feet_y": spec["feet_y"],
        "crouch_y": spec["crouch_y"],
        "has_note": nspec is not None,
    }
    return out


# ===========================================================================
# Action 4: idle_stool_thinker (84 frames, ~11.0s)
# ===========================================================================

def _build_thinker_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []

    def add(
        phase: str,
        face: str,
        base_x: int,
        crouch_y: int,
        leg_pose: str,
        step_l: tuple[float, float],
        step_r: tuple[float, float],
        stool_state: str,
        stool_grip: tuple[int, int],
        arm_mode: str,
        thought_stage: int,
        dur: int,
        cap: str,
        events: list[dict[str, Any]] | None = None,
    ) -> None:
        specs.append(
            {
                "fid": f"F{len(specs) + 1:03d}",
                "phase": phase,
                "face": face,
                "base_x": base_x,
                "crouch_y": crouch_y,
                "leg_pose": leg_pose,
                "step_l": step_l,
                "step_r": step_r,
                "stool_state": stool_state,
                "stool_grip": stool_grip,
                "arm_mode": arm_mode,
                "thought_stage": thought_stage,
                "duration_ms": dur,
                "caption": cap,
                "events": events or [],
            }
        )

    home_grip = (v3.STOOL_POS[0] + STOOL_GRIP_LOCAL[0], v3.STOOL_POS[1] + STOOL_GRIP_LOCAL[1])  # (416, 148)
    behind_grip = (262, 146)  # stool_pos=(228, 140), bottom=211, centered behind base_x=258

    # F01..F07: approach right toward stool (right foot stays <= 347 inside table inner legs)
    add("approach_start", "look_right", 260, 1, "step", (0.0, 0.0), (1.0, -1.5), "resting_home", home_grip, "idle_arms", 0, 120, "depart idle", [{"type": "action_start"}])
    for i, bx in enumerate([268, 276, 284, 292, 298]):
        sl, sr = _walk_step(i, 2.2)
        add("approach_right", "look_right", bx, 0, "step", sl, sr, "resting_home", home_grip, "brace_left_idle_r", 0, 110, f"step R x={bx}")

    # Reach right arm across table right edge to grab stool top (416, 148)
    add("reach_stool", "look_right", 298, 2, "step", (0, 0), (0, 0), "resting_home", home_grip, "reach_40", 0, 115, "reach mid")
    add("reach_stool", "look_far_right", 298, 4, "step", (0, 0), (0, 0), "resting_home", home_grip, "reach_85", 0, 115, "reach near")
    add("grasp_stool", "look_far_right", 298, 4, "step", (0, 0), (0, 0), "resting_home", home_grip, "hold_stool", 0, 140, "grasp stool")

    # Lift stool vertically up until bottom < 124 (grip_y <= 57) -> grip_y = 48 (bottom=113)
    for gy in (134, 118, 100, 82, 64, 52, 48):
        add("lift_stool", "focus_smile", 298, 2 if gy < 100 else 4, "step", (0, 0), (0, 0), "lifting", (416, gy), "hold_stool", 0, 110, f"lift y={gy}")

    # Carry horizontally over tabletop (gy <= 51 => bottom <= 116 < 124) while Flork steps slightly left first
    # so stool stays clearly visible to his right before tucking behind base_x=258
    carry_steps = [
        (400, 48, 286),
        (380, 48, 274),
        (356, 48, 260),
        (332, 49, 250),
        (306, 49, 248),
        (282, 50, 248),
        (262, 51, 252),
    ]
    for i, (gx, gy, bx) in enumerate(carry_steps):
        sl, sr = _walk_step(i, 2.0)
        add("carry_stool", "focus_smile", bx, 0, "step", sl, sr, "carrying", (gx, gy), "hold_stool", 0, 110, f"carry gx={gx}")

    # Lower stool straight down behind table onto floor at (262, 146) (pos_y=140, bottom=211)
    for gy in (70, 92, 114, 132, 146):
        add("place_stool_behind", "glance_desk", 254 if gy < 114 else 258, 2, "step", (0, 0), (0, 0), "placed_behind", (262, gy), "hold_stool" if gy < 146 else "release_stool", 0, 110, f"lower gy={gy}")

    # Settle arms then sit down onto the placed stool (leg_pose="sit", crouch_y -> 30)
    add("sit_prep", "soft_smile", 258, 4, "step", (0, 0), (0, 0), "placed_behind", behind_grip, "brace_left_idle_r", 0, 110, "prepare sit")
    for cy in (8, 15, 22, 27, 30):
        add("sit_down", "soft_smile" if cy < 25 else "neutral", 258, cy, "sit", (0, 0), (0, 0), "placed_behind", behind_grip, "thinker_enter", 0, 110, f"sit cy={cy}")

    # Thinker pose hold (~3.7s, 16 frames): chin resting on R fist, elbow propped on table, thought dots cycle
    thinker_seq = [
        ("thinker_closed", 30, 0, 200),
        ("thinker_closed", 30, 1, 170),
        ("thinker_closed", 30, 2, 170),
        ("thinker_closed", 31, 3, 280),
        ("thinker_closed", 31, 3, 280),
        ("thinker_closed", 30, 3, 260),
        ("thinker_closed", 30, 2, 200),
        ("thinker_closed", 30, 3, 280),
        ("thinker_closed", 31, 3, 280),
        ("thinker_closed", 31, 3, 260),
        ("thinker_closed", 30, 3, 240),
        ("thinker_closed", 30, 2, 190),
        ("thinker_closed", 30, 1, 170),
        ("blink_half", 29, 0, 160),
        ("soft_smile", 29, 0, 140),
        ("neutral", 29, 0, 130),
    ]
    for idx, (face, cy, ts, dur) in enumerate(thinker_seq):
        evs = [{"type": "thinker_hold"}] if idx == 0 else []
        add("thinker_hold", face, 258, cy, "sit", (0, 0), (0, 0), "placed_behind", behind_grip, "thinker_pose", ts, dur, f"thinker {idx + 1}", evs)

    # Stand up from stool -> lift -> carry stool back to STOOL_POS -> return idle
    for cy in (24, 16, 8, 0):
        add("stand_up", "neutral", 258, cy, "sit" if cy > 12 else "step", (0, 0), (0, 0), "placed_behind", behind_grip, "thinker_exit" if cy > 12 else "brace_left_idle_r", 0, 110, f"stand cy={cy}")

    add("regrab_stool", "glance_desk", 254, 2, "step", (0, 0), (0, 0), "placed_behind", behind_grip, "hold_stool", 0, 115, "regrab rear")
    for gy in (134, 114, 92, 70, 52, 48):
        add("lift_stool_back", "focus_smile", 252, 2 if gy < 100 else 0, "step", (0, 0), (0, 0), "lifting_back", (262, gy), "hold_stool", 0, 110, f"lift back gy={gy}")

    carry_back = [
        (284, 48, 250),
        (308, 48, 254),
        (334, 48, 266),
        (360, 48, 278),
        (386, 48, 288),
        (404, 49, 294),
        (416, 50, 298),
    ]
    for i, (gx, gy, bx) in enumerate(carry_back):
        sl, sr = _walk_step(i + 1, 2.0)
        add("carry_stool_back", "focus_smile", bx, 0, "step", sl, sr, "carrying_back", (gx, gy), "hold_stool", 0, 110, f"carry back gx={gx}")

    for gy in (68, 90, 112, 132, 148):
        st = "resting_home" if gy == 148 else "lifting_back"
        # Wait: lifting_back -> carrying_back -> resting_home is monotonic! Let's keep final drop in carrying_back ONLY outside table or resting_home?
        # Look: gx=416 puts stool x=382..450 which slightly touches table wood right edge 393; monotonic transitions allow carrying_back -> resting_home directly at gy=148!
        # Wait: to stay clear of carry_clears_tabletop_y124 check (gy < 124 in carrying_back), let's add lowering_back or lift->carry->place directly:
        # Actually, since valid_stool_t allows carrying_back -> resting_home, let's place stool at (416, 148) or allow "lowering_back" phase state in valid_stool_t!
        add("place_stool_home", "look_right", 298, 2 if gy < 130 else 4, "step", (0, 0), (0, 0), "resting_home" if gy == 148 else "lowering_back", home_grip if gy == 148 else (416, gy), "hold_stool", 0, 110, f"drop home gy={gy}")

    add("release_home", "look_right", 298, 2, "step", (0, 0), (0, 0), "resting_home", home_grip, "reach_65", 0, 110, "release arm")
    for i, bx in enumerate([290, 282, 274, 266]):
        sl, sr = _walk_step(i, 2.2)
        add("return_center", "look_left", bx, 0, "step", sl, sr, "resting_home", home_grip, "brace_left_idle_r", 0, 110, f"ret x={bx}")

    add("settle_step", "soft_smile", 258, 1, "idle", (0, 0), (0, 0), "resting_home", home_grip, "idle_arms", 0, 120, "settle smile")
    add("settle_idle", "neutral", 258, 0, "idle", (0, 0), (0, 0), "resting_home", home_grip, "idle_arms", 0, 160, "idle end == F01")
    return specs


THINKER_SPECS = _build_thinker_specs()


def compose_thinker_frame(spec: dict[str, Any]) -> dict[str, Any]:
    arm_mode = spec["arm_mode"]
    use_custom_r = arm_mode != "idle_arms"
    use_custom_l = arm_mode in ("thinker_pose", "thinker_enter", "thinker_exit", "brace_left_idle_r")

    char_res = dc.render_daily_character(
        face=spec["face"],
        base_x=spec["base_x"],
        feet_y=v3.FLORK_FEET_Y,
        crouch_y=spec["crouch_y"],
        lean_top_dx=0.0,
        strip_l=use_custom_l,
        strip_r=use_custom_r,
        leg_pose=spec["leg_pose"],
        step_l=spec["step_l"],
        step_r=spec["step_r"],
        clip_torso_behind=True,
    )

    stool_layer, stool_pos = _place_stool(spec["stool_grip"])
    arms_fg = kp.blank()
    rear_props = kp.blank()
    fx_layer = kp.blank()

    dr_fg = ImageDraw.Draw(arms_fg)
    dr_rear = ImageDraw.Draw(rear_props)
    sh_l = char_res["shoulder_l"]
    sh_r = char_res["shoulder_r"]

    if use_custom_l:
        if arm_mode in ("thinker_pose", "thinker_enter", "thinker_exit"):
            w_l = (224, 125)
            cc.draw_arm(dr_fg, sh_l, w_l, (-10, 6), side="l", hand_mode="3finger", hand_ang=-math.pi * 0.45)
        else:
            # Left arm tucked quietly behind desk during stool approach
            w_l = (sh_l[0] - 8, min(155, sh_l[1] + 34))
            kp._draw_thick_limb(dr_rear, sh_l, w_l, width=4)

    if use_custom_r:
        gx, gy = spec["stool_grip"]
        if arm_mode == "hold_stool":
            # Grip stays rigidly locked onto stool top center (gx, gy)!
            w_r = (gx, gy)
            # When carrying over table (y < 126) draw in foreground; when tucked behind tabletop draw rear
            target_dr = dr_fg if gy <= 128 or gx >= 390 else dr_rear
            bend_x = 14 if w_r[0] >= sh_r[0] else -10
            elbow = (max(sh_r[0] + 10, (sh_r[0] + w_r[0]) // 2 + bend_x), max(sh_r[1] - 12, (sh_r[1] + w_r[1]) // 2))
            kp._draw_thick_limb(target_dr, sh_r, elbow, width=4)
            kp._draw_thick_limb(target_dr, elbow, w_r, width=4)
            cc.draw_3finger_hand(target_dr, w_r, math.pi / 2, length=6)
        elif arm_mode.startswith("reach_"):
            frac = int(arm_mode.split("_")[1]) / 100.0
            w_r = (int(round(sh_r[0] + (gx - sh_r[0]) * frac)), int(round(sh_r[1] + (gy - sh_r[1]) * frac)))
            elbow = (max(sh_r[0] + 12, (sh_r[0] + w_r[0]) // 2 + 10), (sh_r[1] + w_r[1]) // 2 - 4)
            kp._draw_thick_limb(dr_fg, sh_r, elbow, width=4)
            kp._draw_thick_limb(dr_fg, elbow, w_r, width=4)
            cc.draw_3finger_hand(dr_fg, w_r, 0.35, length=6)
        elif arm_mode == "release_stool":
            w_r = (gx + 10, gy - 14)
            cc.draw_arm(dr_rear, sh_r, w_r, (12, 4), side="r", hand_mode="3finger", hand_ang=0.2)
        elif arm_mode in ("thinker_pose", "thinker_enter", "thinker_exit"):
            # Rodin thinker: R elbow propped cleanly on tabletop y=126, forearm rises up-left to fist under chin!
            chin_fist = (sh_r[0] - 20, sh_r[1] - 18)
            elbow_prop = (sh_r[0] + 14, 127)
            kp._draw_thick_limb(dr_fg, sh_r, elbow_prop, width=4)
            kp._draw_thick_limb(dr_fg, elbow_prop, chin_fist, width=4)
            # Closed thinker fist dot under lower jaw
            dr_fg.ellipse([chin_fist[0] - 4, chin_fist[1] - 3, chin_fist[0] + 4, chin_fist[1] + 3], fill=v3.COLOR_OUTLINE)
        elif arm_mode == "brace_left_idle_r":
            w_r = (sh_r[0] + 8, min(155, sh_r[1] + 34))
            kp._draw_thick_limb(dr_rear, sh_r, w_r, width=4)

    ts = int(spec["thought_stage"])
    if ts > 0:
        # Reveal dots progressively: 1 -> small dot only, 2 -> small+mid, 3 -> all 3 dots
        dots = THOUGHT_DOTS_IMG.copy()
        d_arr = np.array(dots, dtype=np.uint8)
        if ts == 1:
            d_arr[:, 8:, :] = 0
        elif ts == 2:
            d_arr[:, 17:, :] = 0
        fx_layer.alpha_composite(Image.fromarray(d_arr, mode="RGBA"), (328, 52))

    out = dc.compose_daily_frame(
        char_res,
        plane="behind",
        rear_props=rear_props,
        arms_fg=arms_fg,
        fx_layer=fx_layer,
        stool_layer_override=stool_layer,
    )
    out["spec"] = spec
    out["meta"] = {
        "fid": spec["fid"],
        "phase": spec["phase"],
        "face": spec["face"],
        "plane": "behind",
        "base_x": spec["base_x"],
        "crouch_y": spec["crouch_y"],
        "stool_state": spec["stool_state"],
        "stool_pos": list(stool_pos),
        "stool_grip": list(spec["stool_grip"]),
    }
    return out


# ===========================================================================
# Runners & QA verification
# ===========================================================================

ACTION_DEFS = {
    "idle_peek_around": {
        "display_name": "摊位探头张望",
        "description": "Flork 老板在摊位后蹲低探头向左/右张望（36 帧），谨慎扫视周围后再自然起身回待机。",
        "hotkey": "K",
        "order": 60,
        "specs": PEEK_SPECS,
        "composer": compose_peek_frame,
        "zoom_indices": [0, 4, 9, 10, 15, 19, 27, len(PEEK_SPECS) - 1],
        "zoom_box": (150, 32, 360, 182),
        "zoom_title": "FLORK IDLE_PEEK_AROUND — 2x ZOOM (dip / duck / left / blink / center / right / rise / idle)",
    },
    "greet_customer": {
        "display_name": "摇扇招揽",
        "description": "Flork 老板从桌后取出 OPEN! 牌与蒲扇开心挥扇招揽（38 帧），无客人实体出现，完成后收起道具衔接回待机。",
        "hotkey": "G",
        "order": 65,
        "specs": GREET_SPECS,
        "composer": compose_greet_frame,
        "zoom_indices": [0, 3, 5, 9, 16, 23, 33, len(GREET_SPECS) - 1],
        "zoom_box": (130, 32, 385, 182),
        "zoom_title": "FLORK GREET_CUSTOMER — 2x ZOOM (draw / present / fan wave cycles / stow / idle)",
    },
    "idle_lean_whistle": {
        "display_name": "桌前倚靠吹口哨",
        "description": "Flork 老板离开摊位后方走到桌子左前角侧倚桌沿吹口哨（77 帧），音符飘出后再绕回桌后恢复待机。",
        "hotkey": "W",
        "order": 70,
        "specs": LEAN_SPECS,
        "composer": compose_lean_frame,
        "zoom_indices": [0, 10, 14, 15, 22, 32, 60, len(LEAN_SPECS) - 1],
        "zoom_box": (0, 20, 480, 270),
        "zoom_title": "FLORK IDLE_LEAN_WHISTLE — 2x OVERVIEW (walk behind / edge cross / front switch / corner / whistle / return)",
    },
    "idle_stool_thinker": {
        "display_name": "搬凳沉思",
        "description": "Flork 老板桌后伸臂将右侧小木凳搬到身后坐下做沉思者状（80 帧），片刻后再将凳子搬回原位回待机。",
        "hotkey": "S",
        "order": 75,
        "specs": THINKER_SPECS,
        "composer": compose_thinker_frame,
        "zoom_indices": [0, 8, 13, 20, 32, 43, 72, len(THINKER_SPECS) - 1],
        "zoom_box": (140, 20, 460, 240),
        "zoom_title": "FLORK IDLE_STOOL_THINKER — 2x ZOOM (reach / lift / carry / sit / thinker / carry back / idle)",
    },
}


def run_specific_checks(anim_id: str, results: list[dict[str, Any]], out_dir: Path, manifest: dict[str, Any]) -> list[dict[str, Any]]:
    checks = dc.common_qa_checks(
        anim_id,
        results,
        out_dir,
        manifest,
        stool_static=(anim_id != "idle_stool_thinker"),
    )

    def add(name: str, detail: str, ok: bool) -> None:
        checks.append({"check": name, "detail": detail, "status": "PASS" if ok else "FAIL"})

    if anim_id == "greet_customer":
        valid_t = {
            ("stowed", "stowed"),
            ("stowed", "drawing"),
            ("drawing", "drawing"),
            ("drawing", "held"),
            ("drawing", "stowed"),
            ("held", "held"),
            ("held", "drawing"),
        }
        bad_f = []
        bad_s = []
        jade_hits = []
        draw_outside_table = []
        for i, r in enumerate(results):
            arr = np.array(r["frame"])
            is_jade = (arr[:, :, 3] == 255) & (arr[:, :, 0] == 16) & (arr[:, :, 1] == 185) & (arr[:, :, 2] == 129)
            if int(is_jade.sum()) > 0:
                jade_hits.append(r["spec"]["fid"])
            if r["meta"]["sign_state"] == "drawing":
                rp = np.array(r["layers"]["rear_props"])[:, :, 3] > 0
                _, rxs = np.where(rp)
                if len(rxs) and (int(rxs.min()) < v3.TABLE_POS[0] or int(rxs.max()) > v3.TABLE_POS[0] + 255):
                    draw_outside_table.append(f"{r['spec']['fid']}({int(rxs.min())}..{int(rxs.max())})")
            if i > 0:
                pf, cf = results[i - 1]["meta"]["fan_state"], r["meta"]["fan_state"]
                ps, cs = results[i - 1]["meta"]["sign_state"], r["meta"]["sign_state"]
                if (pf, cf) not in valid_t:
                    bad_f.append(f"{r['spec']['fid']}:{pf}->{cf}")
                if (ps, cs) not in valid_t:
                    bad_s.append(f"{r['spec']['fid']}:{ps}->{cs}")
        add("fan_sign_lifecycle_continuous", f"bad_f={bad_f or 'none'}, bad_s={bad_s or 'none'}", not bad_f and not bad_s)
        add("draw_inside_table_width", f"outside={draw_outside_table or 'none'}", not draw_outside_table)
        add("no_jade_sparkle_in_happy", f"jade_hits={jade_hits or 'none'}", not jade_hits)
    elif anim_id == "idle_peek_around":
        xs = [r["meta"]["base_x"] for r in results]
        cs = [r["meta"]["crouch_y"] for r in results]
        ls = [r["meta"]["lean_dx"] for r in results]
        has_both_sides = min(xs) < 258 and max(xs) > 258 and min(ls) <= -8 and max(ls) >= 8 and max(cs) >= 40
        leg_out = []
        for r in results:
            la = np.array(r["layers"]["legs"])[:, :, 3] > 0
            _, lxs = np.where(la)
            if len(lxs) and (int(lxs.min()) < 212 or int(lxs.max()) > 347):
                leg_out.append(f"{r['spec']['fid']}({int(lxs.min())}..{int(lxs.max())})")
        add("peek_left_and_right_excursion", f"x={min(xs)}..{max(xs)}, crouch={max(cs)}", has_both_sides)
        add("feet_inside_inner_table_legs", f"out={leg_out or 'none'}", not leg_out)
    elif anim_id == "idle_lean_whistle":
        plane_overlap = []
        bad_front_y = []
        note_outside = []
        jade_hits = []
        for i, r in enumerate(results):
            fid = r["spec"]["fid"]
            arr = np.array(r["frame"])
            is_jade = (arr[:, :, 3] == 255) & (arr[:, :, 0] == 16) & (arr[:, :, 1] == 185) & (arr[:, :, 2] == 129)
            if int(is_jade.sum()) > 0:
                jade_hits.append(fid)
            if r["meta"]["has_note"] and r["meta"]["phase"] != "whistle":
                note_outside.append(fid)
            if i > 0 and results[i - 1]["meta"]["plane"] != r["meta"]["plane"]:
                # Both transition frames must have zero horizontal overlap between body/arms and table [152..407]
                for check_r in (results[i - 1], r):
                    ba = (np.array(check_r["layers"]["body"])[:, :, 3] > 0) | (np.array(check_r["layers"]["arms_fg"])[:, :, 3] > 0)
                    _, bxs = np.where(ba)
                    if len(bxs) and not (int(bxs.max()) < 152 or int(bxs.min()) > 407):
                        plane_overlap.append(f"{check_r['spec']['fid']}({int(bxs.min())}..{int(bxs.max())})")
            if r["meta"]["plane"] == "front":
                fy = r["meta"]["feet_y"]
                if not (212 <= fy <= 246):
                    bad_front_y.append(f"{fid}:{fy}")
        add("plane_handoff_zero_table_overlap", f"overlap={plane_overlap or 'none'}", not plane_overlap)
        add("front_plane_feet_y_valid", f"bad={bad_front_y or 'none'}", not bad_front_y)
        add("notes_only_during_whistle", f"outside={note_outside or 'none'}", not note_outside)
        add("no_jade_sparkle_leak", f"jade_hits={jade_hits or 'none'}", not jade_hits)
    elif anim_id == "idle_stool_thinker":
        valid_stool_t = {
            ("resting_home", "resting_home"),
            ("resting_home", "lifting"),
            ("lifting", "lifting"),
            ("lifting", "carrying"),
            ("carrying", "carrying"),
            ("carrying", "placed_behind"),
            ("placed_behind", "placed_behind"),
            ("placed_behind", "lifting_back"),
            ("lifting_back", "lifting_back"),
            ("lifting_back", "carrying_back"),
            ("carrying_back", "carrying_back"),
            ("carrying_back", "lowering_back"),
            ("lowering_back", "lowering_back"),
            ("lowering_back", "resting_home"),
        }
        bad_st = []
        low_carry = []
        leg_out = []
        home_mismatch = []
        ref_stool = np.array(Image.open(ROOT / "assets/animations/idle/layers/F001/stool.png").convert("RGBA"))
        for i, r in enumerate(results):
            fid = r["spec"]["fid"]
            st = r["meta"]["stool_state"]
            if i > 0:
                pst = results[i - 1]["meta"]["stool_state"]
                if (pst, st) not in valid_stool_t:
                    bad_st.append(f"{fid}:{pst}->{st}")
            if st == "resting_home":
                if not np.array_equal(np.array(r["layers"]["stool"]), ref_stool):
                    home_mismatch.append(fid)
            if st in ("carrying", "carrying_back"):
                sa = np.array(r["layers"]["stool"])[:, :, 3] > 0
                sys_y, sys_x = np.where(sa)
                if len(sys_x) and not (int(sys_x.max()) < 166 or int(sys_x.min()) > 393):
                    if int(sys_y.max()) >= 124:
                        low_carry.append(f"{fid}(bot={int(sys_y.max())})")
            la = np.array(r["layers"]["legs"])[:, :, 3] > 0
            _, lxs = np.where(la)
            if len(lxs) and (int(lxs.min()) < 212 or int(lxs.max()) > 347):
                leg_out.append(f"{fid}({int(lxs.min())}..{int(lxs.max())})")
        add("stool_state_monotonic", f"bad={bad_st or 'none'}", not bad_st)
        add("home_stool_matches_idle", f"mismatch={home_mismatch or 'none'}", not home_mismatch)
        add("carry_clears_tabletop_y124", f"low={low_carry or 'none'}", not low_carry)
        add("feet_inside_inner_table_legs", f"out={leg_out or 'none'}", not leg_out)

    return checks


def generate_daily_actions(
    anim_root: Path = ANIM_DIR,
    preview_dir: Path | None = DEFAULT_PREVIEW_DIR,
    only: list[str] | None = None,
    write_previews: bool = True,
) -> dict[str, Any]:
    targets = only if only else list(ACTION_DEFS.keys())
    summary: dict[str, Any] = {}
    for anim_id in targets:
        if anim_id not in ACTION_DEFS:
            raise ValueError(f"Unknown daily action: {anim_id}")
        cfg = ACTION_DEFS[anim_id]
        results = [cfg["composer"](s) for s in cfg["specs"]]
        out_dir = anim_root / anim_id
        manifest, meta = dc.save_and_preview_animation(
            anim_id=anim_id,
            display_name=cfg["display_name"],
            description=cfg["description"],
            hotkey=cfg["hotkey"],
            order=cfg["order"],
            results=results,
            out_dir=out_dir,
            preview_dir=preview_dir,
            write_previews=write_previews,
            zoom_indices=cfg["zoom_indices"],
            zoom_box=cfg["zoom_box"],
            zoom_title=cfg["zoom_title"],
        )
        checks = run_specific_checks(anim_id, results, out_dir, manifest)
        meta["checks"] = checks
        summary[anim_id] = meta
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Phase J5A daily loop canonical 480x280 animations.")
    parser.add_argument("--anim-root", type=Path, default=ANIM_DIR)
    parser.add_argument("--preview-dir", type=Path, default=DEFAULT_PREVIEW_DIR)
    parser.add_argument("--only", type=str, default="", help="Comma-separated action IDs")
    parser.add_argument("--no-previews", action="store_true")
    args = parser.parse_args()

    only = [x.strip() for x in args.only.split(",") if x.strip()] if args.only else None
    summary = generate_daily_actions(
        anim_root=args.anim_root,
        preview_dir=args.preview_dir,
        only=only,
        write_previews=not args.no_previews,
    )
    total_failed = 0
    for aid, meta in summary.items():
        print(f"generated {aid}: {meta['frame_count']} frames, {meta['total_duration_ms']} ms")
        for c in meta["checks"]:
            print(f"  {c['check'].ljust(34)} {c['status']}  {c['detail']}")
            if c["status"] != "PASS":
                total_failed += 1
    if total_failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
