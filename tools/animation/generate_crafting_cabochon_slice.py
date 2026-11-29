# -*- coding: utf-8 -*-
"""Stage 2 (Phase J2-B) cabochon vertical-slice animation generator.

Generates 4 independent canonical 480x280 animation directories under `assets/animations/`:
  1. `craft_decrust_trim`     (30 frames, one_shot -> idle)
  2. `jade_polishing`         (34 frames, one_shot -> idle)
  3. `craft_product_showcase` (18 frames, one_shot -> craft_workbench_return, dynamic `overlay_gem` event)
  4. `craft_workbench_return` (12 frames, one_shot -> idle)

Every action enforces:
  - Native 480x280 RGBA, hard binary alpha {0, 255}, NEAREST pixel sampling.
  - Zero drift on static scene (sign, stool, under-table feet) and clean torso clip y>=160.
  - Exact byte-identical handoff to `assets/animations/idle/frames/F001.png` on return endpoints.
  - Isolated `--out-root` and `--preview-dir` support for deterministic regeneration tests.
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
DEFAULT_OUT_ROOT = ROOT / "assets" / "animations"
DEFAULT_PREVIEW_DIR = ROOT / "docs" / "animations" / "previews"
BASE_FPS = 8

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crafting_common as cc  # noqa: E402
import generate_idle as idle_gen  # noqa: E402
import stone_inspection_common as kp  # noqa: E402


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _exact_idle_result(spec: dict[str, Any], face: str) -> dict[str, Any]:
    exact = idle_gen.compose_idle_frame(
        {
            "fid": spec["fid"],
            "face": face,
            "breath_dy": 0,
            "duration_ms": spec["duration_ms"],
            "phase": spec["phase"],
            "events": spec["events"],
            "caption": spec.get("caption", ""),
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
    }


def _draw_hands(
    rear_props: Image.Image,
    arms_fg: Image.Image,
    shoulder_l: tuple[int, int],
    shoulder_r: tuple[int, int],
    arm_l: dict[str, Any] | None,
    arm_r: dict[str, Any] | None,
) -> None:
    rdraw = ImageDraw.Draw(rear_props)
    fdraw = ImageDraw.Draw(arms_fg)
    if arm_l:
        target = rdraw if arm_l.get("layer") == "rear" else fdraw
        cc.draw_arm(
            target, shoulder_l, arm_l["wrist"], arm_l["bend"], "l",
            hand_mode=arm_l.get("mode", "3finger"), hand_ang=arm_l.get("ang"),
        )
    if arm_r:
        target = rdraw if arm_r.get("layer") == "rear" else fdraw
        cc.draw_arm(
            target, shoulder_r, arm_r["wrist"], arm_r["bend"], "r",
            hand_mode=arm_r.get("mode", "3finger"), hand_ang=arm_r.get("ang"),
        )


def _save_animation_dir(
    out_dir: Path,
    manifest: dict[str, Any],
    results: list[dict[str, Any]],
) -> dict[str, Any]:
    frames_dir = out_dir / "frames"
    layers_dir = out_dir / "layers"
    frames_dir.mkdir(parents=True, exist_ok=True)
    layers_dir.mkdir(parents=True, exist_ok=True)
    (layers_dir / ".gdignore").write_text("", encoding="utf-8")

    expected = {f"{r['spec']['fid']}.png" for r in results}
    for old in frames_dir.glob("F*.png"):
        if old.name not in expected:
            old.unlink()

    hashes: dict[str, str] = {}
    for r in results:
        fid = r["spec"]["fid"]
        fpath = frames_dir / f"{fid}.png"
        r["frame"].save(fpath)
        hashes[fid] = hashlib.sha256(fpath.read_bytes()).hexdigest()
        f_ldir = layers_dir / fid
        f_ldir.mkdir(parents=True, exist_ok=True)
        for lname, limg in r["layers"].items():
            limg.save(f_ldir / f"{lname}.png")

    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "id": manifest["id"],
        "frame_count": len(results),
        "total_duration_ms": sum(int(r["spec"]["duration_ms"]) for r in results),
        "frame_hashes": hashes,
    }


# =============================================================================
# 1. craft_decrust_trim (30 frames)
# =============================================================================

def build_craft_decrust_trim(out_dir: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    stone_rest_half = cc.align_bottom_center(cc.MAT_DECRUST_HALF, 234, 144)
    stone_rest_ingot = cc.align_bottom_center(cc.MAT_EMERALD_INGOT, 234, 144)
    chips_pos = (254, 121)

    specs: list[dict[str, Any]] = []
    # F001: rest idle
    specs.append({"fid": "F001", "duration_ms": 180, "phase": "action_start", "face": "neutral", "idle_exact": "neutral", "events": [{"type": "action_start"}], "caption": "F01 rest"})
    # F002-F004: left hand draws half-decrusted stone from rear
    for fid, sy, layer, cy in [("F002", 122, "rear", 1), ("F003", 104, "rear", 2), ("F004", 88, "held", 1)]:
        specs.append({
            "fid": fid, "duration_ms": 125, "phase": "draw_material", "face": "neutral", "crouch_y": cy,
            "stone": (cc.MAT_DECRUST_HALF, (stone_rest_half[0], sy), layer),
            "arm_l": {"layer": layer, "wrist": (stone_rest_half[0] + 8, sy + 24), "bend": (-10, 10), "mode": "grip", "ang": 0.2},
            "events": [], "caption": f"{fid} draw decrust half",
        })
    # F005: place stone on table & right hand draws decrust tool from rear
    specs.append({
        "fid": "F005", "duration_ms": 130, "phase": "draw_tool", "face": "focus_smile", "crouch_y": 1,
        "stone": (cc.MAT_DECRUST_HALF, stone_rest_half, "table"),
        "tool": ("rear", (312, 124), 5.0),
        "arm_l": {"layer": "fg", "wrist": (stone_rest_half[0] + 6, 128), "bend": (-10, 12), "mode": "grip", "ang": 0.1},
        "arm_r": {"layer": "rear", "wrist": (312, 124), "bend": (14, 10), "mode": "grip", "ang": 2.4},
        "events": [{"type": "material_placed"}], "caption": "F05 place stone & draw pen",
    })
    specs.append({
        "fid": "F006", "duration_ms": 125, "phase": "draw_tool", "face": "focus_smile", "crouch_y": 0,
        "stone": (cc.MAT_DECRUST_HALF, stone_rest_half, "table"),
        "tool": ("held", (298, 108), 18.0),
        "arm_l": {"layer": "fg", "wrist": (stone_rest_half[0] + 6, 128), "bend": (-10, 12), "mode": "grip", "ang": 0.1},
        "arm_r": {"layer": "fg", "wrist": (298, 108), "bend": (14, 10), "mode": "grip", "ang": 2.6},
        "events": [{"type": "tool_ready"}], "caption": "F06 lift decrust pen",
    })

    # F007-F016: grind outer crust (alternating back-and-forth strokes + crust chips + stone dust)
    for idx, fnum in enumerate(range(7, 17)):
        osc = (idx % 3) - 1
        grip_pt = (284 + osc * 3, 118 + (idx % 2) * 2)
        deg = 22.0 + osc * 4.0
        dust = [((246 + osc * 2, 110 - (idx % 2) * 3), idx % 2 == 1)] if fnum >= 9 else []
        specs.append({
            "fid": f"F{fnum:03d}", "duration_ms": 115, "phase": "decrust_grind", "face": "focus_smile", "crouch_y": idx % 2,
            "stone": (cc.MAT_DECRUST_HALF, stone_rest_half, "table"),
            "chips": chips_pos if fnum >= 13 else None,
            "tool": ("held", grip_pt, deg),
            "arm_l": {"layer": "fg", "wrist": (stone_rest_half[0] + 5, 128), "bend": (-10, 12), "mode": "grip", "ang": 0.1},
            "arm_r": {"layer": "fg", "wrist": grip_pt, "bend": (14, 10), "mode": "grip", "ang": 2.75},
            "dust": dust,
            "events": [{"type": "decrust_contact"}] if fnum == 8 else [],
            "caption": f"F{fnum:02d} grind outer crust",
        })

    # F017-F020: stone transitions seamlessly to clean vivid emerald ingot
    for idx, fnum in enumerate(range(17, 21)):
        face = "focus_smile" if fnum == 17 else "happy"
        dust = [((244, 108 - idx * 2), True)] if fnum <= 18 else []
        sparkle = [(stone_rest_ingot[0] - 4, stone_rest_ingot[1] - 4)] if fnum >= 19 else []
        grip_pt = (288 + idx * 3, 114 - idx * 2)
        specs.append({
            "fid": f"F{fnum:03d}", "duration_ms": 150 if fnum < 20 else 220, "phase": "decrust_reveal", "face": face, "crouch_y": 0,
            "stone": (cc.MAT_EMERALD_INGOT, stone_rest_ingot, "table"),
            "chips": chips_pos,
            "tool": ("held", grip_pt, 16.0 - idx * 3.0),
            "arm_l": {"layer": "fg", "wrist": (stone_rest_ingot[0] + 4, 128), "bend": (-10, 12), "mode": "grip", "ang": 0.1},
            "arm_r": {"layer": "fg", "wrist": grip_pt, "bend": (14, 10), "mode": "grip", "ang": 2.7},
            "dust": dust, "sparkle": sparkle,
            "events": [{"type": "decrust_complete"}] if fnum == 17 else [],
            "caption": f"F{fnum:02d} vivid emerald revealed",
        })

    # F021-F022: stow decrust tool behind table
    for fid, gy in [("F021", 112), ("F022", 128)]:
        specs.append({
            "fid": fid, "duration_ms": 125, "phase": "stow_tool", "face": "neutral", "crouch_y": 1,
            "stone": (cc.MAT_EMERALD_INGOT, stone_rest_ingot, "table"),
            "chips": chips_pos,
            "tool": ("rear", (312, gy), 0.0),
            "arm_r": {"layer": "rear", "wrist": (312, gy), "bend": (14, 10), "mode": "grip", "ang": 2.4},
            "events": [], "caption": f"{fid} stow decrust pen",
        })

    # F023-F024: clear crust chips into rear bin
    for fid, cy, layer in [("F023", 104, "held"), ("F024", 124, "rear")]:
        specs.append({
            "fid": fid, "duration_ms": 125, "phase": "clear_chips", "face": "neutral", "crouch_y": 1,
            "stone": (cc.MAT_EMERALD_INGOT, stone_rest_ingot, "table"),
            "chips_custom": (layer, (254, cy)),
            "arm_r": {"layer": layer, "wrist": (272, cy + 12), "bend": (12, 10), "mode": "grip", "ang": 2.6},
            "events": [], "caption": f"{fid} clear crust chips",
        })

    # F025-F026: store vivid emerald ingot behind table into inventory
    for fid, sy, layer in [("F025", 94, "held"), ("F026", 122, "rear")]:
        specs.append({
            "fid": fid, "duration_ms": 130, "phase": "store_ingot", "face": "neutral", "crouch_y": 1,
            "stone": (cc.MAT_EMERALD_INGOT, (stone_rest_ingot[0], sy), layer),
            "arm_l": {"layer": layer, "wrist": (stone_rest_ingot[0] + 6, sy + 20), "bend": (-10, 10), "mode": "grip", "ang": 0.2},
            "events": [{"type": "ingot_stored"}] if fid == "F026" else [],
            "caption": f"{fid} store emerald ingot",
        })

    # F027-F030: blink & byte-identical idle handoff
    specs.append({"fid": "F027", "duration_ms": 130, "phase": "settle_idle", "face": "blink_half", "idle_exact": "blink_half", "events": [], "caption": "F27 blink"})
    for fid in ("F028", "F029", "F030"):
        specs.append({"fid": fid, "duration_ms": 160 if fid != "F030" else 220, "phase": "handoff_idle", "face": "neutral", "idle_exact": "neutral", "events": [{"type": "action_complete"}] if fid == "F030" else [], "caption": f"{fid} idle handoff"})

    results: list[dict[str, Any]] = []
    for s in specs:
        if s.get("idle_exact"):
            results.append(_exact_idle_result(s, s["idle_exact"]))
            continue
        arm_l = s.get("arm_l")
        arm_r = s.get("arm_r")
        body_l, legs_l, sh_l, sh_r = cc.render_body_and_legs(s["face"], arm_l is not None, arm_r is not None, s.get("crouch_y", 0))
        rear_props, table_props, held_props, arms_fg, fx = kp.blank(), kp.blank(), kp.blank(), kp.blank(), kp.blank()
        layer_map = {"rear": rear_props, "table": table_props, "held": held_props}

        if s.get("stone"):
            sim, spos, slayer = s["stone"]
            layer_map[slayer].alpha_composite(sim, spos)
        if s.get("chips") is not None:
            table_props.alpha_composite(cc.CRUST_CHIPS_IMG, s["chips"])
        if s.get("chips_custom"):
            clayer, cpos = s["chips_custom"]
            layer_map[clayer].alpha_composite(cc.CRUST_CHIPS_IMG, cpos)

        _draw_hands(rear_props, arms_fg, sh_l, sh_r, arm_l, arm_r)

        if s.get("tool"):
            tlayer, tgrip, tdeg = s["tool"]
            placed = cc.place_decrust_tool(tdeg, tgrip)
            (rear_props if tlayer == "rear" else held_props).alpha_composite(placed["img"], placed["pos"])

        for dpos, small in s.get("dust", []):
            fx.alpha_composite(cc.DUST_SMALL if small else cc.DUST_1X, dpos)
        for sp_pos in s.get("sparkle", []):
            fx.alpha_composite(cc.SPARKLE_1X, sp_pos)

        comp = cc.compose_standard_layers(body_l, legs_l, rear_props, table_props, held_props, arms_fg, fx, fx_before_arms=True)
        comp["spec"] = s
        results.append(comp)

    total_ms = sum(int(s["duration_ms"]) for s in specs)
    manifest = {
        "schema_version": "1.0",
        "id": "craft_decrust_trim",
        "display_name": "去皮修料",
        "description": f"用磨头笔剥除带皮帝王绿明料外皮并产出鲜阳绿方砖坯（{len(specs)} 帧 / {total_ms} ms）。",
        "playback_mode": "one_shot",
        "base_fps": BASE_FPS,
        "priority": 10,
        "interruptible": False,
        "on_complete": "idle",
        "canvas_size": [cc.CANVAS_W, cc.CANVAS_H],
        "logical_size": [cc.CANVAS_W, cc.CANVAS_H],
        "anchor": "bottom_center",
        "trigger": {"type": "manual", "hotkey": "D", "ui_visible": True, "order": 40},
        "frames": [{"file": f"frames/{s['fid']}.png", "duration_ms": s["duration_ms"], "phase": s["phase"], "events": s["events"]} for s in specs],
    }
    meta = _save_animation_dir(out_dir, manifest, results)
    return results, meta


# =============================================================================
# 2. jade_polishing (34 frames)
# =============================================================================

def build_jade_polishing(out_dir: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    preform_table_pos = cc.align_bottom_center(cc.MAT_OVAL_PREFORM, 232, 144)
    prod_table_pos = cc.align_bottom_center(cc.MAT_CABOCHON_PROD, 232, 144)

    specs: list[dict[str, Any]] = []
    specs.append({"fid": "F001", "duration_ms": 180, "phase": "action_start", "face": "neutral", "idle_exact": "neutral", "events": [{"type": "action_start"}], "caption": "F01 rest"})

    # F002-F005: carry polishing wheel from behind table & place on right tabletop
    wheel_carry = [
        ("F002", "rear", (264, 120), 1, 0),
        ("F003", "rear", (264, 100), 2, 0),
        ("F004", "held", (264, 84), 1, 0),
        ("F005", "table", cc.WHEEL_TABLE_POS, 1, 1),
    ]
    for fid, wlayer, wpos, cy, tshift in wheel_carry:
        specs.append({
            "fid": fid, "duration_ms": 125, "phase": "setup_wheel", "face": "neutral", "crouch_y": cy, "table_shift_y": tshift,
            "wheel": (wlayer, wpos, 0),
            "arm_l": {"layer": wlayer, "wrist": (wpos[0] + 6, wpos[1] + 34), "bend": (-10, 10), "mode": "grip", "ang": 0.1},
            "arm_r": {"layer": wlayer, "wrist": (wpos[0] + 76, wpos[1] + 34), "bend": (12, 10), "mode": "grip", "ang": 3.0},
            "events": [{"type": "wheel_placed"}] if fid == "F005" else [],
            "caption": f"{fid} place polishing wheel",
        })

    # F006-F008: draw rough cabochon from rear and bring up to spinning wheel
    specs.append({
        "fid": "F006", "duration_ms": 125, "phase": "draw_rough", "face": "focus_smile", "crouch_y": 1,
        "wheel": ("table", cc.WHEEL_TABLE_POS, 0),
        "stone": (cc.MAT_CABOCHON_ROUGH, (218, 114), "rear"),
        "arm_l": {"layer": "rear", "wrist": (224, 130), "bend": (-10, 10), "mode": "grip", "ang": 0.2},
        "arm_r": {"layer": "fg", "wrist": (340, 132), "bend": (14, 10), "mode": "grip", "ang": 3.0},
        "events": [], "caption": "F06 draw rough cabochon",
    })
    for fid, sx, sy in [("F007", 232, 98), ("F008", 248, 96)]:
        specs.append({
            "fid": fid, "duration_ms": 120, "phase": "approach_wheel", "face": "focus_smile", "crouch_y": 0,
            "wheel": ("table", cc.WHEEL_TABLE_POS, 1 if fid == "F008" else 0),
            "stone": (cc.MAT_CABOCHON_ROUGH, (sx, sy), "held"),
            "arm_l": {"layer": "fg", "wrist": (sx + 6, sy + 24), "bend": (-10, 10), "mode": "grip", "ang": -0.2},
            "arm_r": {"layer": "fg", "wrist": (340, 132), "bend": (14, 10), "mode": "grip", "ang": 3.0},
            "events": [], "caption": f"{fid} bring stone to wheel",
        })

    # F009-F018: spin-grinding against cyan wheel; transitions to oval preform at F016
    for idx, fnum in enumerate(range(9, 19)):
        osc = idx % 2
        mat = cc.MAT_CABOCHON_ROUGH if fnum < 16 else cc.MAT_OVAL_PREFORM
        spos = (254 - osc * 2, 95 + osc) if fnum < 16 else (256 - osc * 2, 93 + osc)
        dust = [((272, 102 - osc * 3), idx % 2 == 1)] if fnum in (11, 13, 15, 17) else []
        specs.append({
            "fid": f"F{fnum:03d}", "duration_ms": 110, "phase": "wheel_grind", "face": "focus_smile", "crouch_y": osc,
            "wheel": ("table", cc.WHEEL_TABLE_POS, fnum % 2),
            "stone": (mat, spos, "held"),
            "arm_l": {"layer": "fg", "wrist": (spos[0] + 6, spos[1] + 24), "bend": (-10, 10), "mode": "grip", "ang": -0.15},
            "arm_r": {"layer": "fg", "wrist": (340, 132), "bend": (14, 10), "mode": "grip", "ang": 3.0},
            "dust": dust,
            "events": [{"type": "wheel_grinding"}] if fnum == 9 else ([{"type": "preform_shaped"}] if fnum == 16 else []),
            "caption": f"F{fnum:02d} grind on wheel",
        })

    # F019-F023: place preform on table & stow wheel behind table
    specs.append({
        "fid": "F019", "duration_ms": 125, "phase": "stow_wheel", "face": "neutral", "crouch_y": 0,
        "wheel": ("table", cc.WHEEL_TABLE_POS, 0),
        "stone": (cc.MAT_OVAL_PREFORM, preform_table_pos, "table"),
        "arm_l": {"layer": "fg", "wrist": (preform_table_pos[0] + 6, 128), "bend": (-10, 12), "mode": "3finger", "ang": 0.4},
        "arm_r": {"layer": "fg", "wrist": (340, 132), "bend": (14, 10), "mode": "grip", "ang": 3.0},
        "events": [], "caption": "F19 place oval preform",
    })
    for fid, wlayer, wpos, cy in [("F020", "held", (264, 86), 1), ("F021", "rear", (264, 98), 1), ("F022", "rear", (264, 114), 2), ("F023", "rear", (264, 130), 1)]:
        specs.append({
            "fid": fid, "duration_ms": 120, "phase": "stow_wheel", "face": "neutral", "crouch_y": cy,
            "wheel": (wlayer, wpos, 0),
            "stone": (cc.MAT_OVAL_PREFORM, preform_table_pos, "table"),
            "arm_l": {"layer": wlayer, "wrist": (wpos[0] + 6, wpos[1] + 32), "bend": (-10, 10), "mode": "grip", "ang": 0.1},
            "arm_r": {"layer": wlayer, "wrist": (wpos[0] + 76, wpos[1] + 32), "bend": (12, 10), "mode": "grip", "ang": 3.0},
            "events": [], "caption": f"{fid} stow polishing wheel",
        })

    # F024-F029: draw polishing pad, buff oval preform -> glowing imperial cabochon
    specs.append({
        "fid": "F024", "duration_ms": 125, "phase": "fine_polish", "face": "focus_smile", "crouch_y": 1,
        "stone": (cc.MAT_OVAL_PREFORM, preform_table_pos, "table"),
        "pad": ("rear", (306, 114), 0.0),
        "arm_l": {"layer": "fg", "wrist": (preform_table_pos[0] + 4, 130), "bend": (-10, 12), "mode": "grip", "ang": 0.15},
        "arm_r": {"layer": "rear", "wrist": (306, 114), "bend": (14, 10), "mode": "grip", "ang": 2.6},
        "events": [], "caption": "F24 draw polishing pad",
    })
    for idx, fnum in enumerate(range(25, 30)):
        is_prod = fnum >= 28
        mat = cc.MAT_CABOCHON_PROD if is_prod else cc.MAT_OVAL_PREFORM
        spos = prod_table_pos if is_prod else preform_table_pos
        px = 236 + ((idx % 2) * 8 - 4)
        py = 122 - (6 if is_prod else 0)
        pdeg = -12.0 + (idx % 2) * 20.0
        sparkles = [(prod_table_pos[0] - 8, prod_table_pos[1] - 8), (prod_table_pos[0] + 28, prod_table_pos[1] - 6)] if is_prod else []
        specs.append({
            "fid": f"F{fnum:03d}", "duration_ms": 130 if fnum < 29 else 240, "phase": "fine_polish",
            "face": "happy" if is_prod else "focus_smile", "crouch_y": 0 if is_prod else (idx % 2),
            "stone": (mat, spos, "table"),
            "pad": ("held", (px, py), pdeg),
            "arm_l": {"layer": "fg", "wrist": (spos[0] + 2, 130), "bend": (-10, 12), "mode": "grip", "ang": 0.15},
            "arm_r": {"layer": "fg", "wrist": (px, py), "bend": (14, 10), "mode": "grip", "ang": 2.7},
            "sparkle": sparkles,
            "events": [{"type": "cabochon_finished"}] if fnum == 28 else [],
            "caption": f"F{fnum:02d} {'imperial cabochon glow' if is_prod else 'buff with pad'}",
        })

    # F030-F034: stow pad & store finished cabochon -> exact idle F001
    specs.append({
        "fid": "F030", "duration_ms": 125, "phase": "store_finished", "face": "neutral", "crouch_y": 1,
        "stone": (cc.MAT_CABOCHON_PROD, (prod_table_pos[0], 98), "held"),
        "pad": ("rear", (306, 124), 0.0),
        "arm_l": {"layer": "fg", "wrist": (prod_table_pos[0] + 6, 118), "bend": (-10, 10), "mode": "grip", "ang": 0.15},
        "arm_r": {"layer": "rear", "wrist": (306, 124), "bend": (14, 10), "mode": "grip", "ang": 2.5},
        "events": [], "caption": "F30 stow pad & lift cabochon",
    })
    specs.append({
        "fid": "F031", "duration_ms": 130, "phase": "store_finished", "face": "neutral", "crouch_y": 1,
        "stone": (cc.MAT_CABOCHON_PROD, (prod_table_pos[0], 122), "rear"),
        "arm_l": {"layer": "rear", "wrist": (prod_table_pos[0] + 6, 132), "bend": (-10, 10), "mode": "grip", "ang": 0.15},
        "events": [{"type": "product_stored"}], "caption": "F31 store cabochon",
    })
    specs.append({"fid": "F032", "duration_ms": 130, "phase": "settle_idle", "face": "blink_half", "idle_exact": "blink_half", "events": [], "caption": "F32 blink"})
    specs.append({"fid": "F033", "duration_ms": 160, "phase": "handoff_idle", "face": "neutral", "idle_exact": "neutral", "events": [], "caption": "F33 settle"})
    specs.append({"fid": "F034", "duration_ms": 220, "phase": "handoff_idle", "face": "neutral", "idle_exact": "neutral", "events": [{"type": "action_complete"}], "caption": "F34 idle handoff"})

    results: list[dict[str, Any]] = []
    for s in specs:
        if s.get("idle_exact"):
            results.append(_exact_idle_result(s, s["idle_exact"]))
            continue
        arm_l, arm_r = s.get("arm_l"), s.get("arm_r")
        body_l, legs_l, sh_l, sh_r = cc.render_body_and_legs(s["face"], arm_l is not None, arm_r is not None, s.get("crouch_y", 0))
        rear_props, table_props, held_props, arms_fg, fx = kp.blank(), kp.blank(), kp.blank(), kp.blank(), kp.blank()
        layer_map = {"rear": rear_props, "table": table_props, "held": held_props}

        if s.get("wheel"):
            wlayer, wpos, spin_p = s["wheel"]
            layer_map[wlayer].alpha_composite(cc.render_wheel(spin_p), wpos)
        if s.get("stone"):
            sim, spos, slayer = s["stone"]
            layer_map[slayer].alpha_composite(sim, spos)

        _draw_hands(rear_props, arms_fg, sh_l, sh_r, arm_l, arm_r)

        if s.get("pad"):
            player, pgrip, pdeg = s["pad"]
            placed_pad = cc.place_pad(pdeg, pgrip)
            (rear_props if player == "rear" else arms_fg).alpha_composite(placed_pad["img"], placed_pad["pos"])

        for dpos, small in s.get("dust", []):
            fx.alpha_composite(cc.DUST_SMALL if small else cc.DUST_1X, dpos)
        for sp_pos in s.get("sparkle", []):
            fx.alpha_composite(cc.SPARKLE_1X, sp_pos)

        comp = cc.compose_standard_layers(
            body_l, legs_l, rear_props, table_props, held_props, arms_fg, fx,
            table_shift_y=s.get("table_shift_y", 0), fx_before_arms=False,
        )
        comp["spec"] = s
        results.append(comp)

    total_ms = sum(int(s["duration_ms"]) for s in specs)
    manifest = {
        "schema_version": "1.0",
        "id": "jade_polishing",
        "display_name": "打磨抛光",
        "description": f"台式抛光轮粗磨定圆 + 软垫精抛起莹产出帝王绿蛋面（{len(specs)} 帧 / {total_ms} ms）。",
        "playback_mode": "one_shot",
        "base_fps": BASE_FPS,
        "priority": 10,
        "interruptible": False,
        "on_complete": "idle",
        "canvas_size": [cc.CANVAS_W, cc.CANVAS_H],
        "logical_size": [cc.CANVAS_W, cc.CANVAS_H],
        "anchor": "bottom_center",
        "trigger": {"type": "manual", "hotkey": "J", "ui_visible": True, "order": 45},
        "frames": [{"file": f"frames/{s['fid']}.png", "duration_ms": s["duration_ms"], "phase": s["phase"], "events": s["events"]} for s in specs],
    }
    meta = _save_animation_dir(out_dir, manifest, results)
    return results, meta


# =============================================================================
# 3. craft_product_showcase (18 frames, event-driven dynamic OverlayGemSprite)
# =============================================================================

def build_craft_product_showcase(out_dir: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    specs: list[dict[str, Any]] = []
    specs.append({
        "fid": "F001", "duration_ms": 140, "phase": "action_start", "face": "neutral", "idle_exact": "neutral",
        "events": [{"type": "overlay_gem", "visible": False}], "caption": "F01 rest",
    })
    specs.append({
        "fid": "F002", "duration_ms": 125, "phase": "draw_tray", "face": "focus_smile", "crouch_y": 1,
        "tray": ("rear", (202, 118)),
        "arm_l": {"layer": "rear", "wrist": (212, 138), "bend": (-10, 10), "mode": "grip", "ang": 0.1},
        "arm_r": {"layer": "rear", "wrist": (288, 138), "bend": (12, 10), "mode": "grip", "ang": 3.0},
        "events": [{"type": "overlay_gem", "visible": False}], "caption": "F02 draw jade tray",
    })
    specs.append({
        "fid": "F003", "duration_ms": 135, "phase": "place_tray", "face": "focus_smile", "crouch_y": 0,
        "tray": ("table", cc.TRAY_TABLE_POS),
        "arm_l": {"layer": "fg", "wrist": (210, 132), "bend": (-10, 12), "mode": "grip", "ang": 0.1},
        "arm_r": {"layer": "fg", "wrist": (290, 132), "bend": (12, 12), "mode": "grip", "ang": 3.0},
        "events": [{"type": "overlay_gem", "visible": False}], "caption": "F03 set tray on table",
    })

    # F004-F006: lift tray with dynamic overlay gem anchored to tray velvet center
    for fid, ty, face in [("F004", 104, "focus_smile"), ("F005", 97, "happy"), ("F006", 90, "happy")]:
        velvet_y = ty + 24
        specs.append({
            "fid": fid, "duration_ms": 125, "phase": "lift_showcase", "face": face, "crouch_y": 0,
            "tray": ("held", (202, ty)),
            "arm_l": {"layer": "fg", "wrist": (210, ty + 28), "bend": (-10, 12), "mode": "grip", "ang": 0.05},
            "arm_r": {"layer": "fg", "wrist": (290, ty + 28), "bend": (12, 12), "mode": "grip", "ang": 3.08},
            "events": [{"type": "overlay_gem", "visible": True, "x": 250, "y": velvet_y, "default_asset": "res://assets/gems/finished_products/prod_cabochon_imperial.png", "scale": 1.6}],
            "caption": f"{fid} lift tray",
        })

    # F007-F013: golden hold showcase with WOW!! bubble + twin sparkles
    for fnum in range(7, 14):
        velvet_y = cc.TRAY_LIFT_POS[1] + 24
        specs.append({
            "fid": f"F{fnum:03d}", "duration_ms": 220, "phase": "showcase_hold", "face": "happy", "crouch_y": 0,
            "tray": ("held", cc.TRAY_LIFT_POS),
            "bubble": True,
            "sparkle": [(204, 84), (274, 84)] if fnum % 2 == 1 else [(210, 80), (268, 80)],
            "arm_l": {"layer": "fg", "wrist": (210, cc.TRAY_LIFT_POS[1] + 28), "bend": (-10, 12), "mode": "grip", "ang": 0.05},
            "arm_r": {"layer": "fg", "wrist": (290, cc.TRAY_LIFT_POS[1] + 28), "bend": (12, 12), "mode": "grip", "ang": 3.08},
            "events": [{"type": "overlay_gem", "visible": True, "x": 250, "y": velvet_y, "default_asset": "res://assets/gems/finished_products/prod_cabochon_imperial.png", "scale": 1.6}],
            "caption": f"F{fnum:02d} showcase product",
        })

    # F014-F018: smoothly lower tray back onto table (matches craft_workbench_return F001)
    for fid, ty, face in [("F014", 95, "happy"), ("F015", 100, "neutral"), ("F016", 104, "neutral"), ("F017", 104, "neutral"), ("F018", 104, "neutral")]:
        velvet_y = ty + 24
        specs.append({
            "fid": fid, "duration_ms": 130, "phase": "lower_tray", "face": face, "crouch_y": 0,
            "tray": ("table" if ty == 104 else "held", (202, ty)),
            "arm_l": {"layer": "fg", "wrist": (210, ty + 28), "bend": (-10, 12), "mode": "grip", "ang": 0.05},
            "arm_r": {"layer": "fg", "wrist": (290, ty + 28), "bend": (12, 12), "mode": "grip", "ang": 3.08},
            "events": [{"type": "overlay_gem", "visible": True, "x": 250, "y": velvet_y, "default_asset": "res://assets/gems/finished_products/prod_cabochon_imperial.png", "scale": 1.6}],
            "caption": f"{fid} lower tray to table",
        })

    results: list[dict[str, Any]] = []
    for s in specs:
        if s.get("idle_exact"):
            results.append(_exact_idle_result(s, s["idle_exact"]))
            continue
        arm_l, arm_r = s.get("arm_l"), s.get("arm_r")
        body_l, legs_l, sh_l, sh_r = cc.render_body_and_legs(s["face"], arm_l is not None, arm_r is not None, s.get("crouch_y", 0))
        rear_props, table_props, held_props, arms_fg, fx = kp.blank(), kp.blank(), kp.blank(), kp.blank(), kp.blank()
        layer_map = {"rear": rear_props, "table": table_props, "held": held_props}

        if s.get("tray"):
            tlayer, tpos = s["tray"]
            layer_map[tlayer].alpha_composite(cc.TRAY_IMG, tpos)

        _draw_hands(rear_props, arms_fg, sh_l, sh_r, arm_l, arm_r)

        if s.get("bubble"):
            fx.alpha_composite(cc.BUBBLE_WOW, kp.v3.BUBBLE_POS)
        for sp_pos in s.get("sparkle", []):
            fx.alpha_composite(cc.SPARKLE_1X, sp_pos)

        comp = cc.compose_standard_layers(body_l, legs_l, rear_props, table_props, held_props, arms_fg, fx)
        comp["spec"] = s
        results.append(comp)

    total_ms = sum(int(s["duration_ms"]) for s in specs)
    manifest = {
        "schema_version": "1.0",
        "id": "craft_product_showcase",
        "display_name": "成品展示",
        "description": f"红绒托盘举起展示加工成品（支持 OverlayGemSprite 动态叠层，{len(specs)} 帧 / {total_ms} ms）。",
        "playback_mode": "one_shot",
        "base_fps": BASE_FPS,
        "priority": 11,
        "interruptible": False,
        "on_complete": "craft_workbench_return",
        "canvas_size": [cc.CANVAS_W, cc.CANVAS_H],
        "logical_size": [cc.CANVAS_W, cc.CANVAS_H],
        "anchor": "bottom_center",
        "trigger": {"type": "manual", "hotkey": "V", "ui_visible": True, "order": 50},
        "frames": [{"file": f"frames/{s['fid']}.png", "duration_ms": s["duration_ms"], "phase": s["phase"], "events": s["events"]} for s in specs],
    }
    meta = _save_animation_dir(out_dir, manifest, results)
    return results, meta


# =============================================================================
# 4. craft_workbench_return (12 frames)
# =============================================================================

def build_craft_workbench_return(out_dir: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    specs: list[dict[str, Any]] = [
        {
            "fid": "F001", "duration_ms": 130, "phase": "grip_tray", "face": "neutral", "crouch_y": 0,
            "tray": ("table", cc.TRAY_TABLE_POS),
            "arm_l": {"layer": "fg", "wrist": (210, 132), "bend": (-10, 12), "mode": "grip", "ang": 0.05},
            "arm_r": {"layer": "fg", "wrist": (290, 132), "bend": (12, 12), "mode": "grip", "ang": 3.08},
            "events": [{"type": "overlay_gem", "visible": False}], "caption": "F01 grip tray",
        },
        {
            "fid": "F002", "duration_ms": 125, "phase": "lift_tray", "face": "neutral", "crouch_y": 1,
            "tray": ("held", (202, 95)),
            "arm_l": {"layer": "fg", "wrist": (210, 123), "bend": (-10, 12), "mode": "grip", "ang": 0.05},
            "arm_r": {"layer": "fg", "wrist": (290, 123), "bend": (12, 12), "mode": "grip", "ang": 3.08},
            "events": [], "caption": "F02 lift tray",
        },
        {
            "fid": "F003", "duration_ms": 125, "phase": "lift_tray", "face": "neutral", "crouch_y": 0,
            "tray": ("held", (202, 84)),
            "arm_l": {"layer": "fg", "wrist": (210, 112), "bend": (-10, 12), "mode": "grip", "ang": 0.05},
            "arm_r": {"layer": "fg", "wrist": (290, 112), "bend": (12, 12), "mode": "grip", "ang": 3.08},
            "events": [], "caption": "F03 clear table edge",
        },
        {
            "fid": "F004", "duration_ms": 125, "phase": "stow_tray", "face": "neutral", "crouch_y": 1,
            "tray": ("rear", (202, 96)),
            "arm_l": {"layer": "rear", "wrist": (210, 120), "bend": (-10, 10), "mode": "grip", "ang": 0.05},
            "arm_r": {"layer": "rear", "wrist": (290, 120), "bend": (12, 10), "mode": "grip", "ang": 3.08},
            "events": [], "caption": "F04 move tray behind",
        },
        {
            "fid": "F005", "duration_ms": 125, "phase": "stow_tray", "face": "neutral", "crouch_y": 2,
            "tray": ("rear", (202, 110)),
            "arm_l": {"layer": "rear", "wrist": (210, 128), "bend": (-10, 10), "mode": "grip", "ang": 0.05},
            "arm_r": {"layer": "rear", "wrist": (290, 128), "bend": (12, 10), "mode": "grip", "ang": 3.08},
            "events": [], "caption": "F05 sink tray behind table",
        },
        {
            "fid": "F006", "duration_ms": 125, "phase": "stow_tray", "face": "neutral", "crouch_y": 1,
            "tray": ("rear", (202, 126)),
            "arm_l": {"layer": "rear", "wrist": (210, 136), "bend": (-10, 10), "mode": "grip", "ang": 0.05},
            "arm_r": {"layer": "rear", "wrist": (290, 136), "bend": (12, 10), "mode": "grip", "ang": 3.08},
            "events": [{"type": "tray_stowed"}], "caption": "F06 tray hidden behind table",
        },
        {"fid": "F007", "duration_ms": 130, "phase": "settle_idle", "face": "blink_half", "idle_exact": "blink_half", "events": [], "caption": "F07 blink"},
        {"fid": "F008", "duration_ms": 130, "phase": "settle_idle", "face": "neutral", "idle_exact": "neutral", "events": [], "caption": "F08 recover"},
        {"fid": "F009", "duration_ms": 150, "phase": "handoff_idle", "face": "neutral", "idle_exact": "neutral", "events": [], "caption": "F09 settle"},
        {"fid": "F010", "duration_ms": 150, "phase": "handoff_idle", "face": "neutral", "idle_exact": "neutral", "events": [], "caption": "F10 settle"},
        {"fid": "F011", "duration_ms": 160, "phase": "handoff_idle", "face": "neutral", "idle_exact": "neutral", "events": [], "caption": "F11 settle"},
        {"fid": "F012", "duration_ms": 200, "phase": "handoff_idle", "face": "neutral", "idle_exact": "neutral", "events": [{"type": "action_complete"}], "caption": "F12 idle handoff"},
    ]

    results: list[dict[str, Any]] = []
    for s in specs:
        if s.get("idle_exact"):
            results.append(_exact_idle_result(s, s["idle_exact"]))
            continue
        arm_l, arm_r = s.get("arm_l"), s.get("arm_r")
        body_l, legs_l, sh_l, sh_r = cc.render_body_and_legs(s["face"], arm_l is not None, arm_r is not None, s.get("crouch_y", 0))
        rear_props, table_props, held_props, arms_fg, fx = kp.blank(), kp.blank(), kp.blank(), kp.blank(), kp.blank()
        layer_map = {"rear": rear_props, "table": table_props, "held": held_props}
        if s.get("tray"):
            tlayer, tpos = s["tray"]
            layer_map[tlayer].alpha_composite(cc.TRAY_IMG, tpos)
        _draw_hands(rear_props, arms_fg, sh_l, sh_r, arm_l, arm_r)
        comp = cc.compose_standard_layers(body_l, legs_l, rear_props, table_props, held_props, arms_fg, fx)
        comp["spec"] = s
        results.append(comp)

    total_ms = sum(int(s["duration_ms"]) for s in specs)
    manifest = {
        "schema_version": "1.0",
        "id": "craft_workbench_return",
        "display_name": "加工台归位",
        "description": f"通用加工台收起红绒托盘回空桌并无缝衔接 idle（{len(specs)} 帧 / {total_ms} ms）。",
        "playback_mode": "one_shot",
        "base_fps": BASE_FPS,
        "priority": 12,
        "interruptible": False,
        "on_complete": "idle",
        "canvas_size": [cc.CANVAS_W, cc.CANVAS_H],
        "logical_size": [cc.CANVAS_W, cc.CANVAS_H],
        "anchor": "bottom_center",
        "trigger": {"type": "chain", "hotkey": "", "ui_visible": False, "order": 95},
        "frames": [{"file": f"frames/{s['fid']}.png", "duration_ms": s["duration_ms"], "phase": s["phase"], "events": s["events"]} for s in specs],
    }
    meta = _save_animation_dir(out_dir, manifest, results)
    return results, meta


# =============================================================================
# Previews & master orchestrator
# =============================================================================

def _load_font(size: int) -> ImageFont.ImageFont:
    for candidate in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\segoeui.ttf"):
        if Path(candidate).is_file():
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _render_contact_sheet(results: list[dict[str, Any]], title: str, out_path: Path, cols: int = 5) -> None:
    font_title = _load_font(15)
    font_sub = _load_font(11)
    rows = math.ceil(len(results) / cols)
    pad, label_h, header_h = 14, 24, 44
    w = pad + cols * (cc.CANVAS_W + pad)
    h = header_h + rows * (cc.CANVAS_H + label_h + pad) + pad
    sheet = Image.new("RGBA", (w, h), (24, 28, 36, 255))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 12), title, fill=(248, 250, 252, 255), font=font_title)
    for idx, r in enumerate(results):
        row, col = divmod(idx, cols)
        x = pad + col * (cc.CANVAS_W + pad)
        y = header_h + row * (cc.CANVAS_H + label_h + pad)
        dr.rectangle([x, y, x + cc.CANVAS_W, y + cc.CANVAS_H], fill=(241, 245, 249, 255), outline=(71, 85, 105, 255), width=1)
        sheet.alpha_composite(r["frame"], (x, y))
        s = r["spec"]
        dr.text((x + 4, y + cc.CANVAS_H + 4), f"{s['fid']} ({s['duration_ms']}ms) {s.get('caption', '')}", fill=(203, 213, 225, 255), font=font_sub)
    sheet.save(out_path)


def _generate_overview_2x(
    decrust_res: list[dict[str, Any]],
    polish_res: list[dict[str, Any]],
    showcase_res: list[dict[str, Any]],
    ret_res: list[dict[str, Any]],
    out_path: Path,
) -> None:
    font_title = _load_font(16)
    font_sub = _load_font(11)

    # Composite default cabochon overlay on showcase sample frames solely for visual QA preview
    def _with_demo_gem(r: dict[str, Any]) -> Image.Image:
        im = r["frame"].copy()
        for ev in r["spec"].get("events", []):
            if ev.get("type") == "overlay_gem" and ev.get("visible"):
                gem = cc.MAT_CABOCHON_PROD
                gx = int(round(ev["x"] - gem.width / 2))
                gy = int(round(ev["y"] - gem.height / 2))
                im.alpha_composite(gem, (gx, gy))
        return im

    tiles = [
        ("decrust F05 draw", decrust_res[4]["frame"]),
        ("decrust F12 grind", decrust_res[11]["frame"]),
        ("decrust F19 ingot", decrust_res[18]["frame"]),
        ("polish F05 wheel", polish_res[4]["frame"]),
        ("polish F12 spin", polish_res[11]["frame"]),
        ("polish F16 preform", polish_res[15]["frame"]),
        ("polish F26 buff", polish_res[25]["frame"]),
        ("polish F29 cabochon", polish_res[28]["frame"]),
        ("showcase F05 lift", _with_demo_gem(showcase_res[4])),
        ("showcase F09 WOW", _with_demo_gem(showcase_res[8])),
        ("return F03 stow", ret_res[2]["frame"]),
        ("return F12 idle", ret_res[11]["frame"]),
    ]
    crop_box = (160, 26, 390, 176)  # 230x150 -> 460x300 at 2x
    cw, ch = (crop_box[2] - crop_box[0]) * 2, (crop_box[3] - crop_box[1]) * 2
    cols, rows, pad, label_h, header_h = 4, 3, 14, 24, 46
    w = pad + cols * (cw + pad)
    h = header_h + rows * (ch + label_h + pad) + pad
    sheet = Image.new("RGBA", (w, h), (24, 28, 36, 255))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 13), "FLORK STAGE 2 CABOCHON SLICE — 2x NEAREST QA OVERVIEW (12 KEY FRAMES)", fill=(248, 250, 252, 255), font=font_title)
    for idx, (label, fr) in enumerate(tiles):
        row, col = divmod(idx, cols)
        x = pad + col * (cw + pad)
        y = header_h + row * (ch + label_h + pad)
        dr.rectangle([x, y, x + cw, y + ch], fill=(241, 245, 249, 255), outline=(71, 85, 105, 255), width=1)
        patch = fr.crop(crop_box).resize((cw, ch), Image.Resampling.NEAREST)
        sheet.alpha_composite(patch, (x, y))
        dr.text((x + 4, y + ch + 4), label, fill=(203, 213, 225, 255), font=font_sub)
    sheet.save(out_path)


def generate_all(
    out_root: Path = DEFAULT_OUT_ROOT,
    preview_dir: Path | None = DEFAULT_PREVIEW_DIR,
    write_previews: bool = True,
) -> dict[str, Any]:
    d_res, d_meta = build_craft_decrust_trim(out_root / "craft_decrust_trim")
    p_res, p_meta = build_jade_polishing(out_root / "jade_polishing")
    s_res, s_meta = build_craft_product_showcase(out_root / "craft_product_showcase")
    r_res, r_meta = build_craft_workbench_return(out_root / "craft_workbench_return")

    if write_previews and preview_dir is not None:
        preview_dir.mkdir(parents=True, exist_ok=True)
        _render_contact_sheet(d_res, f"CRAFT_DECRUST_TRIM — 1x ({d_meta['frame_count']}f / {d_meta['total_duration_ms']}ms)", preview_dir / "craft_decrust_trim_contact_sheet_1x.png")
        _render_contact_sheet(p_res, f"JADE_POLISHING — 1x ({p_meta['frame_count']}f / {p_meta['total_duration_ms']}ms)", preview_dir / "jade_polishing_contact_sheet_1x.png")
        _render_contact_sheet(s_res, f"CRAFT_PRODUCT_SHOWCASE — 1x ({s_meta['frame_count']}f / {s_meta['total_duration_ms']}ms)", preview_dir / "craft_product_showcase_contact_sheet_1x.png")
        _generate_overview_2x(d_res, p_res, s_res, r_res, preview_dir / "craft_cabochon_slice_overview_2x.png")

    summary = {
        "craft_decrust_trim": d_meta,
        "jade_polishing": p_meta,
        "craft_product_showcase": s_meta,
        "craft_workbench_return": r_meta,
    }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Stage 2 cabochon crafting animation groups.")
    parser.add_argument("--out-root", type=Path, default=DEFAULT_OUT_ROOT, help="Animations root directory")
    parser.add_argument("--preview-dir", type=Path, default=DEFAULT_PREVIEW_DIR, help="Preview sheets directory")
    parser.add_argument("--no-previews", action="store_true", help="Skip generating preview sheets")
    args = parser.parse_args()

    summary = generate_all(args.out_root, args.preview_dir, write_previews=not args.no_previews)
    for k, m in summary.items():
        print(f"generated {k}: {m['frame_count']} frames, {m['total_duration_ms']} ms")


if __name__ == "__main__":
    main()
