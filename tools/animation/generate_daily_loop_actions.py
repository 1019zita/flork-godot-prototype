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
}


def run_specific_checks(anim_id: str, results: list[dict[str, Any]], out_dir: Path, manifest: dict[str, Any]) -> list[dict[str, Any]]:
    checks = dc.common_qa_checks(anim_id, results, out_dir, manifest, stool_static=True)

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
