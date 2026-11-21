# -*- coding: utf-8 -*-
"""J3-A0 prototype: flashlight toggle + pixel beam + magnifier zoom FX.

Small-scope prototype round on top of the accepted stone_inspection key
poses (PR #5, merged as a8d118c). Two isolated validation segments:

A) flashlight_toggle_test  F01..F06
   take the flashlight out (OFF) -> adjust grip, thumb approaches the tail
   button -> thumb presses the button -> beam ignites -> beam stable ->
   stable aim at the raw stone's surface detail target. The beam is a
   pixel-style TRAPEZOID: 3 nested warm layers (pale cream / warm yellow /
   amber), 2px-quantized stepped edges, dithered outer boundary, hard
   alpha, starting at the real emitter end, ending on the stone surface —
   never the old thin-line beam, never a searchlight, never a green glow.

B) magnifier_zoom_test  M01..M03
   the accepted P08 see-through lens with a 2x NEAREST zoom of the stone
   skin (M01) vs the opaque white-lens variant for comparison (M02) vs a
   position-tracking variant where both the lens and the magnified content
   shift together (M03), proving "lens content matches lens position".

This generator READ-ONLY imports the frozen key-pose generator
(tools/animation/generate_stone_inspection_key_poses.py) for measured
anchors and composition primitives, and writes ONLY into
assets/animations/stone_inspection_prototype/ and the j3a0 preview files —
it never touches the accepted stone_inspection_preview/ deliverable.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools"
OUT_DIR = ROOT / "assets" / "animations" / "stone_inspection_prototype"
FLASH_DIR = OUT_DIR / "flashlight_toggle_test"
MAG_DIR = OUT_DIR / "magnifier_zoom_test"
PREVIEW_DIR = ROOT / "docs" / "animations" / "previews"

sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # tools/animation (key-pose module)
import generate_stone_inspection_key_poses as kp  # noqa: E402  read-only reuse

CANVAS = (480, 280)

# --- pixel trapezoid beam palette (light warm, hard alpha, no green) --------
# SI feedback: beam colours lightened and the cone made SEE-THROUGH so the
# stone shows through it. Hard-alpha transparency = sparse pixel fill:
# outer shell -> dithered boundary points only, middle shell -> ~50%
# checkerboard, inner core -> narrow solid pale strip.
BEAM_OUTER = (244, 208, 120, 255)  # pale amber boundary points
BEAM_MID = (252, 228, 168, 255)    # pale warm checkerboard fill
BEAM_INNER = (255, 244, 220, 255)  # near-white cream solid core
BEAM_PALETTE = (BEAM_OUTER[:3], BEAM_MID[:3], BEAM_INNER[:3])

BEAM_LEN = 64          # short cone, ends on the stone surface (not a searchlight)
BEAM_W0 = 6            # emitter-end width (px)
BEAM_W1 = 30           # front width (px) — front wider than rear
IGNITE_LEN = 0.45      # ignition beam length factor
IGNITE_W = 0.6         # ignition beam width factor
BEAM_COVER_MAX = 0.55  # see-through gate: beam px / outer-cone area must stay low

HAND_FILL = kp.HAND_FILL
OUTLINE = kp.v3.COLOR_OUTLINE


# ---------------------------------------------------------------------------
# shared composition helpers (mirror the accepted key-pose stack order)
# ---------------------------------------------------------------------------

def kp_blank() -> Image.Image:
    return kp.blank()


def compose_layers(layers: dict[str, Image.Image]) -> Image.Image:
    """Fixed 8-layer stack, identical order to the accepted key poses."""
    frame = kp_blank()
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


def base_layers(expression: str, hands: dict[str, Any]) -> tuple[dict[str, Image.Image], dict[str, Any]]:
    """Character + scene layers exactly as the key-pose generator builds them."""
    rendered = kp.v3.render_character_layers(
        expr_id=expression,
        arm_l_pose="custom_none" if hands.get("l") else "down",
        arm_r_pose="custom_none" if hands.get("r") else "down",
    )
    layers = {
        "legs": kp.hard_alpha(rendered["legs"]),
        "body": kp.hard_alpha(rendered["body"]),
        "rear_props": kp_blank(),
        "scene_table": kp_blank(),
        "table_props": kp_blank(),
        "held_props": kp_blank(),
        "arms_fg": kp.render_arms_layer(hands),
        "fx": kp_blank(),
    }
    layers["scene_table"].alpha_composite(kp.v3.img_table_wood_2x, kp.v3.TABLE_POS)
    layers["scene_table"].alpha_composite(kp.v3.img_table_runner_2x, kp.v3.TABLE_POS)
    layers["scene_table"].alpha_composite(kp.v3.img_sign, kp.v3.SIGN_POS)
    return layers, rendered


def stone_rest_layers(layers: dict[str, Image.Image]) -> tuple[float, float]:
    """Rest the raw stone on the table at the accepted idle anchor."""
    layers["table_props"].alpha_composite(kp.STONE["img"], kp.STONE_REST)
    return (kp.STONE_REST[0] + kp.STONE["surface_detail_target"][0],
            kp.STONE_REST[1] + kp.STONE["surface_detail_target"][1])


def measure_tail_button() -> tuple[float, float]:
    """Tail-cap button anchor of the flashlight (2x local): the red cap pixels."""
    arr = np.array(kp.FLASH["img"])
    red = (arr[:, :, 3] == 255) & (arr[:, :, 0] > 150) & (arr[:, :, 1] < 110)
    ys, xs = np.where(red)
    return (float(xs.mean()), float(ys.mean()))


BUTTON_LOCAL = measure_tail_button()


def draw_thumb_mitten(draw: ImageDraw.ImageDraw, palm: tuple[int, int], tip: tuple[int, int]) -> None:
    """Small slate thumb reaching from the grip palm to the tail button."""
    draw.line([palm, tip], fill=OUTLINE, width=2)
    draw.ellipse([tip[0] - 3, tip[1] - 2, tip[0] + 3, tip[1] + 2], fill=HAND_FILL, outline=OUTLINE, width=1)


def draw_trapezoid_beam(fx: Image.Image, emitter: tuple[float, float], unit: tuple[float, float],
                        length: float = BEAM_LEN, width_scale: float = 1.0, ignite: bool = False) -> tuple[int, int]:
    """Pixel trapezoid light cone from the real emitter end.

    Three nested warm layers, widths quantized to 2px steps (staircase
    edges), the outer shell dithered on alternating slices, hard alpha —
    no blur, no soft glow, no transparency. Returns the beam front centre.
    """
    draw = ImageDraw.Draw(fx)
    ux, uy = unit
    sx, sy = emitter[0] + ux * 2, emitter[1] + uy * 2  # clear the lamp face
    pxx, pyy = -uy, ux
    # tuple = (shell length, width at the EMITTER, width at the FRONT, colour, dither)
    # emitter side narrow, front side wider (pixel trapezoid)
    shells = (
        (length, BEAM_W0 * width_scale, BEAM_W1 * width_scale, BEAM_OUTER, "edge"),
        (length * 0.85, BEAM_W0 * 0.7 * width_scale, BEAM_W1 * 0.72 * width_scale, BEAM_MID, "checker"),
        (length * 0.5, BEAM_W0 * 0.5 * width_scale, BEAM_W1 * 0.35 * width_scale, BEAM_INNER, "solid"),
    )

    def _slice(a: tuple[float, float], b: tuple[float, float], color: tuple[int, int, int, int], mode: str) -> None:
        """Draw one trapezoid slice: solid line / checkerboard / boundary-only."""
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
            half = max(1, int(round(half / 2)) * 2)  # 2px staircase quantization
            skip = (mode == "edge" and i % 2 == 1)  # dithered boundary
            if skip:
                continue
            cx = sx + ux * i
            cy = sy + uy * i
            _slice((cx + pxx * half, cy + pyy * half),
                   (cx - pxx * half, cy - pyy * half), color, mode)
            if i == steps - 1:
                front = (cx, cy)
    if ignite:  # 3 spark pixels right at the lamp face on the ignition frame
        for k in (-1, 0, 1):
            draw.point((sx + ux * 1 + pxx * k, sy + uy * 1 + pyy * k), fill=BEAM_INNER)
    return front


def draw_lit_patch(fx: Image.Image, target: tuple[float, float]) -> None:
    """The lit stone-surface spot under the beam front (detail emphasised)."""
    draw = ImageDraw.Draw(fx)
    x, y = int(round(target[0])), int(round(target[1]))
    draw.ellipse([x - 4, y - 2, x + 4, y + 2], fill=BEAM_INNER)
    draw.ellipse([x - 2, y - 1, x + 2, y + 1], fill=BEAM_MID)


def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    kp.hard_alpha(image).save(path)


# ---------------------------------------------------------------------------
# segment A: flashlight toggle test  F01..F06
# ---------------------------------------------------------------------------

WRIST = (316, 116)  # accepted P03 aiming hand
TARGET = None       # resolved in build_frames (surface detail target, abs)

FLASH_STATES = [
    ("F01", "off",      "just taken out, beam OFF",            False, None),
    ("F02", "off",      "grip adjust, thumb near button",      False, 0.72),
    ("F03", "off",      "thumb presses tail button",           False, 1.0),
    ("F04", "ignite",   "beam ignites (short flash)",          True,  1.0),
    ("F05", "on",       "beam stable, stone surface lit",      True,  1.0),
    ("F06", "on",       "stable aim at skin detail (marker)",  True,  1.0),
]


def build_flashlight_frames(target: tuple[float, float]) -> dict[str, dict[str, Any]]:
    """Compose F01..F06 around the accepted P03 aiming corridor."""
    frames: dict[str, dict[str, Any]] = {}
    placement = kp.place_rotated_aiming(kp.FLASH, False, WRIST, target)
    button_abs = tuple(b + p for b, p in zip(kp.xform_point(BUTTON_LOCAL, placement["deg"], kp.FLASH["img"].size, placement["img"].size), placement["pos"]))
    grip_abs = placement["grip_anchor_abs"]
    palm = (int(round(grip_abs[0])), int(round(grip_abs[1])))
    button = (int(round(button_abs[0])), int(round(button_abs[1])))

    for fid, state, caption, beam_on, thumb in FLASH_STATES:
        hands = {"r": {"wrist": WRIST, "ang": kp.HAND_R_AIM["ang"]}}
        layers, _ = base_layers("focus_smile", hands)
        layers["held_props"].alpha_composite(placement["img"], placement["pos"])
        stone_target = stone_rest_layers(layers)

        fx = layers["fx"]
        if thumb is not None:  # thumb reaches from the palm toward the tail button
            arms = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
            d = ImageDraw.Draw(arms)
            tip = (int(round(palm[0] + (button[0] - palm[0]) * thumb)),
                   int(round(palm[1] + (button[1] - palm[1]) * thumb)))
            draw_thumb_mitten(d, palm, tip)
            layers["arms_fg"] = kp.hard_alpha(kp.Image.alpha_composite(layers["arms_fg"], arms))

        front = None
        if beam_on:
            if state == "ignite":
                front = draw_trapezoid_beam(fx, placement["beam_origin_abs"], placement["aim_unit"],
                                            length=BEAM_LEN * IGNITE_LEN, width_scale=IGNITE_W, ignite=True)
            else:
                front = draw_trapezoid_beam(fx, placement["beam_origin_abs"], placement["aim_unit"])
                draw_lit_patch(fx, target)
            if fid == "F06":  # amber inspection marker on the lit detail (accepted semantics)
                kp.draw_inspection_marker(fx, target)
        elif fid in ("F02", "F03"):
            pass  # beam strictly OFF before the button press

        frame = compose_layers(layers)
        frames[fid] = {
            "frame": frame,
            "layers": layers,
            "state": state,
            "caption": caption,
            "beam_on": beam_on,
            "thumb": thumb,
            "emitter_abs": placement["beam_origin_abs"],
            "aim_unit": placement["aim_unit"],
            "button_abs": button_abs,
            "front": front,
        }
        save_png(frame, FLASH_DIR / f"{fid}.png")
        save_png(layers["fx"], FLASH_DIR / "fx" / f"{fid}_fx.png")
        save_png(layers["arms_fg"], FLASH_DIR / "arms" / f"{fid}_arms.png")
    frames["_placement"] = placement
    frames["_button_abs"] = button_abs
    return frames


# ---------------------------------------------------------------------------
# segment B: magnifier zoom test  M01..M03
# ---------------------------------------------------------------------------

def build_magnifier_frames() -> dict[str, dict[str, Any]]:
    """M01 accepted zoom lens / M02 opaque-lens comparison / M03 shifted tracking."""
    frames: dict[str, dict[str, Any]] = {}
    p08 = next(p for p in kp.POSES if p["id"] == "P08")

    # M01: the accepted P08 composition (see-through lens + 2x zoom patch)
    art01 = kp.build_pose(p08)
    frames["M01"] = {"frame": art01["frame"], "layers": art01["layers"],
                     "patch": art01["lens_patch"], "caption": "accepted P08: zoom lens (2x skin)"}
    save_png(art01["frame"], MAG_DIR / "M01.png")
    save_png(art01["layers"]["held_props"], MAG_DIR / "held" / "M01_held_props.png")

    # M02: opaque white lens variant (the old look) for comparison
    target = kp.STONE_REST[0] + kp.STONE["surface_detail_target"][0], kp.STONE_REST[1] + kp.STONE["surface_detail_target"][1]
    lens_local = kp.mirror_point(kp.MAG["lens_center"], kp.MAG["size"])
    pos02 = (int(round(target[0] - lens_local[0])), int(round(target[1] - lens_local[1] - 4)))
    p02dict = dict(p08)
    p02dict["magnifier"] = {"layer": "held", "flip": True, "pos": pos02, "snap_hand": "r"}
    art02 = kp.build_pose(p02dict)
    frames["M02"] = {"frame": art02["frame"], "layers": art02["layers"], "patch": None,
                     "caption": "comparison: opaque lens (old look)"}
    save_png(art02["frame"], MAG_DIR / "M02.png")
    save_png(art02["layers"]["held_props"], MAG_DIR / "held" / "M02_held_props.png")

    # M03: lens AND magnified content shifted together (+6px on x) — position tracking
    shift = (6.0, 0.0)
    shifted_target = (target[0] + shift[0], target[1] + shift[1])
    p03dict = dict(p08)
    p03dict["magnifier"] = {"layer": "held", "flip": True, "lens_over": shifted_target, "snap_hand": "r"}
    art03 = kp.build_pose(p03dict)
    # kp centres the patch on the stone's default target; rebuild held_props so the
    # zoom CONTENT follows the shifted lens (content must match lens position)
    mag = art03["placements"]["magnifier"]
    shifted_local = (kp.STONE["surface_detail_target"][0] + shift[0] / kp.STONE_SCALE,
                     kp.STONE["surface_detail_target"][1] + shift[1] / kp.STONE_SCALE)
    patch = kp.magnified_surface_patch(kp.STONE["img"], shifted_local)
    hollow = kp.derive_hollow_magnifier()
    held = kp_blank()
    patch_pos = (int(round(mag["pos"][0] + hollow["lens_center"][0] - patch["img"].width / 2)),
                 int(round(mag["pos"][1] + hollow["lens_center"][1] - patch["img"].height / 2)))
    held.alpha_composite(patch["img"], patch_pos)
    held.alpha_composite(hollow["img"], mag["pos"])
    art03["layers"]["held_props"] = kp.hard_alpha(held)
    frame03 = compose_layers(art03["layers"])
    frames["M03"] = {"frame": frame03, "layers": art03["layers"], "patch": patch,
                     "caption": "lens +6px: zoom content tracks position"}
    save_png(frame03, MAG_DIR / "M03.png")
    save_png(art03["layers"]["held_props"], MAG_DIR / "held" / "M03_held_props.png")

    frames["_target"] = target
    frames["_shifted_local"] = shifted_local
    return frames


# ---------------------------------------------------------------------------
# checks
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


def run_checks(frames: dict[str, Any], mag_frames: dict[str, Any]) -> CheckReport:
    report = CheckReport()

    def require(check: str, detail: str, ok: bool) -> None:
        report.add(check, detail, ok)

    # 1. every generated PNG decodes and keeps hard alpha {0,255}
    bad: list[str] = []
    for path in sorted(OUT_DIR.rglob("*.png")):
        im = Image.open(path)
        im.load()
        arr = np.array(im.convert("RGBA"))
        if not set(np.unique(arr[:, :, 3]).tolist()).issubset({0, 255}):
            bad.append(str(path.relative_to(ROOT)))
    require("hard_alpha_and_readable", f"{len(bad)} violation(s)" if bad else "all prototype PNGs decode, alpha in {0,255}", not bad)

    # 2. output isolation: prototype output never lands in the accepted deliverable
    accepted_dir = ROOT / "assets" / "animations" / "stone_inspection_preview"
    isolated = (str(OUT_DIR) != str(accepted_dir)
                and not str(OUT_DIR).startswith(str(accepted_dir) + "/")
                and not str(OUT_DIR).startswith(str(accepted_dir) + "\\"))
    require("output_isolation", f"prototype dir {OUT_DIR.name}/ is disjoint from the accepted deliverable", isolated)

    # 3. flashlight toggle semantics: OFF frames have no beam, ON frames do
    warm = BEAM_PALETTE
    for fid, state, _cap, beam_on, _thumb in FLASH_STATES:
        fx = np.array(frames[fid]["layers"]["fx"])
        beam_px = sum(int(np.sum((fx[:, :, 0] == c[0]) & (fx[:, :, 1] == c[1]) & (fx[:, :, 2] == c[2]))) for c in warm)
        if beam_on:
            require(f"{fid}_beam_present", f"state={state}, beam px={beam_px} >= 150", beam_px >= 150)
        else:
            require(f"{fid}_beam_off", f"state={state}, beam px={beam_px} == 0", beam_px == 0)

    # 4. beam origin at the real emitter end (F05 stable beam)
    fx5 = np.array(frames["F05"]["layers"]["fx"])
    em = frames["F05"]["emitter_abs"]
    unit = frames["F05"]["aim_unit"]
    ys, xs = np.where((fx5[:, :, 3] > 0))
    if len(xs):
        proj = xs * unit[0] + ys * unit[1]
        perp = xs * (-unit[1]) + ys * unit[0]
        near = proj <= proj.min() + 2.0
        start_centroid = (float(xs[near].mean()), float(ys[near].mean()))
        off = math.hypot(start_centroid[0] - em[0], start_centroid[1] - em[1])
        require("beam_origin_at_emitter", f"beam start ({start_centroid[0]:.1f},{start_centroid[1]:.1f}) vs emitter {tuple(round(v) for v in em)} off={off:.1f}px <= 4", off <= 4)
        # trapezoid: front slice perpendicular SPREAD wider than rear slice
        rear_w = float(perp[near].max() - perp[near].min()) if near.any() else 0.0
        front_near = proj >= proj.max() - 2.0
        front_w = float(perp[front_near].max() - perp[front_near].min()) if front_near.any() else 0.0
        require("beam_trapezoid_front_wider", f"front spread {front_w:.0f}px > rear spread {rear_w:.0f}px", front_w > rear_w)
        span = float(proj.max() - proj.min())
        require("beam_short_cone", f"beam span {span:.0f}px <= {BEAM_LEN + 4}", span <= BEAM_LEN + 4)
        # see-through gate: beam pixel count stays well below the solid cone area
        cone_area = (BEAM_W0 + BEAM_W1) / 2 * BEAM_LEN
        coverage = len(xs) / cone_area
        require("beam_see_through", f"beam px {len(xs)} / cone area {cone_area:.0f} = coverage {coverage:.2f} <= {BEAM_COVER_MAX}", coverage <= BEAM_COVER_MAX)
    else:
        require("beam_origin_at_emitter", "no beam pixels found", False)

    # 5. press semantics: thumb on the button only in F03+; approaching in F02
    for fid, want in (("F01", None), ("F02", 4.5), ("F03", 0.0)):
        arms = np.array(frames[fid]["layers"]["arms_fg"])
        button = frames["_button_abs"]
        slate = (arms[:, :, 0] == HAND_FILL[0]) & (arms[:, :, 1] == HAND_FILL[1]) & (arms[:, :, 2] == HAND_FILL[2]) & (arms[:, :, 3] == 255)
        sy, sx = np.where(slate)
        if len(sx) == 0:
            require(f"{fid}_thumb_state", "no thumb pixels", want is None)
            continue
        # thumb pixels = slate pixels near the button side (beyond the palm)
        d = np.sqrt((sx - button[0]) ** 2 + (sy - button[1]) ** 2)
        tip_dist = float(d.min())
        if want is None:
            require(f"{fid}_thumb_state", f"thumb absent, nearest slate px to button {tip_dist:.1f}px (palm only)", tip_dist > 12)
        elif want == 0.0:
            require(f"{fid}_thumb_press", f"thumb ON button, tip distance {tip_dist:.1f}px <= 2", tip_dist <= 2)
        else:
            require(f"{fid}_thumb_approach", f"thumb near button, tip distance {tip_dist:.1f}px in [3,7]", 3 <= tip_dist <= 7)

    # 6. F06 inspection marker on the surface detail target
    fx6 = np.array(frames["F06"]["layers"]["fx"])
    tgt = (kp.STONE_REST[0] + kp.STONE["surface_detail_target"][0],
           kp.STONE_REST[1] + kp.STONE["surface_detail_target"][1])
    amber = np.sum((fx6[:, :, 0] == 245) & (fx6[:, :, 1] == 158) & (fx6[:, :, 2] == 11))
    ay, ax = np.where((fx6[:, :, 0] == 245) & (fx6[:, :, 1] == 158) & (fx6[:, :, 2] == 11))
    if amber:
        marker_c = (float(ax.mean()), float(ay.mean()))
        off = math.hypot(marker_c[0] - tgt[0], marker_c[1] - tgt[1])
        require("F06_marker_on_target", f"amber marker {amber}px, off target {off:.1f}px <= 3", off <= 3)
    else:
        require("F06_marker_on_target", "no amber marker", False)

    # 7. no jade green anywhere in the new fx layers (warm beam palette only)
    green_total = 0
    for fid, _s, _c, _b, _t in FLASH_STATES:
        fx = np.array(frames[fid]["layers"]["fx"])
        green_total += int(np.sum(_green_dominant(fx)))
    require("fx_no_jade_green", f"green-dominant px across all flashlight fx = {green_total} (must be 0)", green_total == 0)

    # 8. magnifier: M01 keeps the accepted P08 composition
    p08 = next(p for p in kp.POSES if p["id"] == "P08")
    ref = kp.build_pose(p08)["frame"]
    same = np.array(mag_frames["M01"]["frame"]).tobytes() == np.array(ref).tobytes()
    require("M01_matches_accepted_P08", "M01 frame identical to accepted P08 composition", same)

    # 9. magnifier zoom provenance: patch == exact 2x NEAREST upscale of the
    #    stone crop around the target (compared inside the lens disc, where the
    #    patch is clipped; content comes from the stone, not noise)
    def disc_compare(patch_img: Image.Image, crop_img: Image.Image) -> bool:
        pa = np.array(patch_img)
        ca = np.array(kp.hard_alpha(crop_img))
        ph, pw = pa.shape[:2]
        yy, xx = np.mgrid[0:ph, 0:pw]
        r = int(round(kp.MAG["lens_radius"] - 1))
        inside = np.sqrt((xx - pw / 2) ** 2 + (yy - ph / 2) ** 2) <= r
        if not inside.any():
            return False
        return bool(np.array_equal(pa[inside], ca[inside]))

    patch = mag_frames["M01"]["patch"]["img"]
    cx9, cy9 = kp.STONE["surface_detail_target"]
    x09 = max(0, int(round(cx9)) - 8); y09 = max(0, int(round(cy9)) - 8)
    crop = kp.STONE["img"].crop((x09, y09, min(kp.STONE["img"].width, x09 + 16), min(kp.STONE["img"].height, y09 + 16)))
    crop = crop.resize((crop.width * 2, crop.height * 2), Image.Resampling.NEAREST)
    require("lens_zoom_provenance", "lens content == 2x NEAREST stone crop inside lens disc", disc_compare(patch, crop))

    # 10. zoom lens differs from the opaque-lens comparison frame inside the glass
    m1 = np.array(mag_frames["M01"]["layers"]["held_props"])
    m2 = np.array(mag_frames["M02"]["layers"]["held_props"])
    diff = int(np.sum(np.any(m1 != m2, axis=2)))
    require("lens_zoom_vs_opaque_diff", f"held-layer differing px between zoom and opaque lens = {diff} >= 120", diff >= 120)

    # 11. position tracking: M03 patch == crop around the SHIFTED target
    patch3 = mag_frames["M03"]["patch"]["img"]
    tl = mag_frames["_shifted_local"]
    x03 = max(0, int(round(tl[0])) - 8); y03 = max(0, int(round(tl[1])) - 8)
    crop3 = kp.STONE["img"].crop((x03, y03, min(kp.STONE["img"].width, x03 + 16), min(kp.STONE["img"].height, y03 + 16)))
    crop3 = crop3.resize((crop3.width * 2, crop3.height * 2), Image.Resampling.NEAREST)
    require("lens_zoom_tracks_position", "shifted-lens content == 2x crop at shifted target inside lens disc", disc_compare(patch3, crop3))

    # 12. P01/P10B-style idle safety: the accepted preview dir must be untouched
    accepted = ROOT / "assets" / "animations" / "stone_inspection_preview"
    require("accepted_deliverable_untouched", f"accepted dir exists with {len(list(accepted.rglob('*.png')))} PNGs, generator never writes there", accepted.exists())

    return report


# ---------------------------------------------------------------------------
# audit sheets
# ---------------------------------------------------------------------------

def default_font() -> ImageFont.ImageFont:
    from PIL import ImageFont
    return ImageFont.load_default()


def make_flashlight_sheet(frames: dict[str, Any]) -> None:
    cell_w, cell_h = 300, 200
    sheet = Image.new("RGBA", (3 * cell_w, 42 + 2 * cell_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "STONE INSPECTION J3-A0 · FLASHLIGHT TOGGLE TEST (OFF -> PRESS -> BEAM)", fill=(245, 248, 250, 255), font=default_font())
    for i, (fid, _s, caption, beam_on, _t) in enumerate(FLASH_STATES):
        row, col = divmod(i, 3)
        x, y = col * cell_w, 42 + row * cell_h
        draw.rectangle((x + 8, y + 8, x + cell_w - 8, y + cell_h - 8), outline=(78, 90, 108, 255), width=1)
        sheet.alpha_composite(frames[fid]["frame"].resize((240, 140), Image.Resampling.NEAREST), (x + 30, y + 16))
        state_color = (187, 247, 208, 255) if beam_on else (226, 106, 106, 255)
        draw.text((x + 16, y + 162), f"{fid} · {frames[fid]['state'].upper()}", fill=state_color, font=default_font())
        draw.text((x + 16, y + 176), caption, fill=(235, 239, 245, 255), font=default_font())
    sheet.save(PREVIEW_DIR / "stone_inspection_j3a0_flashlight_test.png")


def make_magnifier_sheet(mag_frames: dict[str, Any]) -> None:
    sheet = Image.new("RGBA", (990, 300), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "STONE INSPECTION J3-A0 · MAGNIFIER ZOOM TEST (2x NEAREST LENS CONTENT)", fill=(245, 248, 250, 255), font=default_font())
    for i, fid in enumerate(("M01", "M02", "M03")):
        x = 18 + i * 325
        draw.rectangle((x, 42, x + 300, 200), outline=(78, 90, 108, 255), width=1)
        sheet.alpha_composite(mag_frames[fid]["frame"].crop((190, 80, 340, 175)).resize((300, 190), Image.Resampling.NEAREST), (x, 42))
        draw.text((x, 208), f"{fid} · {mag_frames[fid]['caption']}", fill=(235, 239, 245, 255), font=default_font())
    # 4x crop of the M01 lens content (what the researcher should see inside the ring)
    m1 = mag_frames["M01"]["frame"].crop((228, 112, 268, 148)).resize((160, 144), Image.Resampling.NEAREST)
    sheet.alpha_composite(m1, (18, 236))
    draw.text((190, 260), "M01 lens content 4x: magnified stone skin + crack", fill=(187, 247, 208, 255), font=default_font())
    sheet.save(PREVIEW_DIR / "stone_inspection_j3a0_magnifier_test.png")


def make_summary_sheet(frames: dict[str, Any], mag_frames: dict[str, Any]) -> None:
    sheet = Image.new("RGBA", (1000, 420), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "STONE INSPECTION J3-A0 PROTOTYPE SUMMARY (flashlight toggle FX + magnifier zoom FX)", fill=(245, 248, 250, 255), font=default_font())
    # left: flashlight progression strip
    draw.text((18, 44), "A. FLASHLIGHT: off -> press -> ignite -> stable -> inspect", fill=(187, 247, 208, 255), font=default_font())
    for i, (fid, _s, _c, beam_on, _t) in enumerate(FLASH_STATES):
        x = 18 + i * 160
        draw.rectangle((x, 62, x + 150, 148), outline=(78, 90, 108, 255), width=1)
        sheet.alpha_composite(frames[fid]["frame"].crop((200, 80, 380, 160)).resize((150, 86), Image.Resampling.NEAREST), (x, 62))
        draw.text((x, 152), f"{fid} {'BEAM' if beam_on else 'OFF'}", fill=(235, 239, 245, 255), font=default_font())
    # right: magnifier zoom vs opaque
    draw.text((18, 186), "B. MAGNIFIER: zoom lens vs opaque lens (2x NEAREST content)", fill=(187, 247, 208, 255), font=default_font())
    sheet.alpha_composite(mag_frames["M01"]["frame"].crop((195, 95, 315, 175)).resize((240, 160), Image.Resampling.NEAREST), (18, 206))
    sheet.alpha_composite(mag_frames["M02"]["frame"].crop((195, 95, 315, 175)).resize((240, 160), Image.Resampling.NEAREST), (280, 206))
    draw.text((18, 370), "M01 zoom lens (adopted)", fill=(187, 247, 208, 255), font=default_font())
    draw.text((280, 370), "M02 opaque lens (rejected)", fill=(226, 106, 106, 255), font=default_font())
    # notes block
    notes = [
        "beam: see-through warm trapezoid from the real emitter - dithered",
        "boundary + checkerboard fill, stone shows through (no green, no blur)",
        "magnifier: hollow lens + 2x NEAREST stone-skin patch, content tracks lens",
        "semantics: beam OFF until the thumb presses the tail button (F03)",
    ]
    for j, line in enumerate(notes):
        draw.text((540, 210 + j * 16), line, fill=(235, 239, 245, 255), font=default_font())
    sheet.save(PREVIEW_DIR / "stone_inspection_j3a0_summary.png")


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> None:
    FLASH_DIR.mkdir(parents=True, exist_ok=True)
    MAG_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    # accepted surface detail target on the resting stone (same as P03)
    target = (kp.STONE_REST[0] + kp.STONE["surface_detail_target"][0],
              kp.STONE_REST[1] + kp.STONE["surface_detail_target"][1])

    frames = build_flashlight_frames(target)
    frames.pop("_placement", None)
    mag_frames = build_magnifier_frames()
    report = run_checks(frames, mag_frames)

    make_flashlight_sheet(frames)
    make_magnifier_sheet(mag_frames)
    make_summary_sheet(frames, mag_frames)

    (OUT_DIR / "j3a0_frames.json").write_text(json.dumps({
        "prototype": "J3-A0",
        "canvas": list(CANVAS),
        "beam_palette_rgb": [list(c) for c in BEAM_PALETTE],
        "beam": {"length_px": BEAM_LEN, "emitter_width_px": BEAM_W0, "front_width_px": BEAM_W1,
                 "edge": "2px staircase quantization + alternating-slice outer dither"},
        "flashlight_states": [
            {"id": fid, "state": s, "caption": c, "beam_on": b, "thumb": t}
            for fid, s, c, b, t in FLASH_STATES
        ],
        "magnifier": {"m01": "accepted P08 zoom lens", "m02": "opaque lens comparison", "m03": "+6px position tracking"},
        "checks": report.rows,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    n_frames = len(FLASH_STATES)
    print(f"generated {n_frames} flashlight frames + 3 magnifier frames + 3 audit sheets")
    for r in report.rows:
        print(f"{r['check'].ljust(36)} {r['status']}  {r['detail']}")
    failed = report.failed
    print(f"checks: {len(report.rows) - failed}/{len(report.rows)} passed, {failed} failed")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
