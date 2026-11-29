# -*- coding: utf-8 -*-
"""Deterministic builder for static effects/icons used by Phase J5A daily loop actions.

Outputs strictly to `assets/daily/` (never touching any protected canonical asset directory)
with crisp hard binary alpha {0, 255} and #18181B outlines matching `assets/effects/`.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT_DIR = ROOT / "assets" / "daily"

INK = (24, 24, 27, 255)
GOLD_LIGHT = (254, 240, 138, 255)
GOLD_MID = (250, 204, 21, 255)
GOLD_DARK = (217, 119, 6, 255)
WHITE = (255, 255, 255, 255)
SHADE = (203, 213, 225, 255)


def hard_alpha(im: Image.Image) -> Image.Image:
    arr = np.array(im.convert("RGBA"), dtype=np.uint8)
    mask = arr[:, :, 3] >= 128
    arr[:, :, 3] = np.where(mask, 255, 0)
    arr[~mask, :3] = 0
    return Image.fromarray(arr, mode="RGBA")


def build_music_note_double() -> Image.Image:
    """Crisp 20x20 double eighth note icon with 1px #18181B outline and warm gold fill."""
    im = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Beam top connecting stems (y=3..6, x=7..17)
    dr.polygon([(7, 4), (17, 2), (17, 6), (7, 8)], fill=INK)
    dr.polygon([(8, 5), (16, 3), (16, 5), (8, 7)], fill=GOLD_MID)
    # Left & right stems
    dr.rectangle([6, 4, 8, 15], fill=INK)
    dr.line([(7, 5), (7, 14)], fill=GOLD_MID, width=1)
    dr.rectangle([15, 2, 17, 13], fill=INK)
    dr.line([(16, 3), (16, 12)], fill=GOLD_MID, width=1)
    # Left notehead (ellipse around x=3..8, y=13..17)
    dr.ellipse([2, 12, 8, 17], fill=INK)
    dr.ellipse([3, 13, 7, 16], fill=GOLD_DARK)
    dr.point((4, 14), fill=GOLD_LIGHT)
    dr.point((5, 14), fill=GOLD_LIGHT)
    # Right notehead
    dr.ellipse([11, 10, 17, 15], fill=INK)
    dr.ellipse([12, 11, 16, 14], fill=GOLD_DARK)
    dr.point((13, 12), fill=GOLD_LIGHT)
    dr.point((14, 12), fill=GOLD_LIGHT)
    return hard_alpha(im)


def build_music_note_single() -> Image.Image:
    """Crisp 16x18 single eighth note icon with 1px #18181B outline and warm gold fill."""
    im = Image.new("RGBA", (16, 18), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Stem & flag
    dr.rectangle([7, 2, 9, 13], fill=INK)
    dr.line([(8, 3), (8, 12)], fill=GOLD_MID, width=1)
    dr.polygon([(9, 2), (13, 5), (13, 8), (9, 6)], fill=INK)
    dr.line([(9, 4), (12, 6)], fill=GOLD_LIGHT, width=1)
    # Notehead
    dr.ellipse([3, 10, 9, 15], fill=INK)
    dr.ellipse([4, 11, 8, 14], fill=GOLD_DARK)
    dr.point((5, 12), fill=GOLD_LIGHT)
    return hard_alpha(im)


def build_thought_dots() -> Image.Image:
    """Crisp 28x20 ascending thought bubbles/dots for idle_stool_thinker."""
    im = Image.new("RGBA", (28, 20), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Small dot bottom-left
    dr.ellipse([2, 13, 7, 18], fill=WHITE, outline=INK, width=1)
    # Medium dot middle
    dr.ellipse([9, 8, 16, 15], fill=WHITE, outline=INK, width=1)
    dr.point((11, 13), fill=SHADE)
    # Large dot top-right
    dr.ellipse([17, 1, 26, 10], fill=WHITE, outline=INK, width=1)
    dr.line([(19, 8), (23, 8)], fill=SHADE, width=1)
    return hard_alpha(im)


def generate_daily_static_assets(out_dir: Path = DEFAULT_OUT_DIR) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    outputs = {
        "fx_music_note.png": build_music_note_double(),
        "fx_music_note_single.png": build_music_note_single(),
        "fx_thought_dots.png": build_thought_dots(),
    }
    paths: list[Path] = []
    for name, img in outputs.items():
        p = out_dir / name
        img.save(p)
        paths.append(p)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Build deterministic static assets for Phase J5A daily animations.")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args()
    paths = generate_daily_static_assets(args.out_dir)
    for p in paths:
        with Image.open(p) as im:
            arr = np.array(im.convert("RGBA"))
            assert set(np.unique(arr[:, :, 3]).tolist()).issubset({0, 255}), f"Semi-alpha in {p}"
            print(f"wrote {p} ({im.size[0]}x{im.size[1]})")


if __name__ == "__main__":
    main()
