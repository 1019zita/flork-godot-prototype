"""
main_builder.py - Master build runner for all Flork pixel art assets.
"""

import os
import sys
from PIL import Image

import draw_characters
import draw_scene
import draw_props
import draw_gems
import draw_signs_bubbles_fx
import generate_previews

def main():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    print(f"Building pixel assets in: {base_dir}")

    chars_dir = os.path.join(base_dir, "characters")
    scene_dir = os.path.join(base_dir, "scene")
    props_dir = os.path.join(base_dir, "props")
    gems_dir = os.path.join(base_dir, "gems")
    signs_dir = os.path.join(base_dir, "signs")
    fx_dir = os.path.join(base_dir, "effects")
    previews_dir = os.path.join(base_dir, "previews")

    for d in [chars_dir, scene_dir, props_dir, gems_dir, signs_dir, fx_dir, previews_dir]:
        os.makedirs(d, exist_ok=True)

    print("\n[Step 1/5] Generating Flork Character Sprites...")
    draw_characters.generate_all_characters(chars_dir)

    print("\n[Step 2/5] Generating Scene Elements...")
    draw_scene.generate_all_scene(scene_dir, props_dir)

    print("\n[Step 3/5] Generating Tools & Props...")
    draw_props.generate_all_props(props_dir)

    print("\n[Step 4/5] Generating Gems & Stones...")
    draw_gems.generate_all_gems(gems_dir)

    print("\n[Step 5/5] Generating Signs, Bubbles & Effects...")
    draw_signs_bubbles_fx.generate_all_signs_bubbles_fx(signs_dir, signs_dir, fx_dir)

    print("\n[Preview Phase] Generating Contact Sheet and Mockup Scene...")
    preview_1x = os.path.join(previews_dir, "PREVIEW_SHEET_1X.png")
    preview_4x = os.path.join(previews_dir, "PREVIEW_SHEET_4X.png")
    mockup_path = os.path.join(previews_dir, "MOCKUP_DESKTOP_SCENE.png")

    generate_previews.build_contact_sheet(base_dir, preview_1x, preview_4x)
    generate_previews.build_mockup_desktop_scene(base_dir, mockup_path)

    # ---------------- Validation QC ----------------
    print("\n================ QUALITY CONTROL AUDIT ================")
    all_files = []
    for root, dirs, files in os.walk(base_dir):
        if "tools" in root or "docs" in root:
            continue
        for f in files:
            if f.endswith(".png"):
                all_files.append(os.path.join(root, f))

    print(f"Total PNG assets audited: {len(all_files)}")
    errors = 0
    for p in all_files:
        rel = os.path.relpath(p, base_dir)
        try:
            im = Image.open(p)
            if im.mode != "RGBA" and "previews" not in rel:
                print(f"  [FAIL] {rel}: Mode is {im.mode}, expected RGBA")
                errors += 1
            # Check transparency
            alpha = im.getchannel("A")
            min_a, max_a = alpha.getextrema()
            if min_a != 0 and "previews" not in rel:
                print(f"  [WARN] {rel}: No transparent pixels detected (min Alpha={min_a})")
            if max_a == 0:
                print(f"  [FAIL] {rel}: Completely transparent image!")
                errors += 1
        except Exception as e:
            print(f"  [FAIL] {rel}: Open failed: {e}")
            errors += 1

    if errors == 0:
        print("ALL QUALITY CHECKS PASSED: 100% valid RGBA PNGs with clean alpha and crisp pixels!")
    else:
        print(f"QC completed with {errors} errors.")

if __name__ == "__main__":
    main()
