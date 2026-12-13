"""
draw_characters.py - Generates pixel art Flork character sprites (96x96 px).
"""

from pixel_canvas import PixelCanvas, COLOR_BLACK, COLOR_WHITE, COLOR_LIGHT_GRAY, COLOR_MID_GRAY

def draw_flork_base(canvas: PixelCanvas):
    """
    Draws the core Flork body and legs (without arms or mouth).
    Centered on 96x96 canvas, bottom anchor at (48, 88).
    """
    # 1. Legs (stick legs)
    # Left leg
    canvas.vline(40, 75, 87, COLOR_BLACK)
    canvas.vline(41, 75, 87, COLOR_BLACK)
    canvas.hline(37, 41, 87, COLOR_BLACK) # left foot
    # Right leg
    canvas.vline(55, 75, 87, COLOR_BLACK)
    canvas.vline(56, 75, 87, COLOR_BLACK)
    canvas.hline(55, 59, 87, COLOR_BLACK) # right foot

    # 2. Body shape profile:
    # A rounded sock-puppet column from y=20 down to y=76
    # Left edge x_left(y), Right edge x_right(y)
    body_profile = {}
    # Head dome
    head_pts = [
        (20, 42, 54),
        (21, 39, 57),
        (22, 37, 59),
        (23, 35, 61),
        (24, 34, 62),
        (25, 33, 63),
        (26, 32, 64),
        (27, 31, 65),
        (28, 30, 66),
        (29, 30, 66),
    ]
    for y, xl, xr in head_pts:
        body_profile[y] = (xl, xr)

    # Torso (y=30 to y=76)
    # Gently expanding downwards
    for y in range(30, 77):
        prog = (y - 30) / 46.0
        xl = int(30 - prog * 3) # expands 30 -> 27
        xr = int(66 + prog * 3) # expands 66 -> 69
        body_profile[y] = (xl, xr)

    # Fill body
    for y, (xl, xr) in body_profile.items():
        # subtle shading at bottom
        for x in range(xl, xr + 1):
            if y >= 72 or x == xr - 1:
                canvas.set_pixel(x, y, COLOR_LIGHT_GRAY)
            else:
                canvas.set_pixel(x, y, COLOR_WHITE)

    # Outline body
    for y, (xl, xr) in body_profile.items():
        canvas.set_pixel(xl, y, COLOR_BLACK)
        canvas.set_pixel(xr, y, COLOR_BLACK)
    # Top dome cap
    top_y = min(body_profile.keys())
    top_xl, top_xr = body_profile[top_y]
    canvas.hline(top_xl, top_xr, top_y, COLOR_BLACK)
    # Bottom closure
    bot_y = max(body_profile.keys())
    bot_xl, bot_xr = body_profile[bot_y]
    canvas.hline(bot_xl, bot_xr, bot_y, COLOR_BLACK)

    # 3. Eyes (beady black vertical ovals)
    # Left eye: (39, 34) size 2x3
    canvas.rect(39, 33, 2, 3, fill=COLOR_BLACK)
    # Right eye: (55, 34) size 2x3
    canvas.rect(55, 33, 2, 3, fill=COLOR_BLACK)

def draw_noodle_hand(canvas: PixelCanvas, hx: int, hy: int, direction="left"):
    """Draws Flork's 3-line fingers."""
    canvas.set_pixel(hx, hy, COLOR_BLACK)
    if direction == "left":
        canvas.set_pixel(hx - 1, hy - 1, COLOR_BLACK)
        canvas.set_pixel(hx - 2, hy, COLOR_BLACK)
        canvas.set_pixel(hx - 1, hy + 1, COLOR_BLACK)
    elif direction == "right":
        canvas.set_pixel(hx + 1, hy - 1, COLOR_BLACK)
        canvas.set_pixel(hx + 2, hy, COLOR_BLACK)
        canvas.set_pixel(hx + 1, hy + 1, COLOR_BLACK)
    elif direction == "down":
        canvas.set_pixel(hx - 1, hy + 1, COLOR_BLACK)
        canvas.set_pixel(hx, hy + 2, COLOR_BLACK)
        canvas.set_pixel(hx + 1, hy + 1, COLOR_BLACK)

def generate_flork_idle_neutral(out_path: str):
    canvas = PixelCanvas(96, 96)
    draw_flork_base(canvas)

    # Neutral mouth: 1px flat horizontal line at y=43, x=43 to x=53
    canvas.hline(43, 53, 43, COLOR_BLACK)

    # Classic arms bent towards front/chest
    # Left arm: from (31, 48) -> (25, 56) -> (33, 62)
    canvas.line(31, 48, 25, 56, COLOR_BLACK, width=2)
    canvas.line(25, 56, 33, 62, COLOR_BLACK, width=2)
    draw_noodle_hand(canvas, 34, 62, "right")

    # Right arm: from (65, 48) -> (71, 56) -> (63, 62)
    canvas.line(65, 48, 71, 56, COLOR_BLACK, width=2)
    canvas.line(71, 56, 63, 62, COLOR_BLACK, width=2)
    draw_noodle_hand(canvas, 62, 62, "left")

    canvas.save(out_path)

def generate_flork_idle_smile(out_path: str):
    canvas = PixelCanvas(96, 96)
    draw_flork_base(canvas)

    # Smiling mouth: slight upturn at corners
    # (42, 42) -> (44, 44) -> (52, 44) -> (54, 42)
    canvas.hline(44, 52, 44, COLOR_BLACK)
    canvas.set_pixel(43, 43, COLOR_BLACK)
    canvas.set_pixel(42, 42, COLOR_BLACK)
    canvas.set_pixel(53, 43, COLOR_BLACK)
    canvas.set_pixel(54, 42, COLOR_BLACK)

    # Same classic idle arms
    canvas.line(31, 48, 25, 56, COLOR_BLACK, width=2)
    canvas.line(25, 56, 33, 62, COLOR_BLACK, width=2)
    draw_noodle_hand(canvas, 34, 62, "right")

    canvas.line(65, 48, 71, 56, COLOR_BLACK, width=2)
    canvas.line(71, 56, 63, 62, COLOR_BLACK, width=2)
    draw_noodle_hand(canvas, 62, 62, "left")

    canvas.save(out_path)

def generate_flork_arms_down(out_path: str):
    canvas = PixelCanvas(96, 96)
    draw_flork_base(canvas)

    # Neutral mouth
    canvas.hline(43, 53, 43, COLOR_BLACK)

    # Arms hanging straight down
    # Left arm: (31, 48) straight down to (28, 68)
    canvas.line(31, 48, 28, 68, COLOR_BLACK, width=2)
    draw_noodle_hand(canvas, 28, 69, "down")

    # Right arm: (65, 48) straight down to (68, 68)
    canvas.line(65, 48, 68, 68, COLOR_BLACK, width=2)
    draw_noodle_hand(canvas, 68, 69, "down")

    canvas.save(out_path)

def generate_flork_reach_arm(out_path: str):
    canvas = PixelCanvas(96, 96)
    draw_flork_base(canvas)

    # Neutral mouth
    canvas.hline(43, 53, 43, COLOR_BLACK)

    # Left arm: resting beside body
    canvas.line(31, 48, 28, 65, COLOR_BLACK, width=2)
    draw_noodle_hand(canvas, 28, 66, "down")

    # Right arm: reaching forward-downwards towards desk items
    # (65, 48) reaching out to (80, 58)
    canvas.line(65, 48, 73, 52, COLOR_BLACK, width=2)
    canvas.line(73, 52, 81, 58, COLOR_BLACK, width=2)
    # Pointing fingers
    draw_noodle_hand(canvas, 82, 58, "right")

    canvas.save(out_path)

def generate_flork_with_apron(out_path: str):
    canvas = PixelCanvas(96, 96)
    draw_flork_base(canvas)

    # Neutral mouth
    canvas.hline(43, 53, 43, COLOR_BLACK)

    # Apron colors
    APRON_MAIN = (30, 41, 59, 255)       # Slate navy
    APRON_HIGH = (51, 65, 85, 255)
    APRON_TRIM = (226, 232, 240, 255)    # Light gray trim
    APRON_OUTLINE = (15, 23, 42, 255)

    # Apron neck strap
    canvas.line(40, 47, 43, 52, APRON_OUTLINE, width=1)
    canvas.line(56, 47, 53, 52, APRON_OUTLINE, width=1)

    # Apron bib (y=52 to y=60, x=39 to x=57)
    canvas.rect(39, 52, 19, 8, fill=APRON_MAIN, outline=APRON_OUTLINE)
    canvas.hline(40, 56, 52, APRON_TRIM)

    # Apron skirt (y=61 to y=76, x=31 to x=65)
    canvas.rect(31, 61, 35, 15, fill=APRON_MAIN, outline=APRON_OUTLINE)
    # Pocket on apron
    canvas.rect(42, 65, 13, 8, fill=APRON_HIGH, outline=APRON_TRIM)

    # Classic arms in front of apron
    canvas.line(31, 48, 25, 56, COLOR_BLACK, width=2)
    canvas.line(25, 56, 33, 62, COLOR_BLACK, width=2)
    draw_noodle_hand(canvas, 34, 62, "right")

    canvas.line(65, 48, 71, 56, COLOR_BLACK, width=2)
    canvas.line(71, 56, 63, 62, COLOR_BLACK, width=2)
    draw_noodle_hand(canvas, 62, 62, "left")

    canvas.save(out_path)

def generate_all_characters(base_dir: str):
    import os
    generate_flork_idle_neutral(os.path.join(base_dir, "char_flork_idle_neutral.png"))
    generate_flork_idle_smile(os.path.join(base_dir, "char_flork_idle_smile.png"))
    generate_flork_arms_down(os.path.join(base_dir, "char_flork_arms_down.png"))
    generate_flork_reach_arm(os.path.join(base_dir, "char_flork_reach_arm.png"))
    generate_flork_with_apron(os.path.join(base_dir, "char_flork_with_apron.png"))
    print("Character sprites generated successfully!")
