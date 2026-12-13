from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def checkerboard(size: tuple[int, int], cell: int = 20) -> Image.Image:
    w, h = size
    image = Image.new("RGB", size, "#eeeeee")
    draw = ImageDraw.Draw(image)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2:
                draw.rectangle((x, y, min(x+cell-1, w-1), min(y+cell-1, h-1)), fill="#d4d4d4")
    return image


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--columns", type=int, default=5)
    args = parser.parse_args()
    files = sorted(args.directory.glob("*.png"))
    if "CONTACT_SHEET.png" in {p.name for p in files}:
        files.remove(args.directory / "CONTACT_SHEET.png")
    if len(files) != 37:
        raise SystemExit(f"Expected 37 extracted PNGs, found {len(files)}")
    tile_w, tile_h = 320, 290
    cols = args.columns
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols*tile_w, rows*tile_h), "#ffffff")
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
        small = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 11)
    except OSError:
        font = ImageFont.load_default()
        small = font
    for i, path in enumerate(files):
        x0, y0 = (i % cols) * tile_w, (i // cols) * tile_h
        tile = checkerboard((tile_w-12, tile_h-48), 18)
        with Image.open(path) as source:
            rgba = source.convert("RGBA")
            rgba.thumbnail((tile.width-24, tile.height-24), Image.Resampling.LANCZOS)
            px = (tile.width-rgba.width)//2
            py = (tile.height-rgba.height)//2
            tile.paste(rgba, (px, py), rgba)
        sheet.paste(tile, (x0+6, y0+6))
        draw = ImageDraw.Draw(sheet)
        label = path.stem
        draw.text((x0+8, y0+tile_h-37), label, fill="#111111", font=font)
        with Image.open(path) as source:
            draw.text((x0+8, y0+tile_h-20), f"{source.width} × {source.height} RGBA", fill="#555555", font=small)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output, optimize=True)
    print(f"Wrote {args.output} with {len(files)} assets on a transparency checkerboard.")


if __name__ == "__main__":
    main()
