"""
generate_refined_previews.py - Creates the Refined Component Showcase and the Small Spatial Assembly Test.
"""

import os
from PIL import Image, ImageDraw

def make_checkerboard_panel(width: int, height: int, cell_size: int = 8,
                            c1=(255, 255, 255, 255), c2=(240, 243, 246, 255)):
    img = Image.new("RGBA", (width, height))
    for y in range(0, height, cell_size):
        for x in range(0, width, cell_size):
            color = c1 if ((x // cell_size) + (y // cell_size)) % 2 == 0 else c2
            box = (x, y, min(x + cell_size, width), min(y + cell_size, height))
            img.paste(color, box)
    return img

def build_component_showcase(base_dir: str, out_1x: str, out_4x: str):
    """
    Renders an organized showcase board of all newly refined Priority-1 components.
    """
    groups = [
        ("一、场景基础设施 (Scene & Furniture · 3/4 俯视桌板厚度与双版桌布)", [
            ("scene/scene_table_wood.png", "长木桌 (128x72) 3D进深操作台"),
            ("scene/scene_table_cloth_runner.png", "覆盖版桌布 (Runner) 显露木边"),
            ("scene/scene_table_cloth_drape.png", "下垂版桌布 (Full Drape) 重力褶皱"),
            ("props/prop_small_stool.png", "小木凳 (34x36) 人体工学比例"),
        ]),
        ("二、检测设备与工具 (Inspection Tools & Machines · 真实三面体与平放接触面)", [
            ("props/prop_stone_cutter.png", "台式切石机 (38x34) 铸铁底座/锯片"),
            ("props/prop_digital_scale.png", "精密电子秤 (32x22) 椭圆称盘/LCD"),
            ("props/prop_flashlight.png", "强光手电 (28x14) 六角防滚/平卧接触"),
            ("props/prop_magnifier.png", "看料放大镜 (26x18) 黄铜框/双点接触"),
        ]),
        ("三、3D原石与翡翠宝石 (Gems & Volumetric Stones · 饱满体积极致水头)", [
            ("gems/gem_raw_stone_gray.png", "灰皮未开窗原石 (26x20) 风化砂壳"),
            ("gems/gem_raw_stone_marked.png", "切线划线原石 (26x20) 记号规划"),
            ("gems/gem_raw_stone_open_green.png", "开窗露绿原石 (26x20) 帝王绿水头"),
            ("gems/gem_jade_imperial_green.png", "帝王绿蛋面 (18x14) SSS通透起荧"),
            ("gems/gem_jade_white.png", "羊脂白玉蛋面 (18x14) 温润凝脂"),
            ("gems/gem_jade_purple.png", "紫罗兰春带彩 (18x14) 优雅粉紫"),
            ("gems/gem_jade_floating_flower.png", "冰种飘花翡翠 (18x14) 藓花碎斑"),
            ("gems/gem_jade_bangle.png", "圆条翡翠手镯 (28x18) 3/4透视椭圆环"),
        ]),
        ("四、摊位招牌与精修气泡 (Signs & Dialogue Bubbles · 稳固三角架与柔和倒角)", [
            ("signs/sign_browse_freely.png", "随便看看招牌 (40x44) 三角木斜撑"),
            ("signs/sign_one_cut_rich_or_broke.png", "一刀穷富告示牌 (42x44) 警示立牌"),
            ("signs/bubble_waiting.png", "等客中气泡 (56x42) 沙漏精细倒角"),
            ("signs/bubble_opened_green.png", "出绿大涨气泡 (56x42) 宝石高光"),
            ("signs/bubble_looks_good.png", "品相好点赞气泡 (56x42) 柔和投影"),
        ])
    ]

    sheet_w = 840
    row_height = 110
    sheet_h = 48 + len(groups) * (row_height + 34) + 30

    board = make_checkerboard_panel(sheet_w, sheet_h, cell_size=12,
                                    c1=(255, 255, 255, 255), c2=(243, 245, 248, 255))
    draw = ImageDraw.Draw(board)

    # Title Header
    draw.rectangle([0, 0, sheet_w, 42], fill=(30, 41, 59, 255))
    draw.text((20, 12), "FLORK JADE STALL · REFINED COMPONENT SHOWCASE (3/4 PERSPECTIVE & SPATIAL PHYSICS)",
              fill=(255, 255, 255, 255))

    cur_y = 50
    for grp_title, items in groups:
        draw.rectangle([16, cur_y, sheet_w - 16, cur_y + 22], fill=(226, 232, 240, 255))
        draw.text((22, cur_y + 4), grp_title, fill=(15, 23, 42, 255))
        cur_y += 28

        cur_x = 24
        for rel_path, caption in items:
            full_p = os.path.join(base_dir, rel_path)
            if not os.path.exists(full_p):
                continue
            img = Image.open(full_p).convert("RGBA")

            slot_w = max(img.width + 16, 76)
            slot_h = 76
            draw.rectangle([cur_x, cur_y, cur_x + slot_w, cur_y + slot_h], outline=(203, 213, 225, 255), width=1)

            px = cur_x + (slot_w - img.width) // 2
            py = cur_y + (slot_h - img.height) - 8
            board.alpha_composite(img, (px, py))

            draw.text((cur_x, cur_y + slot_h + 3), caption, fill=(71, 85, 105, 255))

            cur_x += slot_w + 14
            if cur_x + 90 > sheet_w:
                cur_x = 24
                cur_y += slot_h + 24

        cur_y += slot_h + 30

    board.save(out_1x, "PNG")
    board_4x = board.resize((sheet_w * 4, sheet_h * 4), resample=Image.Resampling.NEAREST)
    board_4x.save(out_4x, "PNG")
    print(f"Component showcase saved: {out_1x} and {out_4x}")

def build_spatial_assembly_test(base_dir: str, out_1x: str, out_4x: str):
    """
    Renders a dedicated, small correct assembly corner test to verify spatial logic:
    Table + Cloth Runner + Scale + Open Green Stone + Flashlight + Gem + Browse Signboard.
    
    Correction per user instruction:
    - Signboard is moved to the open ground to the left of the stall.
    - Signboard feet touch the floor on the EXACT SAME HORIZONTAL BASELINE (Y = 114) as the table's front feet!
    """
    canvas_w, canvas_h = 230, 140
    board = make_checkerboard_panel(canvas_w, canvas_h, cell_size=8,
                                    c1=(250, 252, 255, 255), c2=(240, 244, 248, 255))
    draw = ImageDraw.Draw(board)

    # 1. Load components
    table_wood = Image.open(os.path.join(base_dir, "scene", "scene_table_wood.png")).convert("RGBA")
    cloth_runner = Image.open(os.path.join(base_dir, "scene", "scene_table_cloth_runner.png")).convert("RGBA")
    scale = Image.open(os.path.join(base_dir, "props", "prop_digital_scale.png")).convert("RGBA")
    stone_open = Image.open(os.path.join(base_dir, "gems", "gem_raw_stone_open_green.png")).convert("RGBA")
    flashlight = Image.open(os.path.join(base_dir, "props", "prop_flashlight.png")).convert("RGBA")
    gem_imperial = Image.open(os.path.join(base_dir, "gems", "gem_jade_imperial_green.png")).convert("RGBA")
    sign_browse = Image.open(os.path.join(base_dir, "signs", "sign_browse_freely.png")).convert("RGBA")
    stool = Image.open(os.path.join(base_dir, "props", "prop_small_stool.png")).convert("RGBA")

    # 2. Physics & Ground Baseline Coordinates:
    # Table placement: tbl_x = 86, tbl_y = 44
    # Table lowest solid foot pixel offset inside image is 70 -> Ground Line Y = 44 + 70 = 114!
    tbl_x, tbl_y = 86, 44

    # Signboard placement on open ground to the left:
    # Sign lowest solid foot pixel offset inside image is 43 -> sign_y = 114 - 43 = 71!
    sign_x, sign_y = 22, 71

    # Layer 0: Stool behind table on the right
    board.alpha_composite(stool, (tbl_x + 104, tbl_y + 3))

    # Layer 1: Long Wooden Table (Base skeleton)
    board.alpha_composite(table_wood, (tbl_x, tbl_y))

    # Layer 2: Tablecloth Runner across center of tabletop
    board.alpha_composite(cloth_runner, (tbl_x, tbl_y))

    # Layer 3: Signboard on open ground to the left (same ground baseline Y=114)
    board.alpha_composite(sign_browse, (sign_x, sign_y))

    # Layer 4: Items placed on Tabletop
    # A. Digital Scale on left operation zone
    board.alpha_composite(scale, (tbl_x + 18, tbl_y + 10))

    # B. Open Green Rough Stone resting firmly on scale dish
    board.alpha_composite(stone_open, (tbl_x + 21, tbl_y + 1))

    # C. Strong Flashlight lying flat on table beside scale
    board.alpha_composite(flashlight, (tbl_x + 56, tbl_y + 18))

    # D. Polished Imperial Green Gemstone resting near front edge
    board.alpha_composite(gem_imperial, (tbl_x + 88, tbl_y + 20))

    # 3. Floor Baseline Indicator (dotted guide line highlighting the shared ground plane)
    for gx in range(16, 218, 4):
        board.putpixel((gx, 114), (239, 68, 68, 160))

    # Header Banner
    draw.rectangle([0, 0, canvas_w, 20], fill=(15, 23, 42, 230))
    draw.text((8, 5), "SPATIAL PHYSICS TEST · 地面水平基线对齐 (Y=114)", fill=(255, 255, 255, 255))
    draw.text((150, 5), "[红虚线=地面基准]", fill=(252, 165, 165, 255))

    # Save 1X and 4X
    board.save(out_1x, "PNG")
    board_4x = board.resize((canvas_w * 4, canvas_h * 4), resample=Image.Resampling.NEAREST)
    board_4x.save(out_4x, "PNG")

    # Also save clean version without dotted line
    board_clean = make_checkerboard_panel(canvas_w, canvas_h, cell_size=8,
                                          c1=(250, 252, 255, 255), c2=(240, 244, 248, 255))
    board_clean.alpha_composite(stool, (tbl_x + 104, tbl_y + 3))
    board_clean.alpha_composite(table_wood, (tbl_x, tbl_y))
    board_clean.alpha_composite(cloth_runner, (tbl_x, tbl_y))
    board_clean.alpha_composite(sign_browse, (sign_x, sign_y))
    board_clean.alpha_composite(scale, (tbl_x + 18, tbl_y + 10))
    board_clean.alpha_composite(stone_open, (tbl_x + 21, tbl_y + 1))
    board_clean.alpha_composite(flashlight, (tbl_x + 56, tbl_y + 18))
    board_clean.alpha_composite(gem_imperial, (tbl_x + 88, tbl_y + 20))
    draw_c = ImageDraw.Draw(board_clean)
    draw_c.rectangle([0, 0, canvas_w, 20], fill=(15, 23, 42, 230))
    draw_c.text((8, 5), "SPATIAL PHYSICS TEST · 无辅助线纯净实景版", fill=(255, 255, 255, 255))
    
    clean_out_1x = out_1x.replace(".png", "_clean.png")
    clean_out_4x = out_4x.replace(".png", "_clean.png")
    board_clean.save(clean_out_1x, "PNG")
    board_clean_4x = board_clean.resize((canvas_w * 4, canvas_h * 4), resample=Image.Resampling.NEAREST)
    board_clean_4x.save(clean_out_4x, "PNG")

    print(f"Spatial assembly tests saved: {out_1x}, {out_4x}, {clean_out_4x}")

if __name__ == "__main__":
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    prev_dir = os.path.join(base_dir, "previews")

    showcase_1x = os.path.join(prev_dir, "COMPONENT_SHOWCASE_1x.png")
    showcase_4x = os.path.join(prev_dir, "COMPONENT_SHOWCASE.png")
    test_1x = os.path.join(prev_dir, "SPATIAL_ASSEMBLY_TEST_1x.png")
    test_4x = os.path.join(prev_dir, "SPATIAL_ASSEMBLY_TEST.png")

    build_component_showcase(base_dir, showcase_1x, showcase_4x)
    build_spatial_assembly_test(base_dir, test_1x, test_4x)
