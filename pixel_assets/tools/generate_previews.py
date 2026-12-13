"""
generate_previews.py - Creates the Contact Sheet (1X & 4X) and Assembled Mockup Desktop Scene.
"""

import os
from PIL import Image, ImageDraw, ImageFont

def make_checkerboard(width: int, height: int, cell_size: int = 8,
                      c1=(241, 245, 249, 255), c2=(226, 232, 240, 255)):
    img = Image.new("RGBA", (width, height))
    for y in range(0, height, cell_size):
        for x in range(0, width, cell_size):
            color = c1 if ((x // cell_size) + (y // cell_size)) % 2 == 0 else c2
            box = (x, y, min(x + cell_size, width), min(y + cell_size, height))
            img.paste(color, box)
    return img

def build_contact_sheet(root_dir: str, out_1x: str, out_4x: str):
    """
    Arranges all generated pixel assets into categorized rows on a clean board.
    """
    categories = [
        ("Flork 角色主体 (Characters 96x96)", os.path.join(root_dir, "characters")),
        ("场景与摊位 (Scene & Furniture)", os.path.join(root_dir, "scene")),
        ("经营道具与工具 (Stall Tools & Props)", os.path.join(root_dir, "props")),
        ("原石与翡翠珠宝 (Gems, Stones & Jewelry)", os.path.join(root_dir, "gems")),
        ("摊位招牌与气泡 (Signs & Dialogue Bubbles)", os.path.join(root_dir, "signs")),
        ("视觉特效 (Visual Effects)", os.path.join(root_dir, "effects")),
    ]

    # Pre-load all images
    cat_items = []
    for title, folder in categories:
        if not os.path.exists(folder):
            continue
        files = sorted([f for f in os.listdir(folder) if f.endswith(".png")])
        loaded = []
        for f in files:
            p = os.path.join(folder, f)
            img = Image.open(p).convert("RGBA")
            loaded.append((f.replace(".png", ""), img))
        if loaded:
            cat_items.append((title, loaded))

    # Canvas dimensions for 1X sheet
    sheet_w = 720
    row_heights = []
    for title, items in cat_items:
        max_h = max(img.height for _, img in items)
        row_heights.append(max_h + 28) # +28 for title & spacing

    total_h = sum(row_heights) + 50
    sheet = make_checkerboard(sheet_w, total_h, cell_size=12,
                              c1=(250, 250, 250, 255), c2=(235, 238, 242, 255))
    draw = ImageDraw.Draw(sheet)

    # Header banner
    draw.rectangle([0, 0, sheet_w, 36], fill=(30, 41, 59, 255))
    draw.text((16, 10), "FLORK JADE STALL · PIXEL ART ASSET OVERVIEW (1X NATIVE SCALE)",
              fill=(255, 255, 255, 255))

    cur_y = 44
    for idx, (title, items) in enumerate(cat_items):
        # Section line
        draw.rectangle([12, cur_y, sheet_w - 12, cur_y + 18], fill=(226, 232, 240, 255))
        draw.text((16, cur_y + 3), title, fill=(15, 23, 42, 255))
        cur_y += 24

        # Lay out items horizontally
        cur_x = 16
        row_max_h = max(img.height for _, img in items)
        for name, img in items:
            if cur_x + img.width > sheet_w - 16:
                # Wrap to next sub-row
                cur_x = 16
                cur_y += row_max_h + 12

            # Bottom align items on the baseline
            y_pos = cur_y + (row_max_h - img.height)
            sheet.alpha_composite(img, (cur_x, y_pos))

            cur_x += img.width + 12

        cur_y += row_max_h + 16

    # Save 1X sheet
    sheet.save(out_1x, "PNG")

    # Generate 4X high-fidelity sheet (Nearest Neighbor)
    sheet_4x = sheet.resize((sheet.width * 4, sheet.height * 4), resample=Image.Resampling.NEAREST)
    sheet_4x.save(out_4x, "PNG")
    print(f"Contact sheets saved: {out_1x} and {out_4x}")

def build_mockup_desktop_scene(root_dir: str, out_path: str):
    """
    Assembles a complete, ready-to-use desktop pet scene:
    Flork behind the table with apron, flashlight in hand, rough stone,
    scale, sign, and bubble displayed together.
    """
    scene_w, scene_h = 240, 180
    bg = make_checkerboard(scene_w, scene_h, cell_size=10,
                           c1=(248, 250, 252, 255), c2=(241, 245, 249, 255))

    # Load required assets
    char = Image.open(os.path.join(root_dir, "characters", "char_flork_with_apron.png")).convert("RGBA")
    table = Image.open(os.path.join(root_dir, "scene", "scene_table_complete.png")).convert("RGBA")
    stool = Image.open(os.path.join(root_dir, "props", "prop_small_stool.png")).convert("RGBA")
    scale = Image.open(os.path.join(root_dir, "props", "prop_digital_scale.png")).convert("RGBA")
    raw_stone = Image.open(os.path.join(root_dir, "gems", "gem_raw_stone_open_green.png")).convert("RGBA")
    gem = Image.open(os.path.join(root_dir, "gems", "gem_jade_imperial_green.png")).convert("RGBA")
    flashlight = Image.open(os.path.join(root_dir, "props", "prop_flashlight.png")).convert("RGBA")
    sign = Image.open(os.path.join(root_dir, "signs", "sign_one_cut_rich_or_broke.png")).convert("RGBA")
    bubble = Image.open(os.path.join(root_dir, "signs", "bubble_opened_green.png")).convert("RGBA")
    sparkle = Image.open(os.path.join(root_dir, "effects", "fx_green_sparkle.png")).convert("RGBA")

    # Composite Layers:
    # 1. Stool (behind table, on right)
    bg.alpha_composite(stool, (186, 126))

    # 2. Flork Boss (standing behind table, centered)
    # Character bottom anchor at (48, 88). We place Flork at x=72, y=56
    bg.alpha_composite(char, (72, 54))

    # 3. Speech Bubble (floating above Flork)
    bg.alpha_composite(bubble, (20, 14))

    # 4. Table Complete (front layer, covers Flork's lower body)
    bg.alpha_composite(table, (56, 96))

    # 5. Items on the table surface (tabletop y is at 96 + 24 = 120)
    # Signboard standing at left end of table
    bg.alpha_composite(sign, (8, 98))

    # Digital scale on table left side
    bg.alpha_composite(scale, (66, 102))

    # Rough stone on scale / table
    bg.alpha_composite(raw_stone, (116, 104))

    # Flashlight angled beside stone
    bg.alpha_composite(flashlight, (150, 110))

    # Cut Gemstone on display
    bg.alpha_composite(gem, (178, 114))

    # Emerald sparkle effect above open stone
    bg.alpha_composite(sparkle, (136, 92))

    # Save 1X mockup
    mockup_1x_path = out_path.replace(".png", "_1x.png")
    bg.save(mockup_1x_path, "PNG")

    # Save 4X upscale for crystal clear user review
    mockup_4x = bg.resize((scene_w * 4, scene_h * 4), resample=Image.Resampling.NEAREST)
    mockup_4x.save(out_path, "PNG")
    print(f"Mockup scenes saved: {mockup_1x_path} and {out_path}")
