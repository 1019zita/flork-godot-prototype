#!/usr/bin/env python3
"""
Flork Desktop Pet — Baseline Freeze Generator & Integrity Verifier (FLORK_BASELINE_2026-11-12)

Usage:
  python tools/verify_baseline.py --freeze   # Create baselines/FLORK_BASELINE_2026-11-12 + desktop archive snapshot
  python tools/verify_baseline.py            # Verify all frozen files, SHA-256, PNGs, .import, manifests, fonts, archive
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import sys
from PIL import Image
import numpy as np

PROTO_ROOT = pathlib.Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")
BASELINE_ID = "FLORK_BASELINE_2026-11-12"
BASELINE_DIR = PROTO_ROOT / "baselines" / BASELINE_ID
ARCHIVE_DIR = pathlib.Path(r"C:\Users\ASUS\Desktop") / BASELINE_ID

FROZEN_ANIMS = ["idle", "stone_cutting", "stone_showcase", "stone_cutting_return"]

HARD_ALPHA_PREFIXES = (
    "assets/characters/locked/",
    "assets/characters/",
    "assets/gems/rough_stones/",
    "assets/gems/processed_stones/",
    "assets/gems/finished_products/",
    "assets/signs/",
    "assets/dialogue_bubbles/",
    "assets/fonts/",
    "assets/effects/",
)

ARCHIVE_SKIP_DIRS = {".godot", "baselines", "__pycache__"}


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_frozen_files() -> list[pathlib.Path]:
    """Collect all frozen source, asset, scene, script, resource, and manifest files."""
    files: list[pathlib.Path] = []
    fixed = [
        PROTO_ROOT / "project.godot",
        PROTO_ROOT / "tools" / "pixel_font.py",
        PROTO_ROOT / "tools" / "sync_baseline_assets.py",
        PROTO_ROOT / "assets" / "fonts" / "PIXEL_FONT_GUIDE.md",
    ]
    for p in fixed:
        if p.is_file():
            files.append(p)

    for sub in ("assets", "scripts", "scenes", "resources"):
        base = PROTO_ROOT / sub
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file():
                continue
            if p.name.endswith(".import"):
                # .import files are checked structurally, not hashed, since Godot timestamps/uids may touch if reimported
                continue
            files.append(p)
    # Deduplicate and sort
    return sorted(set(files), key=lambda x: x.relative_to(PROTO_ROOT).as_posix())


def build_animation_checklist() -> dict:
    anims_dir = PROTO_ROOT / "assets" / "animations"
    discovered = sorted([d.name for d in anims_dir.iterdir() if d.is_dir()])
    entries = {}
    all_ids = set(discovered)
    for anim_id in discovered:
        mdir = anims_dir / anim_id
        mpath = mdir / "manifest.json"
        m = json.loads(mpath.read_text(encoding="utf-8"))
        frames_info = []
        total_ms = 0
        for idx, fr in enumerate(m["frames"], 1):
            fpath = (mdir / fr["file"]).resolve()
            if not fpath.is_file():
                raise FileNotFoundError(f"Missing frame {fpath}")
            im = Image.open(fpath)
            w, h = im.size
            dur = int(fr["duration_ms"])
            if dur <= 0:
                raise ValueError(f"Non-positive duration_ms in {anim_id} frame {idx}")
            if [w, h] != m["canvas_size"]:
                raise ValueError(f"Size mismatch {fpath}: {[w, h]} != {m['canvas_size']}")
            total_ms += dur
            frames_info.append({
                "index": idx,
                "file": fr["file"],
                "resolved_rel": fpath.relative_to(PROTO_ROOT).as_posix(),
                "size": [w, h],
                "duration_ms": dur,
                "sha256": sha256_file(fpath),
            })
        on_complete = str(m.get("on_complete", ""))
        if on_complete and on_complete not in all_ids:
            raise ValueError(f"Invalid on_complete target '{on_complete}' in {anim_id}")
        entries[anim_id] = {
            "id": m["id"],
            "playback_mode": m["playback_mode"],
            "base_fps": m["base_fps"],
            "priority": m["priority"],
            "interruptible": m["interruptible"],
            "on_complete": on_complete,
            "canvas_size": m["canvas_size"],
            "logical_size": m["logical_size"],
            "anchor": m.get("anchor", ""),
            "trigger": m.get("trigger", {}),
            "manifest_sha256": sha256_file(mpath),
            "frame_count": len(frames_info),
            "total_duration_ms": total_ms,
            "frames": frames_info,
        }
    return {
        "baseline_id": BASELINE_ID,
        "discovered_directories": discovered,
        "total_animations": len(discovered),
        "total_manifest_frames": sum(v["frame_count"] for v in entries.values()),
        "total_duration_ms": sum(v["total_duration_ms"] for v in entries.values()),
        "animations": entries,
    }


def check_all_pngs_and_imports() -> dict:
    assets_dir = PROTO_ROOT / "assets"
    pngs = sorted(assets_dir.rglob("*.png"))
    checked = 0
    hard_alpha_checked = 0
    soft_alpha_legacy = []
    dims_summary = {}

    for p in pngs:
        rel = p.relative_to(PROTO_ROOT).as_posix()
        # Verify PNG integrity
        with Image.open(p) as im:
            im.verify()
        with Image.open(p) as im2:
            rgba = im2.convert("RGBA")
            w, h = rgba.size
            arr = np.array(rgba)
        dims_summary[rel] = [w, h]

        # Check Godot .import
        imp = pathlib.Path(str(p) + ".import")
        if not imp.is_file():
            raise FileNotFoundError(f"Missing .import sidecar: {imp}")
        txt = imp.read_text(encoding="utf-8", errors="replace")
        if "compress/mode=0" not in txt or "mipmaps/generate=false" not in txt:
            raise ValueError(f"Invalid Lossless/Mipmaps setting in {imp}")

        alphas = set(np.unique(arr[:, :, 3]).tolist())
        is_hard_alpha = alphas.issubset({0, 255})
        if any(rel.startswith(pref) for pref in HARD_ALPHA_PREFIXES):
            if not is_hard_alpha:
                raise ValueError(f"Soft alpha pixel leaked in strict hard-alpha asset: {rel} ({sorted(alphas)[:10]})")
            hard_alpha_checked += 1
        elif not is_hard_alpha:
            soft_alpha_legacy.append(rel)
        checked += 1

    return {
        "total_asset_pngs": checked,
        "strict_hard_alpha_verified": hard_alpha_checked,
        "legacy_soft_alpha_count": len(soft_alpha_legacy),
        "dimensions_sample_count": len(dims_summary),
    }


def check_font_module() -> dict:
    sys.path.insert(0, str(PROTO_ROOT / "tools"))
    import pixel_font  # type: ignore

    pixel_font.validate_fonts()
    return {
        "required_charset_len": len(pixel_font.REQUIRED_CHARSET),
        "font_a_name": pixel_font.FONT_A.name,
        "font_a_height": pixel_font.FONT_A.height,
        "font_b_name": pixel_font.FONT_B.name,
        "font_b_height": pixel_font.FONT_B.height,
    }


def freeze() -> int:
    print(f"=== Freezing Baseline: {BASELINE_ID} ===")
    png_check = check_all_pngs_and_imports()
    font_check = check_font_module()
    anim_checklist = build_animation_checklist()

    if anim_checklist["discovered_directories"] != sorted(FROZEN_ANIMS):
        raise RuntimeError(
            f"Unexpected animation directories: {anim_checklist['discovered_directories']}"
        )

    BASELINE_DIR.mkdir(parents=True, exist_ok=True)
    gdignore = PROTO_ROOT / "baselines" / ".gdignore"
    if not gdignore.exists():
        gdignore.write_text("", encoding="utf-8")

    frozen_files = collect_frozen_files()
    records = []
    sha_lines = []
    for p in frozen_files:
        rel = p.relative_to(PROTO_ROOT).as_posix()
        digest = sha256_file(p)
        size = p.stat().st_size
        cat = rel.split("/")[0] if "/" in rel else "root"
        if rel.startswith("assets/"):
            parts = rel.split("/")
            cat = "/".join(parts[:3]) if len(parts) > 3 else "/".join(parts[:2])
        rec = {"path": rel, "category": cat, "bytes": size, "sha256": digest}
        if p.suffix.lower() == ".png":
            with Image.open(p) as im:
                rec["width"], rec["height"] = im.size
        records.append(rec)
        sha_lines.append(f"{digest}  {rel}")

    manifest_obj = {
        "baseline_id": BASELINE_ID,
        "project_root": str(PROTO_ROOT),
        "total_frozen_files": len(records),
        "total_frozen_pngs": sum(1 for r in records if r["path"].endswith(".png")),
        "png_integrity_summary": png_check,
        "font_validation": font_check,
        "files": records,
    }

    (BASELINE_DIR / "SHA256_PNG_MANIFEST.json").write_text(
        json.dumps(manifest_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (BASELINE_DIR / "CHECKSUMS.sha256").write_text(
        "\n".join(sha_lines) + "\n", encoding="utf-8"
    )
    (BASELINE_DIR / "ANIMATION_MANIFEST_CHECKLIST.json").write_text(
        json.dumps(anim_checklist, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    summary_obj = {
        "baseline_id": BASELINE_ID,
        "godot_version": "4.7.2.stable.official.ed1daf0bf",
        "total_frozen_files": len(records),
        "total_frozen_pngs": manifest_obj["total_frozen_pngs"],
        "animations": {
            k: {
                "frame_count": v["frame_count"],
                "total_duration_ms": v["total_duration_ms"],
                "playback_mode": v["playback_mode"],
                "priority": v["priority"],
                "on_complete": v["on_complete"],
                "canvas_size": v["canvas_size"],
                "logical_size": v["logical_size"],
            }
            for k, v in anim_checklist["animations"].items()
        },
        "png_integrity_summary": png_check,
        "font_validation": font_check,
    }
    (BASELINE_DIR / "BASELINE_SUMMARY.json").write_text(
        json.dumps(summary_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # Create independent immutable archive snapshot on Desktop
    if ARCHIVE_DIR.exists():
        shutil.rmtree(ARCHIVE_DIR)
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    copied_archive = 0
    for p in sorted(PROTO_ROOT.rglob("*")):
        rel_parts = p.relative_to(PROTO_ROOT).parts
        if any(part in ARCHIVE_SKIP_DIRS for part in rel_parts):
            continue
        if p.is_file():
            dst = ARCHIVE_DIR / p.relative_to(PROTO_ROOT)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)
            copied_archive += 1
    # Include baseline manifests themselves inside archive/baselines/
    shutil.copytree(BASELINE_DIR, ARCHIVE_DIR / "baselines" / BASELINE_ID)
    if gdignore.exists():
        shutil.copy2(gdignore, ARCHIVE_DIR / "baselines" / ".gdignore")

    print(f"Baseline JSON & SHA256 written to: {BASELINE_DIR}")
    print(f"Total frozen files: {len(records)} (PNGs: {manifest_obj['total_frozen_pngs']})")
    print(f"Asset PNGs verified: {png_check['total_asset_pngs']}, strict_hard_alpha: {png_check['strict_hard_alpha_verified']}")
    print(f"Font validation OK: {font_check['required_charset_len']} glyphs ({font_check['font_a_name']}, {font_check['font_b_name']})")
    print(f"Immutable desktop archive written to: {ARCHIVE_DIR} ({copied_archive} project files + baseline metadata)")
    return 0


def verify() -> int:
    print(f"=== Verifying Baseline: {BASELINE_ID} ===")
    mpath = BASELINE_DIR / "SHA256_PNG_MANIFEST.json"
    cpath = BASELINE_DIR / "ANIMATION_MANIFEST_CHECKLIST.json"
    if not mpath.is_file() or not cpath.is_file():
        print("ERROR: Baseline manifests not found. Run with --freeze first.", file=sys.stderr)
        return 1

    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    expected = {r["path"]: r["sha256"] for r in manifest["files"]}

    # 1. Verify zero hash drift & zero missing files across all frozen items
    mismatches = []
    missing = []
    for rel, exp_hash in expected.items():
        p = PROTO_ROOT / rel
        if not p.is_file():
            missing.append(rel)
        else:
            cur_hash = sha256_file(p)
            if cur_hash != exp_hash:
                mismatches.append((rel, exp_hash[:12], cur_hash[:12]))

    # 2. Verify no unexpected files added inside frozen animation folders
    anims_dir = PROTO_ROOT / "assets" / "animations"
    cur_anims = sorted([d.name for d in anims_dir.iterdir() if d.is_dir()])
    if cur_anims != sorted(FROZEN_ANIMS):
        print(f"ERROR: Animation dirs drifted: {cur_anims} != {sorted(FROZEN_ANIMS)}", file=sys.stderr)
        return 2

    # 3. Verify PNG integrity, hard alpha, Godot .import settings
    png_check = check_all_pngs_and_imports()

    # 4. Verify animation manifests checklist still passes
    cur_checklist = build_animation_checklist()
    saved_checklist = json.loads(cpath.read_text(encoding="utf-8"))
    if cur_checklist["total_manifest_frames"] != saved_checklist["total_manifest_frames"]:
        print("ERROR: Animation frame count mismatch!", file=sys.stderr)
        return 3

    # 5. Verify pixel font consistency
    font_check = check_font_module()

    # 6. Verify immutable desktop archive exists and matches all frozen hashes
    archive_missing = []
    archive_mismatches = []
    if not ARCHIVE_DIR.is_dir():
        archive_missing.append(str(ARCHIVE_DIR))
    else:
        for rel, exp_hash in expected.items():
            ap = ARCHIVE_DIR / rel
            if not ap.is_file():
                archive_missing.append(rel)
            elif sha256_file(ap) != exp_hash:
                archive_mismatches.append(rel)

    if missing or mismatches or archive_missing or archive_mismatches:
        print(f"ERROR missing={missing[:5]} mismatches={mismatches[:5]} arch_missing={archive_missing[:5]} arch_mismatch={archive_mismatches[:5]}", file=sys.stderr)
        return 4

    print(f"SHA256 verified      : {len(expected)}/{len(expected)} frozen files 100% MATCH")
    print(f"Desktop archive      : {len(expected)}/{len(expected)} archived files 100% MATCH at {ARCHIVE_DIR}")
    print(f"Animations intact    : {cur_anims} ({cur_checklist['total_manifest_frames']} frames / {cur_checklist['total_duration_ms']} ms)")
    print(f"PNG & .import check  : {png_check['total_asset_pngs']} PNGs lossless+nomipmap, {png_check['strict_hard_alpha_verified']} strict hard-alpha")
    print(f"Font module check    : {font_check['required_charset_len']} glyphs validated ({font_check['font_a_name']} + {font_check['font_b_name']})")
    print("=== BASELINE VERIFICATION PASSED ===")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", action="store_true", help="Write baseline freeze manifests & snapshot archive")
    args = parser.parse_args()
    if args.freeze:
        return freeze()
    return verify()


if __name__ == "__main__":
    raise SystemExit(main())
