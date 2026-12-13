"""
test_render_aligned_spatial.py
"""
import os
from PIL import Image, ImageDraw

def make_panel(w, h):
    im = Image.new("RGBA", (w, h))
    for y in range(0, h, 8):
        for x in range(0, w, 8):
            c = (250, 252, 255, 255) if ((x//8) + (y//8)) % 2 == 0 else (240, 244, 248, 255)
            im.paste(c, (x, y, x+8, y+8))
    return im

base_dir = "pixel_assets"
table_wood = Image.open(f"{base_dir}/scene/scene_table_wood.png").convert("RGBA")
cloth_runner = Image.open(f"{base_dir}/scene/scene_table_cloth_runner.png").convert("RGBA")
scale = Image.open(f"{base_dir}/props/prop_digital_scale.png").convert("RGBA")
stone_open = Image.open(f"{base_dir}/gems/gem_raw_stone_open_green.png").convert("RGBA")
flashlight = Image.open(f"{base_dir}/props/prop_flashlight.png").convert("RGBA")
gem_imperial = Image.open(f"{base_dir}/gems/gem_jade_imperial_green.png").convert("RGBA")
sign_browse = Image.open(f"{base_dir}/signs/sign_browse_freely.png").convert("RGBA")
stool = Image.open(f"{base_dir}/props/prop_small_stool.png").convert("RGBA")

w, h = 230, 140
board = make_panel(w, h)
draw = ImageDraw.Draw(board)

# Ground Baseline: Y = 114
# Table position: tbl_x = 86, tbl_y = 44 (table foot is 44 + 70 = 114)
tbl_x, tbl_y = 86, 44
# Sign position: sign_x = 22, sign_y = 71 (sign foot is 71 + 43 = 114)
sign_x, sign_y = 22, 71

# 1. Stool (behind table on right)
board.alpha_composite(stool, (tbl_x + 104, tbl_y + 3))

# 2. Table and Cloth
board.alpha_composite(table_wood, (tbl_x, tbl_y))
board.alpha_composite(cloth_runner, (tbl_x, tbl_y))

# 3. Sign on open ground to the left
board.alpha_composite(sign_browse, (sign_x, sign_y))

# 4. Tabletop Items
board.alpha_composite(scale, (tbl_x + 18, tbl_y + 10))
board.alpha_composite(stone_open, (tbl_x + 21, tbl_y + 1))
board.alpha_composite(flashlight, (tbl_x + 56, tbl_y + 18))
board.alpha_composite(gem_imperial, (tbl_x + 88, tbl_y + 20))

# Visual Ground Alignment Guide Line (dotted line showing horizontal baseline alignment)
# Dotted red/cyan baseline across ground plane at Y = 114
for gx in range(16, 218, 4):
    board.putpixel((gx, 114), (239, 68, 68, 180)) # red dotted line

# Header Banner
draw.rectangle([0, 0, w, 20], fill=(15, 23, 42, 230))
draw.text((8, 5), "SPATIAL PHYSICS TEST · 地面水平基线对齐 (Y=114)", fill=(255, 255, 255, 255))

board.save("pixel_assets/tools/test_aligned_spatial.png")
# 4X
board_4x = board.resize((w * 4, h * 4), resample=Image.Resampling.NEAREST)
board_4x.save("pixel_assets/tools/test_aligned_spatial_4x.png")
print("Rendered test_aligned_spatial.png successfully!")
