"""
draw_signs_bubbles_fx.py - Generates signboards, dialogue bubbles, and visual effects.
"""

import os
from pixel_canvas import (
    PixelCanvas, COLOR_BLACK, COLOR_WHITE, COLOR_LIGHT_GRAY,
    COLOR_MID_GRAY, COLOR_DARK_GRAY,
    WOOD_HIGH, WOOD_MID, WOOD_DARK, WOOD_DEEP,
    JADE_SPECULAR, JADE_HIGH, JADE_MID, JADE_DEEP, JADE_OUTLINE
)

# ----------------- Signs (56x44) -----------------

def draw_sign_board_base(canvas: PixelCanvas):
    # Two wooden posts at bottom
    canvas.rect(12, 28, 4, 12, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.rect(40, 28, 4, 12, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.rect(8, 39, 12, 2, fill=WOOD_DARK, outline=COLOR_BLACK) # Feet
    canvas.rect(36, 39, 12, 2, fill=WOOD_DARK, outline=COLOR_BLACK)

    # Main wooden board (x=4 to x=51, y=5 to y=29)
    canvas.rect(4, 5, 48, 25, fill=WOOD_HIGH, outline=COLOR_BLACK)
    canvas.rect(6, 7, 44, 21, fill=(254, 243, 199, 255), outline=WOOD_DARK) # Inner cream surface

def generate_sign_browse_freely(out_path: str):
    canvas = PixelCanvas(56, 44)
    draw_sign_board_base(canvas)

    # Header banner "随便看看" / "BROWSE"
    # Red corner ribbons
    canvas.set_pixel(6, 7, (239, 68, 68, 255))
    canvas.set_pixel(7, 7, (239, 68, 68, 255))
    canvas.set_pixel(6, 8, (239, 68, 68, 255))
    canvas.set_pixel(49, 7, (239, 68, 68, 255))
    canvas.set_pixel(48, 7, (239, 68, 68, 255))
    canvas.set_pixel(49, 8, (239, 68, 68, 255))

    # Icon: Jade cabochon in center
    canvas.ellipse(28, 14, 5, 4, fill=JADE_MID, outline=JADE_OUTLINE)
    canvas.set_pixel(26, 13, JADE_SPECULAR)

    # Pixel text "BROWSE" (3x5 pixel font)
    # B
    canvas.draw_bitmap(10, 21, ["## ", "# #", "## ", "# #", "## "], {"#": COLOR_BLACK, " ": None})
    # R
    canvas.draw_bitmap(15, 21, ["## ", "# #", "## ", "# #", "# #"], {"#": COLOR_BLACK, " ": None})
    # O
    canvas.draw_bitmap(20, 21, ["###", "# #", "# #", "# #", "###"], {"#": COLOR_BLACK, " ": None})
    # W
    canvas.draw_bitmap(25, 21, ["# #", "# #", "# #", "###", "# #"], {"#": COLOR_BLACK, " ": None})
    # S
    canvas.draw_bitmap(30, 21, ["###", "#  ", "###", "  #", "###"], {"#": COLOR_BLACK, " ": None})
    # E
    canvas.draw_bitmap(35, 21, ["###", "#  ", "## ", "#  ", "###"], {"#": COLOR_BLACK, " ": None})
    # Smiley
    canvas.draw_bitmap(41, 21, ["# #", "   ", "# #", " # "], {"#": (220, 38, 38, 255), " ": None})

    canvas.save(out_path)

def generate_sign_one_cut(out_path: str):
    canvas = PixelCanvas(56, 44)
    draw_sign_board_base(canvas)

    # Icon: Split rock in center (left half dark gray, right half neon emerald green!)
    # Left half (broke)
    canvas.rect(23, 10, 4, 7, fill=(100, 116, 139, 255), outline=COLOR_BLACK)
    # Right half (rich!)
    canvas.rect(29, 10, 4, 7, fill=JADE_MID, outline=JADE_OUTLINE)
    canvas.set_pixel(29, 11, JADE_SPECULAR)

    # Text: "1 CUT" (Top) and "RICH" (Bottom)
    # 1
    canvas.draw_bitmap(10, 11, [" # ", "## ", " # ", " # ", "###"], {"#": (220, 38, 38, 255), " ": None})
    # CUT
    canvas.draw_bitmap(37, 11, ["###", "#  ", "#  ", "###"], {"#": COLOR_BLACK, " ": None})
    canvas.draw_bitmap(42, 11, ["# #", "# #", "# #", "###"], {"#": COLOR_BLACK, " ": None})
    canvas.draw_bitmap(47, 11, ["###", " # ", " # ", " # "], {"#": COLOR_BLACK, " ": None})

    # "RICH / BROKE" banner
    canvas.draw_bitmap(13, 21, ["## ", "# #", "## ", "# #", "# #"], {"#": (22, 163, 74, 255), " ": None}) # R
    canvas.draw_bitmap(18, 21, ["###", " # ", " # ", " # ", "###"], {"#": (22, 163, 74, 255), " ": None}) # I
    canvas.draw_bitmap(23, 21, ["###", "#  ", "#  ", "###"], {"#": (22, 163, 74, 255), " ": None}) # C
    canvas.draw_bitmap(28, 21, ["# #", "# #", "###", "# #", "# #"], {"#": (22, 163, 74, 255), " ": None}) # H
    canvas.set_pixel(33, 23, (220, 38, 38, 255)) # !
    canvas.set_pixel(33, 25, (220, 38, 38, 255))
    canvas.draw_bitmap(37, 21, ["## ", "# #", "## ", "# #", "## "], {"#": (100, 116, 139, 255), " ": None}) # B
    canvas.draw_bitmap(42, 21, ["## ", "# #", "## ", "# #", "# #"], {"#": (100, 116, 139, 255), " ": None}) # R

    canvas.save(out_path)

def generate_sign_goal_green(out_path: str):
    canvas = PixelCanvas(56, 44)
    draw_sign_board_base(canvas)

    # Crown + Big Imperial Green Cabochon
    # Crown
    canvas.draw_bitmap(24, 8, [
        "# # #",
        "#####",
        " ### "
    ], {"#": (245, 158, 11, 255), " ": None})

    # Big Gem
    canvas.ellipse(28, 15, 6, 4, fill=JADE_MID, outline=JADE_OUTLINE)
    canvas.set_pixel(26, 14, JADE_SPECULAR)

    # Text "GOAL: GREEN"
    # G
    canvas.draw_bitmap(8, 21, ["###", "#  ", "# #", "###"], {"#": COLOR_BLACK, " ": None})
    # O
    canvas.draw_bitmap(13, 21, ["###", "# #", "# #", "###"], {"#": COLOR_BLACK, " ": None})
    # A
    canvas.draw_bitmap(18, 21, ["###", "# #", "###", "# #"], {"#": COLOR_BLACK, " ": None})
    # L
    canvas.draw_bitmap(23, 21, ["#  ", "#  ", "#  ", "###"], {"#": COLOR_BLACK, " ": None})
    # :
    canvas.set_pixel(27, 22, COLOR_BLACK)
    canvas.set_pixel(27, 24, COLOR_BLACK)
    # GREEN
    canvas.draw_bitmap(31, 21, ["###", "#  ", "# #", "###"], {"#": (22, 163, 74, 255), " ": None})
    canvas.draw_bitmap(36, 21, ["## ", "# #", "## ", "# #"], {"#": (22, 163, 74, 255), " ": None})
    canvas.draw_bitmap(41, 21, ["###", "## ", "#  ", "###"], {"#": (22, 163, 74, 255), " ": None})

    canvas.save(out_path)

# ----------------- Bubbles (64x48) -----------------

def draw_bubble_base(canvas: PixelCanvas):
    # Rounded rectangular speech bubble with pointer tail
    # Main bubble (x=4 to x=59, y=4 to y=36)
    canvas.rect(6, 4, 52, 33, fill=COLOR_WHITE, outline=None)
    # 4 rounded corners
    canvas.rect(4, 6, 56, 29, fill=COLOR_WHITE, outline=None)

    # Outline
    canvas.hline(6, 57, 4, COLOR_BLACK)
    canvas.hline(6, 57, 36, COLOR_BLACK)
    canvas.vline(4, 6, 34, COLOR_BLACK)
    canvas.vline(59, 6, 34, COLOR_BLACK)
    # Corner pixels
    canvas.set_pixel(5, 5, COLOR_BLACK)
    canvas.set_pixel(58, 5, COLOR_BLACK)
    canvas.set_pixel(5, 35, COLOR_BLACK)
    canvas.set_pixel(58, 35, COLOR_BLACK)

    # Pointer tail pointing down at (18, 36) -> (14, 43)
    canvas.polygon = None # manual tail
    tail_pts = [(18, 37), (19, 37), (20, 37), (17, 38), (18, 38), (19, 38),
                (16, 39), (17, 39), (15, 40), (16, 40), (14, 41), (15, 41), (13, 42), (12, 43)]
    for tx, ty in tail_pts:
        canvas.set_pixel(tx, ty, COLOR_WHITE)
    canvas.line(21, 37, 13, 44, COLOR_BLACK, width=1)
    canvas.line(16, 37, 12, 44, COLOR_BLACK, width=1)

def generate_bubble_waiting(out_path: str):
    canvas = PixelCanvas(64, 48)
    draw_bubble_base(canvas)

    # Hourglass icon (x=10, y=14)
    canvas.draw_bitmap(10, 14, [
        "#####",
        " # # ",
        "  #  ",
        " #*# ",
        "#####"
    ], {"#": COLOR_DARK_GRAY, "*": (234, 179, 8, 255), " ": None})

    # Text "WAITING..."
    text = "WAITING"
    # Simple 3x5 font rendering
    font = {
        "W": ["# #", "# #", "###", "# #"],
        "A": [" # ", "###", "# #", "# #"],
        "I": ["###", " # ", " # ", "###"],
        "T": ["###", " # ", " # ", " # "],
        "N": ["## ", "# #", "# #", "# #"],
        "G": ["###", "#  ", "# #", "###"]
    }
    cur_x = 20
    for ch in text:
        if ch in font:
            canvas.draw_bitmap(cur_x, 15, font[ch], {"#": COLOR_BLACK, " ": None})
        cur_x += 5
    # Dots
    canvas.set_pixel(54, 18, COLOR_BLACK)
    canvas.set_pixel(56, 18, COLOR_BLACK)

    canvas.save(out_path)

def generate_bubble_looks_good(out_path: str):
    canvas = PixelCanvas(64, 48)
    draw_bubble_base(canvas)

    # Thumbs up icon (x=10, y=13)
    canvas.draw_bitmap(10, 13, [
        "  ## ",
        "  ## ",
        "#####",
        "#####",
        " ### "
    ], {"#": (34, 197, 94, 255), " ": None})

    # Text "LOOKS GOOD!"
    canvas.draw_bitmap(20, 15, ["#  ", "#  ", "#  ", "###"], {"#": COLOR_BLACK, " ": None}) # L
    canvas.draw_bitmap(25, 15, ["###", "# #", "# #", "###"], {"#": COLOR_BLACK, " ": None}) # O
    canvas.draw_bitmap(30, 15, ["###", "# #", "# #", "###"], {"#": COLOR_BLACK, " ": None}) # O
    canvas.draw_bitmap(35, 15, ["# #", "## ", "# #", "# #"], {"#": COLOR_BLACK, " ": None}) # K
    canvas.draw_bitmap(40, 15, ["###", "#  ", "###", "  #", "###"], {"#": COLOR_BLACK, " ": None}) # S
    canvas.draw_bitmap(46, 15, ["###", "#  ", "# #", "###"], {"#": (34, 197, 94, 255), " ": None}) # G
    canvas.draw_bitmap(51, 15, ["###", "# #", "# #", "###"], {"#": (34, 197, 94, 255), " ": None}) # O
    canvas.draw_bitmap(56, 15, ["###", "# #", "# #", "###"], {"#": (34, 197, 94, 255), " ": None}) # O

    canvas.save(out_path)

def generate_bubble_cutting(out_path: str):
    canvas = PixelCanvas(64, 48)
    draw_bubble_base(canvas)

    # Circular Saw icon
    canvas.ellipse(14, 18, 5, 5, fill=(148, 163, 184, 255), outline=COLOR_BLACK)
    canvas.set_pixel(14, 18, COLOR_BLACK)

    # Spark particles
    canvas.set_pixel(8, 14, (239, 68, 68, 255))
    canvas.set_pixel(20, 13, (245, 158, 11, 255))

    # Text "CUTTING..."
    words = ["CUTTING"]
    cur_x = 24
    font = {
        "C": ["###", "#  ", "#  ", "###"],
        "U": ["# #", "# #", "# #", "###"],
        "T": ["###", " # ", " # ", " # "],
        "I": ["###", " # ", " # ", "###"],
        "N": ["## ", "# #", "# #", "# #"],
        "G": ["###", "#  ", "# #", "###"]
    }
    for ch in "CUTTING":
        if ch in font:
            canvas.draw_bitmap(cur_x, 15, font[ch], {"#": COLOR_BLACK, " ": None})
        cur_x += 4

    canvas.save(out_path)

def generate_bubble_opened_green(out_path: str):
    canvas = PixelCanvas(64, 48)
    draw_bubble_base(canvas)

    # Gem + Sparkle icon
    canvas.ellipse(14, 18, 5, 4, fill=JADE_HIGH, outline=JADE_OUTLINE)
    canvas.set_pixel(13, 17, JADE_SPECULAR)
    canvas.set_pixel(9, 13, (34, 197, 94, 255))
    canvas.set_pixel(19, 12, (34, 197, 94, 255))

    # Text "OPENED GREEN!" in emerald green
    canvas.draw_bitmap(23, 14, ["###", "#  ", "# #", "###"], {"#": (22, 163, 74, 255), " ": None}) # G
    canvas.draw_bitmap(28, 14, ["## ", "# #", "## ", "# #"], {"#": (22, 163, 74, 255), " ": None}) # R
    canvas.draw_bitmap(33, 14, ["###", "## ", "#  ", "###"], {"#": (22, 163, 74, 255), " ": None}) # E
    canvas.draw_bitmap(38, 14, ["###", "## ", "#  ", "###"], {"#": (22, 163, 74, 255), " ": None}) # E
    canvas.draw_bitmap(43, 14, ["## ", "# #", "# #", "# #"], {"#": (22, 163, 74, 255), " ": None}) # N
    # Big exclamation marks
    canvas.draw_bitmap(49, 14, ["#", "#", "#", " ", "#"], {"#": (220, 38, 38, 255), " ": None})
    canvas.draw_bitmap(52, 14, ["#", "#", "#", " ", "#"], {"#": (220, 38, 38, 255), " ": None})
    canvas.draw_bitmap(55, 14, ["#", "#", "#", " ", "#"], {"#": (220, 38, 38, 255), " ": None})

    canvas.save(out_path)

def generate_bubble_oops(out_path: str):
    canvas = PixelCanvas(64, 48)
    draw_bubble_base(canvas)

    # Broken Stone Icon
    canvas.rect(10, 15, 4, 6, fill=(113, 113, 122, 255), outline=COLOR_BLACK)
    canvas.rect(16, 17, 4, 5, fill=(113, 113, 122, 255), outline=COLOR_BLACK)
    canvas.line(13, 14, 16, 22, (239, 68, 68, 255), width=1) # Crack line

    # Text "OOPS..."
    canvas.draw_bitmap(25, 15, ["###", "# #", "# #", "###"], {"#": (185, 28, 28, 255), " ": None}) # O
    canvas.draw_bitmap(31, 15, ["###", "# #", "# #", "###"], {"#": (185, 28, 28, 255), " ": None}) # O
    canvas.draw_bitmap(37, 15, ["###", "# #", "###", "#  ", "#  "], {"#": (185, 28, 28, 255), " ": None}) # P
    canvas.draw_bitmap(43, 15, ["###", "#  ", "###", "  #", "###"], {"#": (185, 28, 28, 255), " ": None}) # S
    canvas.set_pixel(50, 18, COLOR_BLACK)
    canvas.set_pixel(53, 18, COLOR_BLACK)
    canvas.set_pixel(56, 18, COLOR_BLACK)

    canvas.save(out_path)

# ----------------- Visual Effects -----------------

def generate_fx_green_sparkle(out_path: str):
    canvas = PixelCanvas(24, 24)
    # 4-point radiant diamond star in center (12, 12)
    cx, cy = 12, 12
    # Vertical beam
    canvas.vline(cx, cy - 8, cy + 8, JADE_HIGH)
    canvas.vline(cx, cy - 4, cy + 4, JADE_SPECULAR)
    # Horizontal beam
    canvas.hline(cx - 8, cx + 8, cy, JADE_HIGH)
    canvas.hline(cx - 4, cx + 4, cy, JADE_SPECULAR)

    # Core center
    canvas.rect(cx - 1, cy - 1, 3, 3, fill=COLOR_WHITE)

    # 4 diagonal corner glints
    canvas.set_pixel(cx - 3, cy - 3, JADE_MID)
    canvas.set_pixel(cx + 3, cy - 3, JADE_MID)
    canvas.set_pixel(cx - 3, cy + 3, JADE_MID)
    canvas.set_pixel(cx + 3, cy + 3, JADE_MID)

    # Satellite sparkles
    canvas.set_pixel(4, 5, JADE_HIGH)
    canvas.set_pixel(19, 18, JADE_HIGH)

    canvas.save(out_path)

def generate_fx_sweat_drop(out_path: str):
    canvas = PixelCanvas(16, 20)
    # Teardrop sweat bead (pointing up, bulging down)
    SWEAT_BLUE = (56, 189, 248, 255)
    SWEAT_DEEP = (2, 132, 199, 255)
    SWEAT_HIGH = (255, 255, 255, 255)

    pts = [
        (8, 4),
        (7, 5), (8, 5), (9, 5),
        (6, 6), (7, 6), (8, 6), (9, 6), (10, 6),
        (5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7), (11, 7),
        (5, 8), (6, 8), (7, 8), (8, 8), (9, 8), (10, 8), (11, 8),
        (5, 9), (6, 9), (7, 9), (8, 9), (9, 9), (10, 9), (11, 9),
        (6, 10), (7, 10), (8, 10), (9, 10), (10, 10),
        (7, 11), (8, 11), (9, 11)
    ]
    for px, py in pts:
        canvas.set_pixel(px, py, SWEAT_BLUE)

    # Specular white curve on top-left
    canvas.set_pixel(7, 6, SWEAT_HIGH)
    canvas.set_pixel(6, 7, SWEAT_HIGH)
    canvas.set_pixel(6, 8, SWEAT_HIGH)

    # Outline
    canvas.set_pixel(8, 3, COLOR_BLACK)
    canvas.set_pixel(7, 4, COLOR_BLACK)
    canvas.set_pixel(9, 4, COLOR_BLACK)
    canvas.set_pixel(5, 6, COLOR_BLACK)
    canvas.set_pixel(11, 6, COLOR_BLACK)
    canvas.vline(4, 7, 9, COLOR_BLACK)
    canvas.vline(12, 7, 9, COLOR_BLACK)
    canvas.set_pixel(5, 10, COLOR_BLACK)
    canvas.set_pixel(11, 10, COLOR_BLACK)
    canvas.set_pixel(6, 11, COLOR_BLACK)
    canvas.set_pixel(10, 11, COLOR_BLACK)
    canvas.hline(7, 9, 12, COLOR_BLACK)

    canvas.save(out_path)

def generate_fx_stone_dust(out_path: str):
    canvas = PixelCanvas(32, 24)
    # Clouds of stone cutting dust and sparks
    DUST_LIGHT = (226, 232, 240, 255)
    DUST_MID = (148, 163, 184, 255)
    DUST_DARK = (100, 116, 139, 255)
    SPARK = (245, 158, 11, 255)

    # Dust puffs
    puffs = [(10, 12, 5), (18, 10, 6), (24, 14, 4)]
    for cx, cy, r in puffs:
        canvas.ellipse(cx, cy, r, r, fill=DUST_MID, outline=None)
        canvas.ellipse(cx - 1, cy - 1, r - 2, r - 2, fill=DUST_LIGHT, outline=None)

    # Flying stone debris flecks
    canvas.rect(4, 8, 2, 2, fill=DUST_DARK)
    canvas.rect(14, 4, 2, 2, fill=DUST_DARK)
    canvas.rect(26, 6, 2, 2, fill=DUST_DARK)
    canvas.set_pixel(8, 5, SPARK)
    canvas.set_pixel(22, 4, SPARK)
    canvas.set_pixel(28, 10, SPARK)

    canvas.save(out_path)

def generate_fx_dark_cloud(out_path: str):
    canvas = PixelCanvas(36, 28)
    # Gloomy depression cloud (x=4 to x=31, y=4 to y=17)
    CLOUD_LIGHT = (100, 116, 139, 255)
    CLOUD_MID = (71, 85, 105, 255)
    CLOUD_DARK = (30, 41, 59, 255)
    RAIN_BLUE = (96, 165, 250, 255)

    # Cloud body (3 overlapping circles)
    canvas.ellipse(12, 11, 6, 5, fill=CLOUD_MID, outline=COLOR_BLACK)
    canvas.ellipse(20, 9, 7, 6, fill=CLOUD_MID, outline=COLOR_BLACK)
    canvas.ellipse(26, 12, 5, 4, fill=CLOUD_MID, outline=COLOR_BLACK)
    canvas.rect(8, 12, 22, 5, fill=CLOUD_MID, outline=None)
    canvas.hline(8, 29, 17, COLOR_BLACK)

    # Highlights & shades
    canvas.ellipse(19, 8, 4, 3, fill=CLOUD_LIGHT, outline=None)
    canvas.hline(9, 28, 16, CLOUD_DARK)

    # Rain streaks pointing down-left
    canvas.line(11, 19, 9, 25, RAIN_BLUE, width=1)
    canvas.line(18, 19, 16, 25, RAIN_BLUE, width=1)
    canvas.line(25, 19, 23, 25, RAIN_BLUE, width=1)

    canvas.save(out_path)

def generate_all_signs_bubbles_fx(signs_dir: str, bubbles_dir: str, fx_dir: str):
    # Signs
    generate_sign_browse_freely(os.path.join(signs_dir, "sign_browse_freely.png"))
    generate_sign_one_cut(os.path.join(signs_dir, "sign_one_cut_rich_or_broke.png"))
    generate_goal_imperial_green = generate_sign_goal_green
    generate_goal_imperial_green(os.path.join(signs_dir, "sign_goal_imperial_green.png"))

    # Bubbles (user requests: chat bubbles can be organized under signs or props or dedicated bubble folder)
    # We will export to props or signs or characters or both for maximum convenience
    generate_bubble_waiting(os.path.join(bubbles_dir, "bubble_waiting.png"))
    generate_bubble_looks_good(os.path.join(bubbles_dir, "bubble_looks_good.png"))
    generate_bubble_cutting(os.path.join(bubbles_dir, "bubble_cutting.png"))
    generate_bubble_opened_green(os.path.join(bubbles_dir, "bubble_opened_green.png"))
    generate_bubble_oops(os.path.join(bubbles_dir, "bubble_oops.png"))

    # FX
    generate_fx_green_sparkle(os.path.join(fx_dir, "fx_green_sparkle.png"))
    generate_fx_sweat_drop(os.path.join(fx_dir, "fx_sweat_drop.png"))
    generate_fx_stone_dust(os.path.join(fx_dir, "fx_stone_dust.png"))
    generate_fx_dark_cloud(os.path.join(fx_dir, "fx_dark_cloud.png"))
    print("Signs, Bubbles, and FX generated successfully!")
