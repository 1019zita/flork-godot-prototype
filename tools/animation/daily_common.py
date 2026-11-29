# -*- coding: utf-8 -*-
"""Shared character transforms, walking/sitting legs, Z-order composition, and preview helpers
for Phase J5A daily loop actions (`idle_peek_around`, `greet_customer`, `idle_lean_whistle`, `idle_stool_thinker`).

Never modifies locked character masters or any protected directory.
"""

from __future__ import annotations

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

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_flork_expression_atlas as atlas  # noqa: E402
import build_stone_cutting_v3 as v3  # noqa: E402
import crafting_common as cc  # noqa: E402
import generate_idle as idle_gen  # noqa: E402
import stone_inspection_common as kp  # noqa: E402

CANVAS_W = v3.CANVAS_W  # 480
CANVAS_H = v3.CANVAS_H  # 280
SIGN_BOTTOM_Y = v3.SIGN_POS[1] + v3.img_sign.height  # 174 + 56 = 230


def _shift_eyes(base_im: Image.Image, dx: int, dy: int = 0) -> Image.Image:
    im = idle_gen._clear_eyes_only(base_im)
    dr = ImageDraw.Draw(im)
    atlas.draw_eye_dot(dr, 80 + dx, 41 + dy)
    atlas.draw_eye_dot(dr, 106 + dx, 41 + dy)
    return atlas.enforce_hard_alpha(im)


def _draw_curved_closed_smile(base_im: Image.Image, eye_dx: int = 0, eye_dy: int = 0, sag: float = 2.6) -> Image.Image:
    im = atlas.clear_closed_mouth_face(base_im, clear_eyes=True)
    dr = ImageDraw.Draw(im)
    p0 = (117.0, 47.0)
    p1 = (92.0, 47.0 + sag)
    p2 = (67.0, 46.0)
    pts = []
    n_steps = 24
    for i in range(n_steps + 1):
        t = i / n_steps
        px = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        py = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((int(round(px)), int(round(py))))
    dr.line(pts, fill=atlas.COLOR_OUTLINE, width=3, joint="curve")
    atlas.draw_eye_dot(dr, 80 + eye_dx, 41 + eye_dy)
    atlas.draw_eye_dot(dr, 106 + eye_dx, 41 + eye_dy)
    return atlas.enforce_hard_alpha(im)


def _draw_whistle_face(base_im: Image.Image, eye_mode: str = "dot_up") -> Image.Image:
    im = atlas.clear_closed_mouth_face(base_im, clear_eyes=True)
    dr = ImageDraw.Draw(im)
    # Right contour stays unbroken at x=117; small crisp circular whistle 'o' near front-right
    cx, cy = 104, 48
    dr.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=atlas.COLOR_OUTLINE)
    dr.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=atlas.COLOR_BODY)
    if eye_mode == "happy_arc":
        atlas.draw_eye_arc(dr, 80, 40, inverted=False)
        atlas.draw_eye_arc(dr, 106, 40, inverted=False)
    else:
        atlas.draw_eye_dot(dr, 81, 40)
        atlas.draw_eye_dot(dr, 107, 40)
    return atlas.enforce_hard_alpha(im)


def _draw_thinker_face(base_im: Image.Image) -> Image.Image:
    im = idle_gen._clear_eyes_only(base_im)
    dr = ImageDraw.Draw(im)
    # Calm closed eyes (same horizontal eyelid anchor as blink_closed)
    dr.rectangle([77, 42, 84, 43], fill=atlas.COLOR_OUTLINE)
    dr.rectangle([103, 42, 110, 43], fill=atlas.COLOR_OUTLINE)
    return atlas.enforce_hard_alpha(im)


def render_daily_face_160(face: str) -> Image.Image:
    """Return a strict 160x160 C-strict Flork face variant without altering locked source PNGs."""
    base = atlas.get_base_flork()
    if face == "neutral":
        return base
    if face == "look_left":
        return _shift_eyes(base, dx=-3, dy=0)
    if face == "look_far_left":
        return _shift_eyes(base, dx=-4, dy=0)
    if face == "look_right":
        return _shift_eyes(base, dx=3, dy=0)
    if face == "look_far_right":
        return _shift_eyes(base, dx=4, dy=0)
    if face == "look_left_smile":
        return _draw_curved_closed_smile(base, eye_dx=-3, eye_dy=0, sag=3.0)
    if face == "look_right_smile":
        return _draw_curved_closed_smile(base, eye_dx=3, eye_dy=0, sag=3.0)
    if face == "soft_smile":
        return _draw_curved_closed_smile(base, eye_dx=0, eye_dy=0, sag=3.0)
    if face == "whistle":
        return _draw_whistle_face(base, eye_mode="dot_up")
    if face == "whistle_happy":
        return _draw_whistle_face(base, eye_mode="happy_arc")
    if face == "thinker_closed":
        return _draw_thinker_face(base)
    return cc.render_face_160(face)


def _apply_upper_lean_shear(body_160: Image.Image, lean_top_dx: float) -> Image.Image:
    """Shift upper torso and head (y < 111) uniformly horizontally so 3px outlines stay razor-crisp.

    Returns pixel-identical copy when lean_top_dx == 0.
    """
    dx = int(round(lean_top_dx))
    if dx == 0:
        return body_160
    src = np.array(body_160, dtype=np.uint8)
    dst = np.zeros_like(src)
    if dx > 0:
        if dx < 160:
            dst[:111, dx:] = src[:111, : 160 - dx]
    else:
        sdx = -dx
        if sdx < 160:
            dst[:111, : 160 - sdx] = src[:111, sdx:]
    return Image.fromarray(dst, mode="RGBA")


def _render_custom_legs_160(
    leg_pose: str,
    step_l: tuple[float, float] = (0.0, 0.0),
    step_r: tuple[float, float] = (0.0, 0.0),
) -> Image.Image:
    """Render 160x160 custom stick legs (step / walk / lean_crossed / sit) matching locked 3px style."""
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    hip_l = (65, 114)
    hip_r = (97, 114)

    if leg_pose == "step":
        # Default feet in 160x160: left x=59..66 y=143, right x=101..109 y=143
        foot_lx = int(round(60 + step_l[0]))
        foot_ly = int(round(143 + step_l[1]))
        foot_rx = int(round(101 + step_r[0]))
        foot_ry = int(round(143 + step_r[1]))
        knee_l = ((hip_l[0] + foot_lx) // 2 - (1 if step_l[1] < 0 else 0), (hip_l[1] + foot_ly) // 2)
        knee_r = ((hip_r[0] + foot_rx) // 2 + (1 if step_r[1] < 0 else 0), (hip_r[1] + foot_ry) // 2)
        for p1, p2 in ((hip_l, knee_l), (knee_l, (foot_lx, foot_ly)), (hip_r, knee_r), (knee_r, (foot_rx, foot_ry))):
            dr.line([p1, p2], fill=atlas.COLOR_OUTLINE, width=3)
        dr.rectangle([foot_lx, foot_ly - 1, foot_lx + 6, foot_ly], fill=atlas.COLOR_OUTLINE)
        dr.rectangle([foot_rx, foot_ry - 1, foot_rx + 7, foot_ry], fill=atlas.COLOR_OUTLINE)
    elif leg_pose == "sit":
        # Seated vertical shins visible below table skirt (thighs stay clipped behind table skirt)
        for hx, fx in ((66, 66), (96, 96)):
            dr.line([(hx, 114), (fx, 143)], fill=atlas.COLOR_OUTLINE, width=3)
            dr.rectangle([fx, 142, fx + 7, 143], fill=atlas.COLOR_OUTLINE)
    elif leg_pose == "lean_crossed":
        # Upright support leg (left) + relaxed ankle-crossed leg (right) leaning at table corner
        foot_l = (66, 143)
        knee_l = (66, 129)
        knee_r = (86, 128)
        foot_r = (62, 141)
        for p1, p2 in ((hip_l, knee_l), (knee_l, foot_l), (hip_r, knee_r), (knee_r, foot_r)):
            dr.line([p1, p2], fill=atlas.COLOR_OUTLINE, width=3)
        dr.rectangle([foot_l[0], foot_l[1] - 1, foot_l[0] + 7, foot_l[1]], fill=atlas.COLOR_OUTLINE)
        dr.rectangle([foot_r[0] - 5, foot_r[1] - 1, foot_r[0] + 1, foot_r[1]], fill=atlas.COLOR_OUTLINE)
    else:
        raise ValueError(f"Unknown custom leg_pose: {leg_pose}")
    return atlas.enforce_hard_alpha(im)


def render_daily_character(
    face: str = "neutral",
    base_x: int = v3.FLORK_BASE_X,
    feet_y: int = v3.FLORK_FEET_Y,
    crouch_y: int = 0,
    lean_top_dx: float = 0.0,
    strip_l: bool = False,
    strip_r: bool = False,
    leg_pose: str = "idle",
    step_l: tuple[float, float] = (0.0, 0.0),
    step_r: tuple[float, float] = (0.0, 0.0),
    clip_torso_behind: bool = True,
) -> dict[str, Any]:
    """Render positioned body/legs layers and exact shoulder anchors in 480x280 space."""
    char_160 = render_daily_face_160(face)
    body_160, legs_idle_160 = v3._strip_original_limbs(char_160, strip_left_arm=strip_l, strip_right_arm=strip_r)
    # Preserve the curved bottom torso contour (rows 111..114) across all planes;
    # table column clipping in behind-table plane wipes y >= TORSO_CLIP_Y only within x=152..407.
    c_arr = np.array(char_160, dtype=np.uint8)
    b_full = np.array(body_160, dtype=np.uint8)
    b_full[111:115, :, :] = c_arr[111:115, :, :]
    body_160 = Image.fromarray(b_full, mode="RGBA")
    body_160 = _apply_upper_lean_shear(body_160, lean_top_dx)
    legs_160 = legs_idle_160 if leg_pose == "idle" else _render_custom_legs_160(leg_pose, step_l, step_r)

    scale = v3.FLORK_SCALE
    tw = int(round(160 * scale))
    th = int(round(160 * scale))
    body_scaled = body_160.resize((tw, th), Image.Resampling.NEAREST)
    legs_scaled = legs_160.resize((tw, th), Image.Resampling.NEAREST)

    offset_x = int(base_x) - tw // 2
    legs_offset_y = int(feet_y) - int(round(144 * scale))
    body_offset_y = legs_offset_y + int(crouch_y)

    legs_layer = kp.blank()
    legs_layer.alpha_composite(legs_scaled, (offset_x, legs_offset_y))

    body_layer = kp.blank()
    body_layer.alpha_composite(body_scaled, (offset_x, body_offset_y))
    if clip_torso_behind:
        b_arr = np.array(body_layer, dtype=np.uint8)
        tx0 = v3.TABLE_POS[0]
        tx1 = tx0 + 256
        b_arr[v3.TORSO_CLIP_Y :, tx0:tx1, :] = 0
        body_layer = Image.fromarray(b_arr, mode="RGBA")

    # Uniform torso horizontal shift matches _apply_upper_lean_shear(dx) scaled by FLORK_SCALE
    shoulder_lean_px = int(round(int(round(lean_top_dx)) * scale)) if abs(lean_top_dx) > 1e-6 else 0
    shoulder_l = (offset_x + int(round(50 * scale)) + shoulder_lean_px, body_offset_y + int(round(62 * scale)))
    shoulder_r = (offset_x + int(round(111 * scale)) + shoulder_lean_px, body_offset_y + int(round(62 * scale)))
    return {
        "body": kp.hard_alpha(body_layer),
        "legs": kp.hard_alpha(legs_layer),
        "shoulder_l": shoulder_l,
        "shoulder_r": shoulder_r,
    }


def compose_daily_frame(
    char_res: dict[str, Any],
    plane: str = "behind",
    feet_y: int = v3.FLORK_FEET_Y,
    rear_props: Image.Image | None = None,
    table_props: Image.Image | None = None,
    held_props: Image.Image | None = None,
    arms_fg: Image.Image | None = None,
    fx_layer: Image.Image | None = None,
    stool_layer_override: Image.Image | None = None,
    fx_before_arms: bool = False,
) -> dict[str, Any]:
    """Compose 480x280 daily animation frame respecting Z-order rules for behind-table and front planes."""
    rear_props = kp.blank() if rear_props is None else kp.hard_alpha(rear_props)
    table_props = kp.blank() if table_props is None else kp.hard_alpha(table_props)
    held_props = kp.blank() if held_props is None else kp.hard_alpha(held_props)
    arms_fg = kp.blank() if arms_fg is None else kp.hard_alpha(arms_fg)
    fx_layer = kp.blank() if fx_layer is None else kp.hard_alpha(fx_layer)

    if stool_layer_override is not None:
        stool_layer = kp.hard_alpha(stool_layer_override)
    else:
        stool_layer = kp.blank()
        stool_layer.alpha_composite(v3.img_stool_2x, v3.STOOL_POS)

    table_only = kp.blank()
    table_only.alpha_composite(v3.img_table_wood_2x, v3.TABLE_POS)
    table_only.alpha_composite(v3.img_table_runner_2x, v3.TABLE_POS)

    sign_layer = kp.blank()
    sign_layer.alpha_composite(v3.img_sign, v3.SIGN_POS)

    scene_table_layer = kp.blank()
    scene_table_layer.alpha_composite(table_only)
    scene_table_layer.alpha_composite(sign_layer)

    r_arr = np.array(rear_props, dtype=np.uint8)
    if plane == "behind":
        r_arr[v3.TORSO_CLIP_Y:, :, :] = 0
    rear_clipped = Image.fromarray(r_arr, mode="RGBA")

    body_layer = char_res["body"]
    legs_layer = char_res["legs"]

    frame = kp.blank()
    if plane == "behind":
        frame.alpha_composite(stool_layer)
        frame.alpha_composite(legs_layer)
        frame.alpha_composite(body_layer)
        frame.alpha_composite(rear_clipped)
        frame.alpha_composite(scene_table_layer)
        frame.alpha_composite(table_props)
        frame.alpha_composite(held_props)
        if fx_before_arms:
            frame.alpha_composite(fx_layer)
            frame.alpha_composite(arms_fg)
        else:
            frame.alpha_composite(arms_fg)
            frame.alpha_composite(fx_layer)
    elif plane == "front":
        frame.alpha_composite(stool_layer)
        frame.alpha_composite(table_only)
        frame.alpha_composite(rear_clipped)
        frame.alpha_composite(table_props)
        # Depth order with floor sign depends on character feet_y vs SIGN_BOTTOM_Y (230)
        if feet_y >= SIGN_BOTTOM_Y:
            frame.alpha_composite(sign_layer)
        frame.alpha_composite(legs_layer)
        frame.alpha_composite(body_layer)
        frame.alpha_composite(held_props)
        if fx_before_arms:
            frame.alpha_composite(fx_layer)
            frame.alpha_composite(arms_fg)
        else:
            frame.alpha_composite(arms_fg)
            frame.alpha_composite(fx_layer)
        if feet_y < SIGN_BOTTOM_Y:
            frame.alpha_composite(sign_layer)
    else:
        raise ValueError(f"Unsupported plane: {plane}")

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


def _load_font(size: int) -> ImageFont.ImageFont:
    for candidate in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\segoeui.ttf"):
        if Path(candidate).is_file():
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                pass
    return ImageFont.load_default()


def save_and_preview_animation(
    anim_id: str,
    display_name: str,
    description: str,
    hotkey: str,
    order: int,
    results: list[dict[str, Any]],
    out_dir: Path,
    preview_dir: Path | None,
    write_previews: bool,
    zoom_indices: list[int],
    zoom_box: tuple[int, int, int, int],
    zoom_title: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    frames_dir = out_dir / "frames"
    layers_dir = out_dir / "layers"
    frames_dir.mkdir(parents=True, exist_ok=True)
    layers_dir.mkdir(parents=True, exist_ok=True)
    (layers_dir / ".gdignore").write_text("", encoding="utf-8")

    expected_pngs = {f"{r['spec']['fid']}.png" for r in results}
    for old_png in frames_dir.glob("F*.png"):
        if old_png.name not in expected_pngs:
            old_png.unlink()

    for r in results:
        fid = r["spec"]["fid"]
        r["frame"].save(frames_dir / f"{fid}.png")
        f_layer_dir = layers_dir / fid
        f_layer_dir.mkdir(parents=True, exist_ok=True)
        for lname, limg in r["layers"].items():
            limg.save(f_layer_dir / f"{lname}.png")

    durations = [int(r["spec"]["duration_ms"]) for r in results]
    total_ms = sum(durations)
    manifest = {
        "schema_version": "1.0",
        "id": anim_id,
        "display_name": display_name,
        "description": description,
        "playback_mode": "one_shot",
        "base_fps": 8,
        "priority": 10,
        "interruptible": True,
        "on_complete": "idle",
        "canvas_size": [CANVAS_W, CANVAS_H],
        "logical_size": [CANVAS_W, CANVAS_H],
        "anchor": "bottom_center",
        "trigger": {
            "type": "manual",
            "hotkey": hotkey,
            "ui_visible": True,
            "order": order,
        },
        "frames": [
            {
                "file": f"frames/{r['spec']['fid']}.png",
                "duration_ms": int(r["spec"]["duration_ms"]),
                "phase": r["spec"]["phase"],
                "events": r["spec"].get("events", []),
            }
            for r in results
        ],
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    if write_previews and preview_dir is not None:
        preview_dir.mkdir(parents=True, exist_ok=True)
        font_title = _load_font(16)
        font_sub = _load_font(11)

        gif_frames = []
        for r in results:
            bg = Image.new("RGBA", (CANVAS_W, CANVAS_H), (241, 245, 249, 255))
            bg.alpha_composite(r["frame"])
            gif_frames.append(bg.convert("RGB").quantize(colors=96, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE))
        for gp in (out_dir / f"{anim_id}_preview.gif", preview_dir / f"{anim_id}_preview.gif"):
            gif_frames[0].save(
                gp,
                save_all=True,
                append_images=gif_frames[1:],
                duration=durations,
                loop=0,
                disposal=2,
            )

        cols = 5
        rows = math.ceil(len(results) / cols)
        pad = 14
        label_h = 24
        header_h = 46
        w1 = pad + cols * (CANVAS_W + pad)
        h1 = header_h + rows * (CANVAS_H + label_h + pad) + pad
        sheet_1x = Image.new("RGBA", (w1, h1), (24, 28, 36, 255))
        dr1 = ImageDraw.Draw(sheet_1x)
        dr1.text(
            (pad, 13),
            f"FLORK {anim_id.upper()} — 1x NATIVE 480x280 ({len(results)} frames / {total_ms} ms)",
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
        sheet_1x.save(preview_dir / f"{anim_id}_contact_sheet_1x.png")

        cw = (zoom_box[2] - zoom_box[0]) * 2
        ch = (zoom_box[3] - zoom_box[1]) * 2
        z_cols = 4
        z_rows = math.ceil(len(zoom_indices) / z_cols)
        zw = pad + z_cols * (cw + pad)
        zh = header_h + z_rows * (ch + label_h + pad) + pad
        sheet_2x = Image.new("RGBA", (zw, zh), (24, 28, 36, 255))
        dr2 = ImageDraw.Draw(sheet_2x)
        dr2.text((pad, 13), zoom_title, fill=(248, 250, 252, 255), font=font_title)
        for slot, ridx in enumerate(zoom_indices):
            r = results[ridx]
            s = r["spec"]
            row, col = divmod(slot, z_cols)
            x = pad + col * (cw + pad)
            y = header_h + row * (ch + label_h + pad)
            dr2.rectangle([x, y, x + cw, y + ch], fill=(241, 245, 249, 255), outline=(71, 85, 105, 255), width=1)
            patch = r["frame"].crop(zoom_box).resize((cw, ch), Image.Resampling.NEAREST)
            sheet_2x.alpha_composite(patch, (x, y))
            dr2.text(
                (x + 4, y + ch + 4),
                f"{s['fid']} [{s['phase']}] {s['face']}",
                fill=(203, 213, 225, 255),
                font=font_sub,
            )
        sheet_2x.save(preview_dir / f"{anim_id}_zoom_2x.png")

    meta = {
        "id": anim_id,
        "canvas_size": [CANVAS_W, CANVAS_H],
        "base_fps": 8,
        "frame_count": len(results),
        "total_duration_ms": total_ms,
        "frame_hashes": {
            r["spec"]["fid"]: hashlib.sha256((frames_dir / f"{r['spec']['fid']}.png").read_bytes()).hexdigest()
            for r in results
        },
        "frames": [r["meta"] for r in results],
    }
    (out_dir / f"{anim_id}_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest, meta


def common_qa_checks(
    anim_id: str,
    results: list[dict[str, Any]],
    out_dir: Path,
    manifest: dict[str, Any],
    stool_static: bool = True,
) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []

    def add(name: str, detail: str, ok: bool) -> None:
        checks.append({"check": name, "detail": detail, "status": "PASS" if ok else "FAIL"})

    bad_alpha = []
    edge_hits = []
    for r in results:
        fid = r["spec"]["fid"]
        p = out_dir / "frames" / f"{fid}.png"
        arr = np.array(Image.open(p).convert("RGBA"))
        if arr.shape[:2] != (CANVAS_H, CANVAS_W) or not set(np.unique(arr[:, :, 3]).tolist()).issubset({0, 255}):
            bad_alpha.append(fid)
        # Check character layers (body + legs + arms_fg) never touch canvas border x=0, x=479, y=0, y=279
        for lname in ("body", "legs", "arms_fg"):
            la = np.array(r["layers"][lname])[:, :, 3] > 0
            if la[0, :].any() or la[-1, :].any() or la[:, 0].any() or la[:, -1].any():
                edge_hits.append(f"{fid}:{lname}")
    add("hard_alpha_480x280", f"{len(results)} frames, bad={bad_alpha or 'none'}", not bad_alpha)
    add("character_inside_canvas_margins", f"border hits={edge_hits or 'none'}", not edge_hits)

    ref_table = np.array(results[0]["layers"]["scene_table"])
    ref_stool = np.array(results[0]["layers"]["stool"])
    table_drift = []
    stool_drift = []
    torso_leaks = []
    for r in results:
        fid = r["spec"]["fid"]
        if not np.array_equal(np.array(r["layers"]["scene_table"]), ref_table):
            table_drift.append(fid)
        if stool_static and not np.array_equal(np.array(r["layers"]["stool"]), ref_stool):
            stool_drift.append(fid)
        if r["meta"].get("plane", "behind") == "behind":
            tx0 = v3.TABLE_POS[0]
            tx1 = tx0 + 256
            if int((np.array(r["layers"]["body"])[v3.TORSO_CLIP_Y:, tx0:tx1, 3] > 0).sum()) > 0:
                torso_leaks.append(fid)
    add("table_zero_drift", f"drift={table_drift or 'none'}", not table_drift)
    if stool_static:
        add("stool_zero_drift", f"drift={stool_drift or 'none'}", not stool_drift)
    add("behind_torso_under_table_clean", f"leaks={torso_leaks or 'none'}", not torso_leaks)

    idle_f01 = (ROOT / "assets/animations/idle/frames/F001.png").read_bytes()
    end_bytes = (out_dir / "frames" / f"{results[-1]['spec']['fid']}.png").read_bytes()
    add("idle_handoff_byte_identical", f"{results[-1]['spec']['fid']} == idle/F001.png", end_bytes == idle_f01)

    frames = manifest.get("frames", [])
    m_ok = (
        manifest.get("id") == anim_id
        and manifest.get("playback_mode") == "one_shot"
        and manifest.get("on_complete") == "idle"
        and manifest.get("canvas_size") == [CANVAS_W, CANVAS_H]
        and manifest.get("logical_size") == [CANVAS_W, CANVAS_H]
        and manifest.get("anchor") == "bottom_center"
        and len(frames) == len(results)
        and all((out_dir / fr["file"]).is_file() and int(fr["duration_ms"]) > 0 for fr in frames)
    )
    add("manifest_registry_contract", f"{len(frames)} frames, {sum(int(fr['duration_ms']) for fr in frames)}ms", m_ok)
    return checks
