"""
draw_scene.py - Generates scene elements: Wooden Table, Gray Tablecloth, Complete Table, and Small Stool.
"""

import os
from pixel_canvas import (
    PixelCanvas, COLOR_BLACK, COLOR_DARK_GRAY,
    WOOD_HIGH, WOOD_MID, WOOD_DARK, WOOD_DEEP,
    CLOTH_HIGH, CLOTH_MID, CLOTH_DARK, CLOTH_DEEP
)

def generate_table_wood(out_path: str):
    canvas = PixelCanvas(128, 64)

    # 1. Back legs (darker, in shadow)
    # Left back leg
    canvas.rect(26, 32, 5, 22, fill=WOOD_DEEP, outline=COLOR_BLACK)
    # Right back leg
    canvas.rect(98, 32, 5, 22, fill=WOOD_DEEP, outline=COLOR_BLACK)
    # Back crossbar
    canvas.rect(28, 44, 72, 4, fill=WOOD_DEEP, outline=COLOR_BLACK)

    # 2. Front legs
    # Left front leg: x=14 to x=20, y=34 to y=60
    canvas.rect(14, 34, 7, 26, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.vline(15, 35, 59, WOOD_HIGH)
    canvas.vline(20, 35, 59, WOOD_DARK)
    # Right front leg: x=107 to x=113, y=34 to y=60
    canvas.rect(107, 34, 7, 26, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.vline(108, 35, 59, WOOD_HIGH)
    canvas.vline(113, 35, 59, WOOD_DARK)

    # Front crossbar under tabletop
    canvas.rect(21, 35, 86, 4, fill=WOOD_DARK, outline=COLOR_BLACK)

    # 3. Tabletop Surface (y=24 to y=30)
    # Top surface plane (perspective depth)
    for y in range(24, 31):
        x_pad = int((30 - y) * 0.8) # slight taper
        x0 = 8 + x_pad
        x1 = 120 - x_pad
        color = WOOD_HIGH if y == 24 else (WOOD_MID if y < 29 else WOOD_DARK)
        canvas.hline(x0, x1, y, color)
        canvas.set_pixel(x0, y, COLOR_BLACK)
        canvas.set_pixel(x1, y, COLOR_BLACK)
    canvas.hline(14, 114, 24, COLOR_BLACK) # top back edge

    # Tabletop front fascia / thickness (y=31 to y=35)
    canvas.rect(7, 31, 115, 4, fill=WOOD_DARK, outline=COLOR_BLACK)
    canvas.hline(8, 120, 31, WOOD_HIGH) # top front highlight edge

    canvas.save(out_path)

def generate_table_cloth_gray(out_path: str):
    canvas = PixelCanvas(128, 48)

    # Tablecloth top surface (y=8 to y=14, x=16 to x=112)
    for y in range(8, 15):
        canvas.hline(18, 110, y, CLOTH_HIGH if y == 8 else CLOTH_MID)
        canvas.set_pixel(18, y, COLOR_BLACK)
        canvas.set_pixel(110, y, COLOR_BLACK)
    canvas.hline(18, 110, 8, COLOR_BLACK)

    # Tablecloth drape down (y=15 to y=38)
    # Natural folds with undulating bottom hem
    fold_crests = [25, 42, 60, 78, 96]
    for y in range(15, 36):
        canvas.hline(16, 112, y, CLOTH_MID)
        canvas.set_pixel(16, y, COLOR_BLACK)
        canvas.set_pixel(112, y, COLOR_BLACK)

        # Draw fold highlights and shadows
        for crest in fold_crests:
            canvas.set_pixel(crest, y, CLOTH_HIGH)
            canvas.set_pixel(crest + 1, y, CLOTH_HIGH)
            canvas.set_pixel(crest + 3, y, CLOTH_DARK)
            canvas.set_pixel(crest + 4, y, CLOTH_DEEP)

    # Scalloped bottom hem (y=36 to y=40)
    for x in range(16, 113):
        # gentle sine wave for hem
        import math
        offset = int(math.sin((x - 16) * 0.3) * 2.5)
        hem_y = 36 + offset
        canvas.vline(x, 35, hem_y, CLOTH_MID)
        canvas.set_pixel(x, hem_y, COLOR_BLACK)

    canvas.save(out_path)

def generate_table_complete(out_path: str):
    # Combine wood table and gray tablecloth
    canvas = PixelCanvas(128, 64)

    # 1. Back legs
    canvas.rect(26, 32, 5, 22, fill=WOOD_DEEP, outline=COLOR_BLACK)
    canvas.rect(98, 32, 5, 22, fill=WOOD_DEEP, outline=COLOR_BLACK)
    canvas.rect(28, 44, 72, 4, fill=WOOD_DEEP, outline=COLOR_BLACK)

    # 2. Front legs lower part (visible below tablecloth)
    canvas.rect(14, 48, 7, 12, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.vline(15, 48, 59, WOOD_HIGH)
    canvas.vline(20, 48, 59, WOOD_DARK)

    canvas.rect(107, 48, 7, 12, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.vline(108, 48, 59, WOOD_HIGH)
    canvas.vline(113, 48, 59, WOOD_DARK)

    # 3. Draped Tablecloth over the entire top and front
    # Top surface (y=24 to y=30)
    for y in range(24, 31):
        canvas.hline(12, 116, y, CLOTH_HIGH if y == 24 else CLOTH_MID)
        canvas.set_pixel(12, y, COLOR_BLACK)
        canvas.set_pixel(116, y, COLOR_BLACK)
    canvas.hline(12, 116, 24, COLOR_BLACK)

    # Front drape (y=31 to y=48)
    fold_crests = [24, 42, 62, 82, 102]
    for y in range(31, 46):
        canvas.hline(10, 118, y, CLOTH_MID)
        canvas.set_pixel(10, y, COLOR_BLACK)
        canvas.set_pixel(118, y, COLOR_BLACK)
        for crest in fold_crests:
            canvas.set_pixel(crest, y, CLOTH_HIGH)
            canvas.set_pixel(crest + 1, y, CLOTH_HIGH)
            canvas.set_pixel(crest + 3, y, CLOTH_DARK)
            canvas.set_pixel(crest + 4, y, CLOTH_DEEP)

    # Scalloped bottom hem
    import math
    for x in range(10, 119):
        offset = int(math.sin((x - 10) * 0.28) * 2.2)
        hem_y = 46 + offset
        canvas.vline(x, 45, hem_y, CLOTH_MID)
        canvas.set_pixel(x, hem_y, COLOR_BLACK)

    canvas.save(out_path)

def generate_small_stool(out_path: str):
    canvas = PixelCanvas(32, 28)

    # Stool top seat: round/oval wooden seat (y=6 to y=10, x=6 to x=25)
    canvas.rect(7, 7, 18, 4, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.hline(8, 23, 7, WOOD_HIGH)
    canvas.hline(7, 24, 10, WOOD_DARK)

    # 4 Legs
    # Back legs (darker)
    canvas.line(10, 11, 8, 23, WOOD_DEEP, width=2)
    canvas.line(21, 11, 23, 23, WOOD_DEEP, width=2)
    # Front legs
    canvas.line(11, 11, 9, 25, WOOD_MID, width=2)
    canvas.line(20, 11, 22, 25, WOOD_MID, width=2)

    # Cross rung
    canvas.hline(9, 22, 18, WOOD_DARK)
    canvas.hline(9, 22, 19, COLOR_BLACK)

    canvas.save(out_path)

def generate_all_scene(scene_dir: str, props_dir: str):
    generate_table_wood(os.path.join(scene_dir, "scene_table_wood.png"))
    generate_table_cloth_gray(os.path.join(scene_dir, "scene_table_cloth_gray.png"))
    generate_table_complete(os.path.join(scene_dir, "scene_table_complete.png"))
    generate_small_stool(os.path.join(props_dir, "prop_small_stool.png"))
    print("Scene elements generated successfully!")
