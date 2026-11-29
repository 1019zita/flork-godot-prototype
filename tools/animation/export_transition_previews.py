# -*- coding: utf-8 -*-
"""Reproducible offline transition preview GIF exporter.

Reads animation `manifest.json` files directly in complete frame order using
exact `duration_ms` values (never skipping middle segments), optionally
coalesces consecutive byte-identical frames within the same animation while
preserving their exact summed duration, and applies cumulative centisecond
quantization so GIF timing does not drift from the manifest total duration.

Every rendered frame stamps:
  - `[OFFLINE 1x]` label (explicitly distinguishing offline composited previews
    from live Windows desktop GUI captures)
  - Source animation ID
  - Source frame number or merged range (e.g. `F004-F008/012`)
  - Exact manifest duration and quantized GIF centisecond delay
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ANIM_DIR = ROOT / "assets" / "animations"
DEFAULT_OUT_DIR = ROOT / "docs" / "animations" / "previews"

BG_COLOR = (36, 42, 52, 255)
BAR_COLOR = (20, 24, 32, 255)
BAR_HEIGHT = 24
TEXT_MAIN = (240, 244, 248, 255)
TEXT_ACCENT = (160, 232, 196, 255)
TEXT_TAG = (252, 211, 77, 255)


@dataclass
class SourceFrame:
    anim_id: str
    frame_index: int
    total_frames: int
    rel_file: str
    duration_ms: int
    sha256: str
    path: Path


@dataclass
class CoalescedFrame:
    anim_id: str
    start_index: int
    end_index: int
    total_frames: int
    duration_ms: int
    path: Path
    gif_delay_cs: int = 0

    @property
    def frame_range_label(self) -> str:
        if self.start_index == self.end_index:
            return f"F{self.start_index:03d}/{self.total_frames:03d}"
        return f"F{self.start_index:03d}-F{self.end_index:03d}/{self.total_frames:03d}"


def load_manifest_frames(anim_id: str, anim_root: Path = ANIM_DIR) -> list[SourceFrame]:
    """Load every frame entry from `<anim_root>/<anim_id>/manifest.json` in exact order."""
    mdir = anim_root / anim_id
    mpath = mdir / "manifest.json"
    if not mpath.is_file():
        raise FileNotFoundError(f"Missing manifest: {mpath}")
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    raw_frames = manifest.get("frames")
    if not isinstance(raw_frames, list) or not raw_frames:
        raise ValueError(f"Invalid or empty frames in {mpath}")

    total = len(raw_frames)
    out: list[SourceFrame] = []
    for idx, fr in enumerate(raw_frames, start=1):
        rel = str(fr["file"]).replace("\\", "/")
        fpath = (mdir / rel).resolve()
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing frame PNG {fpath} referenced by {mpath}")
        dur = int(round(float(fr["duration_ms"])))
        if dur <= 0:
            raise ValueError(f"Non-positive duration_ms={dur} at {anim_id} frame {idx}")
        digest = hashlib.sha256(fpath.read_bytes()).hexdigest()
        out.append(
            SourceFrame(
                anim_id=anim_id,
                frame_index=idx,
                total_frames=total,
                rel_file=rel,
                duration_ms=dur,
                sha256=digest,
                path=fpath,
            )
        )
    return out


def coalesce_consecutive_frames(frames: list[SourceFrame]) -> list[CoalescedFrame]:
    """Merge consecutive byte-identical frames within the same animation, preserving exact duration sum."""
    coalesced: list[CoalescedFrame] = []
    last_sha: str | None = None
    for fr in frames:
        if (
            coalesced
            and coalesced[-1].anim_id == fr.anim_id
            and last_sha == fr.sha256
        ):
            coalesced[-1].end_index = fr.frame_index
            coalesced[-1].duration_ms += fr.duration_ms
        else:
            coalesced.append(
                CoalescedFrame(
                    anim_id=fr.anim_id,
                    start_index=fr.frame_index,
                    end_index=fr.frame_index,
                    total_frames=fr.total_frames,
                    duration_ms=fr.duration_ms,
                    path=fr.path,
                )
            )
            last_sha = fr.sha256
    return coalesced


def quantize_cumulative_centiseconds(frames: list[CoalescedFrame]) -> list[int]:
    """Quantize millisecond durations to GIF centisecond delays using cumulative rounding."""
    cum_ms = 0
    emitted_cs = 0
    delays_ms: list[int] = []
    for fr in frames:
        cum_ms += fr.duration_ms
        target_cs = int(round(cum_ms / 10.0))
        delay_cs = max(1, target_cs - emitted_cs)
        emitted_cs += delay_cs
        fr.gif_delay_cs = delay_cs
        delays_ms.append(delay_cs * 10)
    return delays_ms


def render_annotated_frame(fr: CoalescedFrame, font: ImageFont.ImageFont) -> Image.Image:
    """Render one 480x(280+BAR_HEIGHT) frame with offline stamp and source frame metadata."""
    with Image.open(fr.path) as raw:
        src = raw.convert("RGBA")
    w, h = src.size
    canvas = Image.new("RGBA", (w, h + BAR_HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, w, BAR_HEIGHT), fill=BAR_COLOR)
    draw.line((0, BAR_HEIGHT - 1, w, BAR_HEIGHT - 1), fill=(64, 74, 92, 255), width=1)

    draw.text((8, 6), "[OFFLINE 1x]", fill=TEXT_TAG, font=font)
    anim_short = fr.anim_id.replace("stone_cutting_v3_showcase_", "v3_show_")
    info = f"{anim_short}  {fr.frame_range_label}  {fr.duration_ms}ms"
    draw.text((92, 6), info, fill=TEXT_MAIN, font=font)

    canvas.alpha_composite(src, (0, BAR_HEIGHT))
    return canvas.convert("RGB")


def export_sequence_gif(
    anim_sequence: list[str],
    output_path: Path,
    anim_root: Path = ANIM_DIR,
) -> dict[str, Any]:
    """Export a complete multi-animation transition preview GIF from manifests."""
    all_source: list[SourceFrame] = []
    per_anim_summary: list[dict[str, Any]] = []
    for aid in anim_sequence:
        loaded = load_manifest_frames(aid, anim_root=anim_root)
        all_source.extend(loaded)
        per_anim_summary.append(
            {
                "anim_id": aid,
                "source_frames": len(loaded),
                "manifest_duration_ms": sum(f.duration_ms for f in loaded),
            }
        )

    coalesced = coalesce_consecutive_frames(all_source)
    gif_delays_ms = quantize_cumulative_centiseconds(coalesced)
    font = ImageFont.load_default()

    rendered_rgb = [render_annotated_frame(fr, font) for fr in coalesced]
    paletted = [im.quantize(colors=128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE) for im in rendered_rgb]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    paletted[0].save(
        output_path,
        save_all=True,
        append_images=paletted[1:],
        duration=gif_delays_ms,
        loop=0,
        disposal=2,
        optimize=False,
    )

    manifest_total_ms = sum(f.duration_ms for f in all_source)
    gif_total_ms = sum(gif_delays_ms)
    return {
        "output": output_path.as_posix(),
        "sequence": anim_sequence,
        "per_animation": per_anim_summary,
        "source_frame_count": len(all_source),
        "coalesced_frame_count": len(coalesced),
        "manifest_total_ms": manifest_total_ms,
        "gif_total_ms": gif_total_ms,
        "timing_drift_ms": gif_total_ms - manifest_total_ms,
    }


def export_all_transition_previews(
    out_dir: Path = DEFAULT_OUT_DIR,
    v3_branch: str = "stone_cutting_v3_showcase_imperial_round",
    anim_root: Path = ANIM_DIR,
) -> dict[str, Any]:
    """Export both canonical transition preview GIFs."""
    v3_report = export_sequence_gif(
        anim_sequence=["idle", "stone_cutting_v3_base", v3_branch, "stone_cutting_v3_return"],
        output_path=out_dir / "idle_to_v3_transition_demo.gif",
        anim_root=anim_root,
    )
    insp_report = export_sequence_gif(
        anim_sequence=["idle", "stone_inspection"],
        output_path=out_dir / "idle_to_inspection_transition_demo.gif",
        anim_root=anim_root,
    )
    out: dict[str, Any] = {
        "idle_to_v3": v3_report,
        "idle_to_inspection": insp_report,
    }
    if (anim_root / "cleaning_stall" / "manifest.json").is_file():
        out["idle_to_cleaning_stall"] = export_sequence_gif(
            anim_sequence=["idle", "cleaning_stall"],
            output_path=out_dir / "idle_to_cleaning_stall_transition_demo.gif",
            anim_root=anim_root,
        )
    cabochon_seq = [
        "idle",
        "craft_decrust_trim",
        "jade_polishing",
        "craft_product_showcase",
        "craft_workbench_return",
    ]
    if all((anim_root / aid / "manifest.json").is_file() for aid in cabochon_seq):
        out["idle_to_cabochon_craft"] = export_sequence_gif(
            anim_sequence=cabochon_seq,
            output_path=out_dir / "idle_to_cabochon_craft_transition_demo.gif",
            anim_root=anim_root,
        )
    for daily_id in ("idle_peek_around", "greet_customer", "idle_lean_whistle", "idle_stool_thinker"):
        if (anim_root / daily_id / "manifest.json").is_file():
            out[f"idle_to_{daily_id}"] = export_sequence_gif(
                anim_sequence=["idle", daily_id],
                output_path=out_dir / f"idle_to_{daily_id}_transition_demo.gif",
                anim_root=anim_root,
            )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Export full-sequence offline transition preview GIFs from manifests.")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Output directory for transition preview GIFs")
    parser.add_argument(
        "--v3-branch",
        default="stone_cutting_v3_showcase_imperial_round",
        help="V3 showcase branch ID included in idle_to_v3_transition_demo.gif",
    )
    args = parser.parse_args()

    summary = export_all_transition_previews(out_dir=args.out_dir, v3_branch=args.v3_branch)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
