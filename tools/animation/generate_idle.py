# -*- coding: utf-8 -*-
"""Canonical 480x280 Idle animation generator (feat/shared-animation-refresh).

Rebuilds the shared runtime `idle` animation to match the accepted canonical
art baseline:
  - Stone Cutting V3 (assets/animations/stone_cutting_v3_*)
  - Stone Inspection J3-A production (assets/animations/stone_inspection/)

Design contract:
  - Native 480x280 RGBA canvas (logical_size [480, 280], runtime sprite.scale = 1x).
  - Hard binary alpha {0, 255}, NEAREST pixel sampling, C-strict 160x160 master
    (assets/characters/locked/flork_locked_idle.png) with 3px #18181B outlines.
  - Exact scene coordinates imported read-only from tools/build_stone_cutting_v3.py
    (TABLE_POS, STOOL_POS, SIGN_POS, FLORK_BASE_X, FLORK_FEET_Y, FLORK_SCALE,
    TORSO_CLIP_Y) so table, runner, sign, stool, and feet have 0 px drift across
    all idle frames and match V3 / Stone Inspection endpoints pixel-for-pixel.
  - Empty tabletop matching stone_cutting_v3_return/frames/F012.png (F001 is
    byte-identical to stone_cutting_v3_return/frames/F012.png).
  - Calm, restrained 12-frame loop (4,400 ms total): subtle +-1px torso breath
    (feet stay planted at FLORK_FEET_Y), natural full blink + quick micro-blink,
    and a gentle down-right desk glance with a subtle closed soft smile.

Supports `--out-dir` and `--preview-dir` for isolated regeneration checks without
overwriting production assets.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools"
DEFAULT_OUT_DIR = ROOT / "assets" / "animations" / "idle"
DEFAULT_PREVIEW_DIR = ROOT / "docs" / "animations" / "previews"

sys.path.insert(0, str(TOOLS_DIR))
import build_flork_expression_atlas as atlas  # noqa: E402
import build_stone_cutting_v3 as v3  # noqa: E402

CANVAS_W = v3.CANVAS_W  # 480
CANVAS_H = v3.CANVAS_H  # 280
BASE_FPS = 8

# Canonical 12-frame calm desktop-pet idle timeline (4,400 ms total)
# breath_dy shifts ONLY the upper body layer behind the table skirt (y < 160);
# legs/feet, stool, table, runner, and sign remain 100% rock-solid stationary.
IDLE_FRAME_SPECS: list[dict[str, Any]] = [
    {
        "fid": "F001",
        "face": "neutral",
        "breath_dy": 0,
        "duration_ms": 480,
        "phase": "rest_start",
        "events": [],
        "caption": "F01 rest neutral (== V3 Return F12)",
    },
    {
        "fid": "F002",
        "face": "neutral",
        "breath_dy": -1,
        "duration_ms": 420,
        "phase": "breath_in",
        "events": [{"type": "idle_breath_in", "note": "轻吸气头胸微抬 1px，双脚与桌面零位移"}],
        "caption": "F02 gentle inhale (+1px up)",
    },
    {
        "fid": "F003",
        "face": "blink_half",
        "breath_dy": -1,
        "duration_ms": 120,
        "phase": "blink_half",
        "events": [{"type": "idle_blink_half", "note": "放松半闭眼睑"}],
        "caption": "F03 half blink",
    },
    {
        "fid": "F004",
        "face": "blink_closed",
        "breath_dy": -1,
        "duration_ms": 110,
        "phase": "blink_closed",
        "events": [{"type": "idle_blink_closed", "note": "完整闭眼眨眼"}],
        "caption": "F04 closed blink",
    },
    {
        "fid": "F005",
        "face": "neutral",
        "breath_dy": 0,
        "duration_ms": 360,
        "phase": "blink_recover",
        "events": [],
        "caption": "F05 open & settle",
    },
    {
        "fid": "F006",
        "face": "glance_desk",
        "breath_dy": 0,
        "duration_ms": 520,
        "phase": "glance_desk",
        "events": [{"type": "idle_glance_desk", "note": "眼神克制向右下方工作台面轻扫"}],
        "caption": "F06 glance down-right",
    },
    {
        "fid": "F007",
        "face": "glance_soft_smile",
        "breath_dy": 0,
        "duration_ms": 540,
        "phase": "soft_smile",
        "events": [{"type": "idle_soft_smile", "note": "右顾工作台时露克制闭嘴微弧笑意"}],
        "caption": "F07 subtle closed soft smile",
    },
    {
        "fid": "F008",
        "face": "neutral",
        "breath_dy": 1,
        "duration_ms": 440,
        "phase": "exhale_settle",
        "events": [{"type": "idle_settle_exhale", "note": "视线收回正前，呼气沉肩 1px 放松"}],
        "caption": "F08 gentle exhale (-1px down)",
    },
    {
        "fid": "F009",
        "face": "neutral",
        "breath_dy": 1,
        "duration_ms": 380,
        "phase": "relaxed_hold",
        "events": [],
        "caption": "F09 calm relaxed hold",
    },
    {
        "fid": "F010",
        "face": "blink_closed",
        "breath_dy": 1,
        "duration_ms": 110,
        "phase": "micro_blink",
        "events": [{"type": "idle_micro_blink", "note": "放松姿态快速微眨眼"}],
        "caption": "F10 quick micro-blink",
    },
    {
        "fid": "F011",
        "face": "neutral",
        "breath_dy": 0,
        "duration_ms": 360,
        "phase": "rise_recover",
        "events": [],
        "caption": "F11 return to rest height",
    },
    {
        "fid": "F012",
        "face": "neutral",
        "breath_dy": 0,
        "duration_ms": 560,
        "phase": "cycle_end",
        "events": [{"type": "idle_cycle_end", "note": "平稳归正衔接下一循环 F01"}],
        "caption": "F12 cycle settle (== F01)",
    },
]


def _clear_eyes_only(im: Image.Image) -> Image.Image:
    """Clear only the default eye dots (y=38..44, x=75..112), keeping mouth & outline untouched."""
    arr = np.array(im.copy(), dtype=np.uint8)
    for y in range(38, 45):
        for x in range(75, 112):
            if (arr[y, x] == atlas.COLOR_OUTLINE).all():
                arr[y, x] = atlas.COLOR_BODY
    return Image.fromarray(arr, mode="RGBA")


def render_idle_face_160(face: str) -> Image.Image:
    """Render a 160x160 C-strict Flork character variant for canonical Idle."""
    base = atlas.get_base_flork()
    if face == "neutral":
        return base

    if face == "blink_half":
        im = _clear_eyes_only(base)
        dr = ImageDraw.Draw(im)
        # Crisp 5x3 half-closed eyelids aligned to eye baseline (y=40..42)
        dr.rectangle([78, 40, 82, 42], fill=atlas.COLOR_OUTLINE)
        dr.rectangle([104, 40, 108, 42], fill=atlas.COLOR_OUTLINE)
        return atlas.enforce_hard_alpha(im)

    if face == "blink_closed":
        im = _clear_eyes_only(base)
        dr = ImageDraw.Draw(im)
        # Crisp 8x2 closed horizontal eyelids aligned to locked blink_closed width at y=42..43
        dr.rectangle([77, 42, 84, 43], fill=atlas.COLOR_OUTLINE)
        dr.rectangle([103, 42, 110, 43], fill=atlas.COLOR_OUTLINE)
        return atlas.enforce_hard_alpha(im)

    if face == "glance_desk":
        im = _clear_eyes_only(base)
        dr = ImageDraw.Draw(im)
        # Subtle (+2, +1) down-right glance using the exact canonical 5x5 eye dots
        atlas.draw_eye_dot(dr, 82, 42)
        atlas.draw_eye_dot(dr, 108, 42)
        return atlas.enforce_hard_alpha(im)

    if face == "glance_soft_smile":
        im = atlas.clear_closed_mouth_face(base, clear_eyes=True)
        dr = ImageDraw.Draw(im)
        # Subtle restrained closed-mouth smile (gentler curve than focus_smile,
        # seamlessly anchored to the right head outline x=117, zero floating mouth)
        p0 = (117.0, 47.0)
        p1 = (92.0, 49.6)
        p2 = (67.0, 46.0)
        pts = []
        n_steps = 24
        for i in range(n_steps + 1):
            t = i / n_steps
            px = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            py = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            pts.append((int(round(px)), int(round(py))))
        dr.line(pts, fill=atlas.COLOR_OUTLINE, width=3, joint="curve")
        atlas.draw_eye_dot(dr, 82, 42)
        atlas.draw_eye_dot(dr, 108, 42)
        return atlas.enforce_hard_alpha(im)

    raise ValueError(f"Unsupported idle face variant: {face}")


def compose_idle_frame(spec: dict[str, Any]) -> dict[str, Any]:
    """Compose a 480x280 canonical idle frame and its clean source layers."""
    char_160 = render_idle_face_160(spec["face"])
    body_160, legs_160 = v3._strip_original_limbs(char_160, strip_left_arm=False, strip_right_arm=False)

    scale = v3.FLORK_SCALE
    target_w = int(round(160 * scale))
    target_h = int(round(160 * scale))
    body_scaled = body_160.resize((target_w, target_h), Image.Resampling.NEAREST)
    legs_scaled = legs_160.resize((target_w, target_h), Image.Resampling.NEAREST)

    offset_x = v3.FLORK_BASE_X - target_w // 2
    base_offset_y = v3.FLORK_FEET_Y - int(round(144 * scale))
    body_offset_y = base_offset_y + int(spec["breath_dy"])

    stool_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    stool_layer.alpha_composite(v3.img_stool_2x, v3.STOOL_POS)

    legs_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    legs_layer.alpha_composite(legs_scaled, (offset_x, base_offset_y))

    body_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    body_layer.alpha_composite(body_scaled, (offset_x, body_offset_y))
    # Clip torso cleanly behind the table skirt (identical to V3 TORSO_CLIP_Y=160)
    b_arr = np.array(body_layer, dtype=np.uint8)
    b_arr[v3.TORSO_CLIP_Y:, :, :] = 0
    body_layer = Image.fromarray(b_arr, mode="RGBA")

    scene_table_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    scene_table_layer.alpha_composite(v3.img_table_wood_2x, v3.TABLE_POS)
    scene_table_layer.alpha_composite(v3.img_table_runner_2x, v3.TABLE_POS)
    scene_table_layer.alpha_composite(v3.img_sign, v3.SIGN_POS)

    frame = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    frame.alpha_composite(stool_layer)
    frame.alpha_composite(legs_layer)
    frame.alpha_composite(body_layer)
    frame.alpha_composite(scene_table_layer)
    frame = v3._enforce_hard_alpha(frame)

    return {
        "frame": frame,
        "layers": {
            "stool": v3._enforce_hard_alpha(stool_layer),
            "legs": v3._enforce_hard_alpha(legs_layer),
            "body": v3._enforce_hard_alpha(body_layer),
            "scene_table": v3._enforce_hard_alpha(scene_table_layer),
        },
        "spec": spec,
    }


def write_manifest(out_dir: Path, specs: list[dict[str, Any]]) -> dict[str, Any]:
    total_ms = sum(int(s["duration_ms"]) for s in specs)
    frames_entries = []
    for s in specs:
        entry: dict[str, Any] = {
            "file": f"frames/{s['fid']}.png",
            "duration_ms": int(s["duration_ms"]),
            "phase": s["phase"],
            "events": s["events"],
        }
        frames_entries.append(entry)

    manifest = {
        "schema_version": "1.0",
        "id": "idle",
        "display_name": "待机",
        "description": (
            f"Flork 老板权威画风 480×280 待机循环（{len(specs)} 帧 / {total_ms} ms）："
            "与切石 V3 及鉴石正式版完全统一的角色比例、3px 硬描边、桌椅与立牌锚点，"
            "包含克制的呼吸、自然眨眼、工作台轻扫与微弧闭嘴微笑。"
        ),
        "playback_mode": "loop",
        "base_fps": BASE_FPS,
        "priority": 0,
        "interruptible": True,
        "on_complete": "",
        "canvas_size": [CANVAS_W, CANVAS_H],
        "logical_size": [CANVAS_W, CANVAS_H],
        "anchor": "bottom_center",
        "trigger": {
            "type": "default",
            "hotkey": "",
            "ui_visible": True,
            "order": 0,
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
    font_sub = _load_font(12)

    # 1. Looping GIF (saved both in assets/animations/idle/idle_preview.gif and docs/animations/previews/idle_refresh_preview.gif)
    # Use crisp RGBA -> P conversion with transparent disposal so pixel edges stay sharp
    durations = [int(r["spec"]["duration_ms"]) for r in results]
    gif_frames = []
    for r in results:
        bg = Image.new("RGBA", (CANVAS_W, CANVAS_H), (241, 245, 249, 255))
        bg.alpha_composite(r["frame"])
        gif_frames.append(bg.convert("RGB").quantize(colors=64, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE))
    for gif_path in (out_dir / "idle_preview.gif", preview_dir / "idle_refresh_preview.gif"):
        gif_frames[0].save(
            gif_path,
            save_all=True,
            append_images=gif_frames[1:],
            duration=durations,
            loop=0,
            disposal=2,
        )

    # 2. Native-size (1x = 480x280) contact sheet (3 cols x 4 rows)
    cols, rows = 3, 4
    pad = 16
    label_h = 26
    header_h = 48
    w1 = pad + cols * (CANVAS_W + pad)
    h1 = header_h + rows * (CANVAS_H + label_h + pad) + pad
    sheet_1x = Image.new("RGBA", (w1, h1), (24, 28, 36, 255))
    dr1 = ImageDraw.Draw(sheet_1x)
    total_ms = sum(durations)
    dr1.text(
        (pad, 14),
        f"FLORK CANONICAL IDLE — 1x NATIVE 480x280 CONTACT SHEET ({len(results)} frames / {total_ms} ms)",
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
            (x + 4, y + CANVAS_H + 5),
            f"{s['fid']} ({s['duration_ms']}ms)  {s['caption']}",
            fill=(203, 213, 225, 255),
            font=font_sub,
        )
    sheet_1x.save(preview_dir / "idle_refresh_contact_sheet_1x.png")

    # 3. Crisp 2x NEAREST zoomed face/character comparison of key states
    key_indices = [0, 1, 2, 3, 5, 6, 7, 9]  # F01, F02, F03, F04, F06, F07, F08, F10
    crop_box = (170, 28, 360, 178)  # 190x150 region around Flork head, torso, arms, tabletop
    cw, ch = (crop_box[2] - crop_box[0]) * 2, (crop_box[3] - crop_box[1]) * 2  # 380x300
    z_cols, z_rows = 4, 2
    zw = pad + z_cols * (cw + pad)
    zh = header_h + z_rows * (ch + label_h + pad) + pad
    sheet_2x = Image.new("RGBA", (zw, zh), (24, 28, 36, 255))
    dr2 = ImageDraw.Draw(sheet_2x)
    dr2.text(
        (pad, 14),
        "FLORK CANONICAL IDLE — 2x NEAREST ZOOM (breath / blink / desk glance / soft smile)",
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
            (x + 4, y + ch + 5),
            f"{s['fid']} ({s['duration_ms']}ms, dy={s['breath_dy']:+d}) {s['face']}",
            fill=(203, 213, 225, 255),
            font=font_sub,
        )
    sheet_2x.save(preview_dir / "idle_refresh_zoom_2x.png")


def run_checks(results: list[dict[str, Any]], out_dir: Path, manifest: dict[str, Any]) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []

    def add(name: str, detail: str, ok: bool) -> None:
        checks.append({"check": name, "detail": detail, "status": "PASS" if ok else "FAIL"})

    # 1. Canvas size & hard alpha on all frames
    bad_alpha = []
    for r in results:
        p = out_dir / "frames" / f"{r['spec']['fid']}.png"
        arr = np.array(Image.open(p).convert("RGBA"))
        if arr.shape[:2] != (CANVAS_H, CANVAS_W) or not set(np.unique(arr[:, :, 3]).tolist()).issubset({0, 255}):
            bad_alpha.append(r["spec"]["fid"])
    add("hard_alpha_480x280", f"{len(results)} frames 480x280, alpha in {{0,255}}, bad={bad_alpha or 'none'}", not bad_alpha)

    # 2. Static scene (table, runner, sign, stool) and legs/feet 0px drift across all 12 frames
    ref_table = np.array(results[0]["layers"]["scene_table"])
    ref_stool = np.array(results[0]["layers"]["stool"])
    ref_legs = np.array(results[0]["layers"]["legs"])
    drift = []
    for r in results[1:]:
        if (
            not np.array_equal(np.array(r["layers"]["scene_table"]), ref_table)
            or not np.array_equal(np.array(r["layers"]["stool"]), ref_stool)
            or not np.array_equal(np.array(r["layers"]["legs"]), ref_legs)
        ):
            drift.append(r["spec"]["fid"])
    add("static_scene_and_feet_zero_drift", f"table/runner/sign/stool/legs drift frames: {drift or 'none'}", not drift)

    # 3. Torso cleanly clipped behind table (y>=160 transparent on body layer)
    leaks = [r["spec"]["fid"] for r in results if int((np.array(r["layers"]["body"])[v3.TORSO_CLIP_Y:, :, 3] > 0).sum()) > 0]
    add("torso_under_table_clean", f"torso pixels at y>={v3.TORSO_CLIP_Y}: {leaks or 'none'}", not leaks)

    # 4. Loop seam: F001 == F012 byte-identical
    f01 = (out_dir / "frames" / "F001.png").read_bytes()
    f12 = (out_dir / "frames" / f"{results[-1]['spec']['fid']}.png").read_bytes()
    add("loop_seam_identical", f"F001 == {results[-1]['spec']['fid']} bytes", f01 == f12)

    # 5. Seamless handoff with accepted Stone Cutting V3 Return F012
    v3_ret_f12 = (ROOT / "assets/animations/stone_cutting_v3_return/frames/F012.png").read_bytes()
    add("v3_return_handoff_exact", "idle F001 == stone_cutting_v3_return F012 bytes (0 diff px)", f01 == v3_ret_f12)

    # 6. Head/body/scene alignment with Stone Inspection F001/F073 (only raw_medium_block stone bbox differs)
    insp_f01 = np.array(Image.open(ROOT / "assets/animations/stone_inspection/frames/F001.png").convert("RGBA"))
    idle_f01 = np.array(Image.open(out_dir / "frames" / "F001.png").convert("RGBA"))
    diff = np.any(insp_f01 != idle_f01, axis=2)
    ys, xs = np.where(diff)
    only_stone_zone = len(xs) > 0 and int(xs.min()) >= 218 and int(xs.max()) <= 268 and int(ys.min()) >= 110 and int(ys.max()) <= 154
    add(
        "stone_inspection_scene_alignment",
        f"diff vs stone_inspection F001 confined to tabletop stone zone ({int(diff.sum())} px, bbox=({int(xs.min())},{int(ys.min())})..({int(xs.max())},{int(ys.max())}))",
        only_stone_zone,
    )

    # 7. Manifest contract for AnimationRegistry
    frames = manifest.get("frames", [])
    total_ms = sum(int(fr["duration_ms"]) for fr in frames)
    m_ok = (
        manifest.get("id") == "idle"
        and manifest.get("playback_mode") == "loop"
        and manifest.get("canvas_size") == [CANVAS_W, CANVAS_H]
        and manifest.get("logical_size") == [CANVAS_W, CANVAS_H]
        and manifest.get("anchor") == "bottom_center"
        and len(frames) == len(results)
        and all((out_dir / fr["file"]).is_file() and int(fr["duration_ms"]) > 0 for fr in frames)
    )
    add("manifest_registry_contract", f"id=idle, loop, 480x280, {len(frames)} frames, total={total_ms}ms", m_ok)

    # 8. Visual motion check: blink & glance & breath produce real distinct frames
    unique_hashes = len({(out_dir / "frames" / f"{r['spec']['fid']}.png").read_bytes() for r in results})
    add("distinct_idle_states", f"{unique_hashes} distinct visual states across {len(results)} frames (>=6 expected)", unique_hashes >= 6)

    return checks


def generate_idle(out_dir: Path, preview_dir: Path | None = None, write_previews: bool = True) -> dict[str, Any]:
    frames_dir = out_dir / "frames"
    layers_dir = out_dir / "layers"
    frames_dir.mkdir(parents=True, exist_ok=True)
    layers_dir.mkdir(parents=True, exist_ok=True)

    # Remove stale numbered frame PNGs beyond current frame count if regenerating in place
    expected_pngs = {f"{s['fid']}.png" for s in IDLE_FRAME_SPECS}
    for old_png in frames_dir.glob("F*.png"):
        if old_png.name not in expected_pngs:
            old_png.unlink()

    results: list[dict[str, Any]] = []
    for spec in IDLE_FRAME_SPECS:
        art = compose_idle_frame(spec)
        fid = spec["fid"]
        art["frame"].save(frames_dir / f"{fid}.png")
        f_layer_dir = layers_dir / fid
        f_layer_dir.mkdir(parents=True, exist_ok=True)
        for lname, limg in art["layers"].items():
            limg.save(f_layer_dir / f"{lname}.png")
        results.append(art)

    manifest = write_manifest(out_dir, IDLE_FRAME_SPECS)
    if write_previews and preview_dir is not None:
        generate_previews(results, out_dir, preview_dir)

    checks = run_checks(results, out_dir, manifest)
    meta = {
        "id": "idle",
        "canonical_baseline": ["stone_cutting_v3", "stone_inspection_j3a"],
        "canvas_size": [CANVAS_W, CANVAS_H],
        "base_fps": BASE_FPS,
        "frame_count": len(results),
        "total_duration_ms": sum(int(s["duration_ms"]) for s in IDLE_FRAME_SPECS),
        "frames": [
            {
                "fid": s["fid"],
                "face": s["face"],
                "breath_dy": s["breath_dy"],
                "duration_ms": s["duration_ms"],
                "phase": s["phase"],
            }
            for s in IDLE_FRAME_SPECS
        ],
        "checks": checks,
    }
    (out_dir / "idle_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate canonical 480x280 Flork Idle animation.")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Output directory for idle assets")
    parser.add_argument("--preview-dir", type=Path, default=DEFAULT_PREVIEW_DIR, help="Output directory for preview sheets")
    parser.add_argument("--no-previews", action="store_true", help="Skip generating preview sheets and GIFs")
    args = parser.parse_args()

    meta = generate_idle(args.out_dir, args.preview_dir, write_previews=not args.no_previews)
    print(f"generated canonical idle: {meta['frame_count']} frames, {meta['total_duration_ms']} ms -> {args.out_dir}")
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
