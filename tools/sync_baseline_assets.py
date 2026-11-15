#!/usr/bin/env python3
"""
Non-destructive additive baseline asset sync from c:/Users/ASUS/Desktop/flork/pixel_assets
into C:/Users/ASUS/Desktop/Flork-Godot-Prototype.

Guarantees:
1. Captures BEFORE SHA-256 of every pre-existing file in Flork-Godot-Prototype.
2. Refuses to overwrite any existing file whose SHA-256 differs from source.
3. Preserves all existing animations (idle, stone_cutting, stone_showcase, stone_cutting_return),
   scripts, scenes, and project.godot byte-for-byte.
4. Copies all Phase A1.5 approved assets, studio props/scenes/effects, pixel_font.py, and
   non-imported reference sheets (protected via .gdignore).
"""

from __future__ import annotations

import hashlib
import pathlib
import shutil
import sys

SRC_ROOT = pathlib.Path(r"c:\Users\ASUS\Desktop\flork\pixel_assets")
DST_ROOT = pathlib.Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot_tree(root: pathlib.Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in sorted(root.rglob("*")):
        if ".godot" in p.parts:
            continue
        if p.is_file():
            out[p.relative_to(root).as_posix()] = sha256_file(p)
    return out


def safe_copy_file(src: pathlib.Path, dst: pathlib.Path, stats: dict[str, int]) -> None:
    if not src.is_file():
        raise FileNotFoundError(f"Missing source file: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    src_hash = sha256_file(src)
    if dst.exists():
        dst_hash = sha256_file(dst)
        if dst_hash != src_hash:
            raise RuntimeError(
                f"CONFLICT: existing file differs and will NOT be overwritten: {dst} "
                f"(dst={dst_hash[:12]}, src={src_hash[:12]})"
            )
        stats["skipped_identical"] += 1
        return
    shutil.copy2(src, dst)
    stats["copied"] += 1


def copy_glob(src_dir: pathlib.Path, pattern: str, dst_dir: pathlib.Path, stats: dict[str, int]) -> int:
    matched = sorted(src_dir.glob(pattern))
    count = 0
    for s in matched:
        if s.is_file():
            safe_copy_file(s, dst_dir / s.name, stats)
            count += 1
    return count


def main() -> int:
    if not SRC_ROOT.is_dir() or not DST_ROOT.is_dir():
        print("ERROR: SRC_ROOT or DST_ROOT missing", file=sys.stderr)
        return 1

    before = snapshot_tree(DST_ROOT)
    stats = {"copied": 0, "skipped_identical": 0}

    # 1. Characters (Phase A1.5 locked 160x160 + legacy 96x96 set)
    n_locked = copy_glob(SRC_ROOT / "characters" / "locked", "*.png", DST_ROOT / "assets" / "characters" / "locked", stats)
    n_char_legacy = copy_glob(SRC_ROOT / "characters", "*.png", DST_ROOT / "assets" / "characters", stats)

    # 2. Gems (Phase A1.5 three tiers + Phase G0/legacy root gems)
    n_rough = copy_glob(SRC_ROOT / "gems" / "rough_stones", "*.png", DST_ROOT / "assets" / "gems" / "rough_stones", stats)
    n_proc = copy_glob(SRC_ROOT / "gems" / "processed_stones", "*.png", DST_ROOT / "assets" / "gems" / "processed_stones", stats)
    n_prod = copy_glob(SRC_ROOT / "gems" / "finished_products", "*.png", DST_ROOT / "assets" / "gems" / "finished_products", stats)
    n_gems_legacy = copy_glob(SRC_ROOT / "gems", "*.png", DST_ROOT / "assets" / "gems", stats)

    # 3. Fonts + helper library
    safe_copy_file(SRC_ROOT / "fonts" / "PIXEL_FONT_ATLAS.png", DST_ROOT / "assets" / "fonts" / "PIXEL_FONT_ATLAS.png", stats)
    safe_copy_file(SRC_ROOT / "fonts" / "PIXEL_FONT_GUIDE.md", DST_ROOT / "assets" / "fonts" / "PIXEL_FONT_GUIDE.md", stats)
    safe_copy_file(SRC_ROOT / "tools" / "pixel_font.py", DST_ROOT / "tools" / "pixel_font.py", stats)

    # 4. Text / sign / dialogue bubble assets
    n_signs = copy_glob(SRC_ROOT / "signs", "*.png", DST_ROOT / "assets" / "signs", stats)
    n_labels = copy_glob(SRC_ROOT / "signs" / "labels", "*.png", DST_ROOT / "assets" / "signs" / "labels", stats)
    n_bubbles = copy_glob(SRC_ROOT / "dialogue_bubbles", "*.png", DST_ROOT / "assets" / "dialogue_bubbles", stats)

    # 5. Studio props, scenes, effects
    n_props = copy_glob(SRC_ROOT / "props", "*.png", DST_ROOT / "assets" / "props", stats)
    n_scene = copy_glob(SRC_ROOT / "scene", "*.png", DST_ROOT / "assets" / "scene", stats)
    n_effects = copy_glob(SRC_ROOT / "effects", "*.png", DST_ROOT / "assets" / "effects", stats)

    # 6. Visual reference sheets (protected by .gdignore so Godot does not import giant preview boards)
    ref_dir = DST_ROOT / "docs" / "reference_sheets"
    ref_dir.mkdir(parents=True, exist_ok=True)
    gdignore = ref_dir / ".gdignore"
    if not gdignore.exists():
        gdignore.write_text("", encoding="utf-8")
    safe_copy_file(SRC_ROOT / "previews" / "flork_character_lock_sheet.png", ref_dir / "flork_character_lock_sheet.png", stats)
    n_gem_prev = copy_glob(SRC_ROOT / "gems" / "previews", "*.png", ref_dir / "gems", stats)
    n_text_prev = copy_glob(SRC_ROOT / "text_previews", "*.png", ref_dir / "text", stats)

    after = snapshot_tree(DST_ROOT)
    # Verify every previously existing file is byte-for-byte untouched
    changed = [k for k, h in before.items() if after.get(k) != h]
    if changed:
        print(f"ERROR: Pre-existing files changed unexpectedly: {changed}", file=sys.stderr)
        return 2

    print("Sync complete:")
    print(f"  locked_characters : {n_locked}")
    print(f"  legacy_characters : {n_char_legacy}")
    print(f"  rough_stones      : {n_rough}")
    print(f"  processed_stones  : {n_proc}")
    print(f"  finished_products : {n_prod}")
    print(f"  legacy_gems       : {n_gems_legacy}")
    print(f"  signs             : {n_signs}")
    print(f"  labels            : {n_labels}")
    print(f"  dialogue_bubbles  : {n_bubbles}")
    print(f"  props             : {n_props}")
    print(f"  scene             : {n_scene}")
    print(f"  effects           : {n_effects}")
    print(f"  ref_gem_boards    : {n_gem_prev}")
    print(f"  ref_text_boards   : {n_text_prev}")
    print(f"  copied            : {stats['copied']}")
    print(f"  skipped_identical : {stats['skipped_identical']}")
    print(f"  preexisting_diff  : {len(changed)} (all {len(before)} files verified untouched)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
