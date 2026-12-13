"""Extract hand-drawn raster assets without redrawing or resizing them.

Requires Pillow, NumPy and SciPy. All coordinates in the JSON configuration are
source-image pixels. The near-white test builds a contour barrier, NOT an alpha
threshold: enclosed white/ivory regions remain opaque. Explicit background seeds
open structural holes. Only a two-pixel boundary band is white-matte corrected.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def _point(point, box):
    return int(point[1] - box[1]), int(point[0] - box[0])


def extract_one(spec: dict, root: Path) -> tuple[Image.Image, dict]:
    source = root / spec["source"]
    with Image.open(source) as original:
        original = original.convert("RGB")
        box = tuple(spec["crop"])
        rgb = np.asarray(original.crop(box)).copy()
    h, w = rgb.shape[:2]
    # Background connectivity, rather than global white deletion, defines shape.
    barrier = rgb.min(axis=2) < spec.get("barrier_threshold", 225)
    for rect in spec.get("exclude_rects", []):
        x0, y0, x1, y1 = rect
        barrier[max(0, y0-box[1]):min(h, y1-box[1]),
                max(0, x0-box[0]):min(w, x1-box[0])] = False
    closed = ndi.binary_closing(barrier, iterations=spec.get("closing", 1))
    regions, _ = ndi.label(~closed)
    border_regions = np.unique(np.concatenate((regions[0], regions[-1],
                                               regions[:, 0], regions[:, -1])))
    background = np.isin(regions, border_regions[border_regions != 0])
    for point in spec.get("holes", []):
        y, x = _point(point, box)
        region = regions[y, x]
        if region == 0:
            raise ValueError(f"{spec['filename']}: background seed {point} hits contour")
        background |= regions == region
    support = ~background
    components, count = ndi.label(support)
    sizes = np.bincount(components.ravel())
    if spec.get("keep"):
        selected = []
        for point in spec["keep"]:
            y, x = _point(point, box)
            component = int(components[y, x])
            if not component:
                raise ValueError(f"{spec['filename']}: foreground seed {point} misses shape")
            selected.append(component)
        mask = np.isin(components, selected)
        # Reattach immediately adjacent loose pencil grains, not remote accents.
        nearby = np.unique(components[ndi.binary_dilation(mask, iterations=2)])
        nearby = [c for c in nearby if c and sizes[c] >= 2]
        mask |= np.isin(components, nearby)
    else:
        keep = np.flatnonzero(sizes >= spec.get("minimum_area", 4))
        mask = np.isin(components, keep[keep != 0])
    if not mask.any():
        raise ValueError(f"{spec['filename']}: empty segmentation")

    # The opaque interior is copied exactly, including white highlights and grain.
    core = ndi.binary_erosion(mask, iterations=2)
    if not core.any():
        raise ValueError(f"{spec['filename']}: no opaque interior")
    _, nearest = ndi.distance_transform_edt(~core, return_indices=True)
    foreground = rgb[tuple(nearest)].astype(np.float64)
    color = rgb.astype(np.float64)
    border = np.concatenate((color[0], color[-1], color[:, 0], color[:, -1]))
    white_samples = border[border.min(axis=1) > 245]
    matte = np.median(white_samples, axis=0) if len(white_samples) else np.full(3, 254.)
    direction = matte - foreground
    denominator = np.sum(direction * direction, axis=2)
    coverage = np.divide(np.sum((matte-color)*direction, axis=2), denominator,
                         out=np.zeros((h, w)), where=denominator > 100)
    coverage = np.clip(coverage, 0, 1)
    band = ndi.binary_dilation(mask, iterations=2) & ~core
    alpha = np.where(mask, 1., 0.)
    alpha[band] = coverage[band]
    alpha[alpha < 0.025] = 0
    alpha[alpha > 0.99] = 1
    # Treat confirmed opaque pixels as opaque; do not smooth their texture.
    corrected = color.copy()
    partial = (alpha > 0) & (alpha < 1)
    corrected[partial] = matte + (color[partial]-matte) / alpha[partial, None]
    corrected = np.clip(np.rint(corrected), 0, 255).astype(np.uint8)
    a8 = np.rint(alpha*255).astype(np.uint8)
    corrected[a8 == 0] = 0
    rgba = np.dstack((corrected, a8))
    ys, xs = np.nonzero(a8)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()+1), int(ys.max()+1)
    native = Image.fromarray(rgba[y0:y1, x0:x1])
    # Each transparent margin is approximately 10% of the final canvas size.
    px, py = math.ceil(native.width/8), math.ceil(native.height/8)
    result = Image.new("RGBA", (native.width+2*px, native.height+2*py))
    result.paste(native, (px, py))
    checks = []
    for label, expected in (("opaque_checks", 255), ("transparent_checks", 0)):
        for point in spec.get(label, []):
            y, x = _point(point, box)
            actual = int(a8[y, x])
            checks.append({"source_point": point, "expected_alpha": expected,
                           "actual_alpha": actual, "passed": actual == expected})
    info = dict(spec)
    info.update({"width": result.width, "height": result.height,
                 "native_content_width": native.width, "native_content_height": native.height,
                 "padding_x": px, "padding_y": py,
                 "source_content_bbox": [box[0]+x0, box[1]+y0, box[0]+x1, box[1]+y1],
                 "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                 "alpha_zero_pixels": int(np.count_nonzero(np.asarray(result)[:, :, 3] == 0)),
                 "alpha_opaque_pixels": int(np.count_nonzero(a8 == 255)),
                 "alpha_partial_pixels": int(np.count_nonzero((a8 > 0) & (a8 < 255))),
                 "roi_clearance": min(x0, y0, w-x1, h-y1),
                 "probe_checks": checks})
    return result, info


def run_config(config_path: Path, output: Path, root: Path) -> list[dict]:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    specs = config["assets"] if isinstance(config, dict) else config
    names = [s["filename"] for s in specs]
    if len(names) != len(set(names)):
        raise ValueError("Duplicate output filename")
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    for spec in specs:
        if Path(spec["filename"]).name != spec["filename"] or not spec["filename"].endswith(".png"):
            raise ValueError("Output filenames must be plain PNG filenames")
        image, info = extract_one(spec, root)
        image.save(output / spec["filename"], optimize=True)
        info["output_sha256"] = hashlib.sha256((output / spec["filename"]).read_bytes()).hexdigest()
        rows.append(info)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--qc-json", type=Path)
    args = parser.parse_args()
    rows = run_config(args.config, args.output, args.root)
    if args.qc_json:
        args.qc_json.write_text(json.dumps(rows, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"Extracted {len(rows)} assets without resizing; all saved as RGBA PNG.")
    failed = [r["filename"] for r in rows if not all(p["passed"] for p in r["probe_checks"])]
    if failed:
        raise SystemExit(f"Alpha probe failures: {failed}")


if __name__ == "__main__":
    main()
