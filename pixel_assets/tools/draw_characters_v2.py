"""
draw_characters_v2.py - Precision 45-degree 3/4 side-front Flork character sprites
faithfully matching 老板本体/flork.svg.
"""

import os
from PIL import Image, ImageDraw, ImageFont
from pixel_canvas import PixelCanvas, COLOR_BLACK, COLOR_WHITE, COLOR_LIGHT_GRAY

# Common colors
APRON_NAVY = (30, 41, 59, 255)
APRON_HIGH = (51, 65, 85, 255)
APRON_TRIM = (226, 232, 240, 255)
APRON_OUTLINE = (15, 23, 42, 255)

def build_flork_body_45(canvas: PixelCanvas):
    """
    Renders Flork's body in 45-degree 3/4 profile with protruding snout,
    indent chin, and stick legs based on flork.svg.
    """
    # 1. Legs (stick legs with forward-pointing feet)
    # Rear leg (Left): starts at hip (38, 70), extends down to (34, 86)
    canvas.line(38, 70, 34, 86, COLOR_BLACK, width=2)
    canvas.hline(33, 38, 86, COLOR_BLACK) # left foot

    # Front leg (Right): starts at hip (56, 70), extends down to (58, 86)
    canvas.line(56, 70, 58, 86, COLOR_BLACK, width=2)
    canvas.hline(57, 63, 86, COLOR_BLACK) # right foot

    # 2. Body scanlines
    scanlines = {}
    # Top head dome
    dome = [
        (19, 49, 58),
        (20, 45, 61),
        (21, 42, 64),
        (22, 40, 66),
        (23, 38, 67),
        (24, 36, 68),
        (25, 35, 69),
    ]
    for y, xl, xr in dome:
        scanlines[y] = (xl, xr)

    # Snout / overhanging upper muzzle
    snout = [
        (26, 34, 70),
        (27, 33, 71),
        (28, 33, 71),
        (29, 32, 71),
        (30, 32, 71),
        (31, 31, 71),
        (32, 31, 70),
    ]
    for y, xl, xr in snout:
        scanlines[y] = (xl, xr)

    # Chin step-in & chest/belly down to bottom
    for y in range(33, 71):
        xl = int(31 - (y - 33) * (3.0 / 37.0)) # 31 -> 28
        if y <= 35:
            xr = 65 # Step-in chin under snout
        elif y <= 48:
            xr = 66
        else:
            xr = 67
        scanlines[y] = (xl, xr)

    # Fill body with pure white, plus gentle back & bottom shade
    for y, (xl, xr) in scanlines.items():
        for x in range(xl, xr + 1):
            if x <= xl + 1 or y >= 68:
                canvas.set_pixel(x, y, COLOR_LIGHT_GRAY)
            else:
                canvas.set_pixel(x, y, COLOR_WHITE)

    # Outline
    for y, (xl, xr) in scanlines.items():
        canvas.set_pixel(xl, y, COLOR_BLACK)
        canvas.set_pixel(xr, y, COLOR_BLACK)

    # Top dome closure
    top_xl, top_xr = scanlines[19]
    canvas.hline(top_xl, top_xr, 19, COLOR_BLACK)

    # Bottom closure
    bot_xl, bot_xr = scanlines[70]
    canvas.hline(bot_xl, bot_xr, 70, COLOR_BLACK)

    # Horizontal snout underside outline at y=32 (from x=65 to 70)
    canvas.hline(65, 70, 32, COLOR_BLACK)

    # 3. Eyes (Derpy, wide-spaced beady black eyes in 3/4 perspective)
    # Rear eye (left): (47, 25) size 2x3
    canvas.rect(47, 25, 2, 3, fill=COLOR_BLACK)
    # Front eye (right, near snout): (63, 25) size 2x3
    canvas.rect(63, 25, 2, 3, fill=COLOR_BLACK)

def draw_fingers(canvas: PixelCanvas, hx: int, hy: int, direction="down-right"):
    """Draws Flork's 3-line noodle fingers."""
    if direction == "down-right":
        canvas.set_pixel(hx + 1, hy, COLOR_BLACK)
        canvas.set_pixel(hx + 2, hy + 1, COLOR_BLACK)
        canvas.set_pixel(hx + 1, hy + 2, COLOR_BLACK)
    elif direction == "down-left":
        canvas.set_pixel(hx - 1, hy, COLOR_BLACK)
        canvas.set_pixel(hx - 2, hy + 1, COLOR_BLACK)
        canvas.set_pixel(hx - 1, hy + 2, COLOR_BLACK)
    elif direction == "forward":
        canvas.set_pixel(hx + 1, hy - 1, COLOR_BLACK)
        canvas.set_pixel(hx + 2, hy, COLOR_BLACK)
        canvas.set_pixel(hx + 1, hy + 1, COLOR_BLACK)
    elif direction == "down":
        canvas.set_pixel(hx - 1, hy + 1, COLOR_BLACK)
        canvas.set_pixel(hx, hy + 2, COLOR_BLACK)
        canvas.set_pixel(hx + 1, hy + 1, COLOR_BLACK)

def generate_flork_45_idle(out_path: str):
    canvas = PixelCanvas(96, 96)
    build_flork_body_45(canvas)

    # Deadpan flat horizontal mouth line from deep in face out to snout corner
    canvas.hline(41, 65, 33, COLOR_BLACK)

    # Left arm (rear): from (32, 42) -> (26, 52) -> (33, 58)
    canvas.line(32, 42, 26, 52, COLOR_BLACK, width=2)
    canvas.line(26, 52, 33, 58, COLOR_BLACK, width=2)
    draw_fingers(canvas, 33, 58, "down-right")

    # Right arm (front): from chest (66, 43) -> (73, 52) -> (67, 59)
    canvas.line(66, 43, 73, 52, COLOR_BLACK, width=2)
    canvas.line(73, 52, 67, 59, COLOR_BLACK, width=2)
    draw_fingers(canvas, 67, 59, "down-left")

    canvas.save(out_path)

def generate_flork_45_smile(out_path: str):
    canvas = PixelCanvas(96, 96)
    build_flork_body_45(canvas)

    # Smug/happy smile mouth: starts at snout corner (65, 33), dips slightly then curves up to (40, 31)
    canvas.line(55, 34, 65, 33, COLOR_BLACK, width=1)
    canvas.line(44, 33, 55, 34, COLOR_BLACK, width=1)
    canvas.line(40, 31, 44, 33, COLOR_BLACK, width=1)

    # Arms in classic idle
    canvas.line(32, 42, 26, 52, COLOR_BLACK, width=2)
    canvas.line(26, 52, 33, 58, COLOR_BLACK, width=2)
    draw_fingers(canvas, 33, 58, "down-right")

    canvas.line(66, 43, 73, 52, COLOR_BLACK, width=2)
    canvas.line(73, 52, 67, 59, COLOR_BLACK, width=2)
    draw_fingers(canvas, 67, 59, "down-left")

    canvas.save(out_path)

def generate_flork_45_reach(out_path: str):
    canvas = PixelCanvas(96, 96)
    build_flork_body_45(canvas)

    # Neutral mouth
    canvas.hline(41, 65, 33, COLOR_BLACK)

    # Left arm: hanging slightly beside body
    canvas.line(32, 42, 29, 62, COLOR_BLACK, width=2)
    draw_fingers(canvas, 29, 62, "down")

    # Right arm (front): extending forward-downwards toward table goods
    # (66, 43) -> (76, 49) -> (85, 56)
    canvas.line(66, 43, 76, 49, COLOR_BLACK, width=2)
    canvas.line(76, 49, 85, 56, COLOR_BLACK, width=2)
    draw_fingers(canvas, 85, 56, "forward")

    canvas.save(out_path)

def generate_flork_45_apron(out_path: str):
    canvas = PixelCanvas(96, 96)
    build_flork_body_45(canvas)

    # Neutral mouth
    canvas.hline(41, 65, 33, COLOR_BLACK)

    # 45-degree angle stall owner apron
    # Neck strap from rear shoulder (42, 38) to front chest (49, 44)
    canvas.line(42, 38, 49, 44, COLOR_BLACK, width=1)

    # Apron bib and skirt (covering x=36 to 66, y=44 to 70)
    for y in range(44, 71):
        if y <= 48:
            xl, xr = 46, 65
        elif y <= 56:
            xl, xr = 40, 66
        else:
            xl, xr = 36, 67
        for x in range(xl, xr + 1):
            canvas.set_pixel(x, y, APRON_NAVY)
        # Outline edges
        canvas.set_pixel(xl, y, APRON_OUTLINE)
        canvas.set_pixel(xr, y, APRON_OUTLINE)

    # Top trim of apron bib
    canvas.hline(46, 65, 44, APRON_TRIM)

    # Rectangular chest/belly pocket (x=46 to 57, y=55 to 63)
    canvas.rect(46, 55, 12, 9, fill=APRON_HIGH, outline=APRON_TRIM)

    # Waist tie strings visible at the rear
    canvas.line(36, 55, 31, 62, APRON_TRIM, width=1)

    # Arms in front of apron
    canvas.line(32, 42, 26, 52, COLOR_BLACK, width=2)
    canvas.line(26, 52, 33, 58, COLOR_BLACK, width=2)
    draw_fingers(canvas, 33, 58, "down-right")

    canvas.line(66, 43, 73, 52, COLOR_BLACK, width=2)
    canvas.line(73, 52, 67, 59, COLOR_BLACK, width=2)
    draw_fingers(canvas, 67, 59, "down-left")

    canvas.save(out_path)

def generate_flork_45_arms_down(out_path: str):
    canvas = PixelCanvas(96, 96)
    build_flork_body_45(canvas)

    # Neutral mouth
    canvas.hline(41, 65, 33, COLOR_BLACK)

    # Left arm: hanging straight down beside back
    canvas.line(31, 42, 27, 65, COLOR_BLACK, width=2)
    draw_fingers(canvas, 27, 65, "down")

    # Right arm: hanging straight down beside front
    canvas.line(66, 43, 68, 65, COLOR_BLACK, width=2)
    draw_fingers(canvas, 68, 65, "down")

    canvas.save(out_path)

def make_checkerboard_panel(width: int, height: int, cell_size: int = 8,
                            c1=(248, 250, 252, 255), c2=(226, 232, 240, 255)):
    img = Image.new("RGBA", (width, height))
    for y in range(0, height, cell_size):
        for x in range(0, width, cell_size):
            color = c1 if ((x // cell_size) + (y // cell_size)) % 2 == 0 else c2
            box = (x, y, min(x + cell_size, width), min(y + cell_size, height))
            img.paste(color, box)
    return img

def create_comparison_sheet(old_imgs: dict, new_imgs: dict, out_path: str):
    """
    Creates an Old vs New high-resolution comparison sheet with clear annotations.
    """
    cards = [
        ("主版本：45° 待机 (Idle Neutral)", "char_flork_idle_neutral"),
        ("45° 微笑待客版 (Smile)", "char_flork_idle_smile"),
        ("45° 轻度伸手版 (Reach Arm)", "char_flork_reach_arm"),
        ("45° 摊主围裙版 (Apron Boss)", "char_flork_with_apron"),
    ]

    card_w = 96
    card_h = 96
    margin_x = 24
    margin_y = 20

    sheet_w = 780
    sheet_h = 44 + len(cards) * (card_h + 36) + 40

    board = make_checkerboard_panel(sheet_w, sheet_h, cell_size=12,
                                    c1=(255, 255, 255, 255), c2=(240, 243, 246, 255))
    draw = ImageDraw.Draw(board)

    # Title Banner
    draw.rectangle([0, 0, sheet_w, 42], fill=(30, 41, 59, 255))
    draw.text((18, 12), "FLORK CHARACTER REDRAW: OLD (FRONTAL) VS NEW (45° SIDE-FRONT)",
              fill=(255, 255, 255, 255))

    # Column Headers
    header_y = 52
    draw.rectangle([16, header_y, 360, header_y + 24], fill=(254, 226, 226, 255))
    draw.text((22, header_y + 5), "[旧版] 正面全身 · 过于对称/缺少前凸/偏泛型小人", fill=(185, 28, 28, 255))

    draw.rectangle([390, header_y, sheet_w - 16, header_y + 24], fill=(220, 252, 231, 255))
    draw.text((396, header_y + 5), "[新版] 45° 侧前方 · 依 flork.svg 强化前凸嘴部与呆萌软神态", fill=(21, 128, 61, 255))

    cur_y = 86
    for title, key in cards:
        # Title of this row
        draw.rectangle([16, cur_y, sheet_w - 16, cur_y + 20], fill=(241, 245, 249, 255))
        draw.text((20, cur_y + 4), title, fill=(15, 23, 42, 255))
        cur_y += 26

        # Draw Old Sprite (Left)
        if key in old_imgs:
            board.alpha_composite(old_imgs[key], (140, cur_y))
            draw.rectangle([139, cur_y - 1, 140 + card_w, cur_y + card_h], outline=(203, 213, 225, 255))

        # VS symbol
        draw.text((370, cur_y + 40), "VS", fill=(100, 116, 139, 255))

        # Draw New Sprite (Right)
        if key in new_imgs:
            board.alpha_composite(new_imgs[key], (520, cur_y))
            draw.rectangle([519, cur_y - 1, 520 + card_w, cur_y + card_h], outline=(34, 197, 94, 255), width=2)

        cur_y += card_h + 16

    # Save 1X and 4X
    out_1x = out_path.replace(".png", "_1x.png")
    board.save(out_1x, "PNG")

    board_4x = board.resize((sheet_w * 4, sheet_h * 4), resample=Image.Resampling.NEAREST)
    board_4x.save(out_path, "PNG")
    print(f"Comparison sheets saved: {out_1x} and {out_path}")

def run_flork_redraw():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    chars_dir = os.path.join(base_dir, "characters")
    previews_dir = os.path.join(base_dir, "previews")

    # 1. Backup old sprites in memory
    old_imgs = {}
    names = ["char_flork_idle_neutral", "char_flork_idle_smile", "char_flork_reach_arm", "char_flork_with_apron", "char_flork_arms_down"]
    for n in names:
        p = os.path.join(chars_dir, f"{n}.png")
        if os.path.exists(p):
            old_imgs[n] = Image.open(p).convert("RGBA")

    # Also save one old frontal as auxiliary helper
    if "char_flork_idle_neutral" in old_imgs:
        old_imgs["char_flork_idle_neutral"].save(os.path.join(chars_dir, "char_flork_front_aux.png"))
        print("Preserved old frontal helper: char_flork_front_aux.png")

    # 2. Generate new 45-degree sprites
    new_imgs = {}
    generate_flork_45_idle(os.path.join(chars_dir, "char_flork_idle_neutral.png"))
    generate_flork_45_smile(os.path.join(chars_dir, "char_flork_idle_smile.png"))
    generate_flork_45_reach(os.path.join(chars_dir, "char_flork_reach_arm.png"))
    generate_flork_45_apron(os.path.join(chars_dir, "char_flork_with_apron.png"))
    generate_flork_45_arms_down(os.path.join(chars_dir, "char_flork_arms_down.png"))

    for n in names:
        p = os.path.join(chars_dir, f"{n}.png")
        new_imgs[n] = Image.open(p).convert("RGBA")

    print("All 5 new 45-degree Flork sprites written!")

    # 3. Create Comparison Sheet
    comp_path = os.path.join(previews_dir, "COMPARISON_OLD_VS_NEW.png")
    create_comparison_sheet(old_imgs, new_imgs, comp_path)

    # 4. Refresh global previews and mockup scene with the new 45-degree Flork!
    import generate_previews
    preview_1x = os.path.join(previews_dir, "PREVIEW_SHEET_1X.png")
    preview_4x = os.path.join(previews_dir, "PREVIEW_SHEET_4X.png")
    mockup_path = os.path.join(previews_dir, "MOCKUP_DESKTOP_SCENE.png")

    generate_previews.build_contact_sheet(base_dir, preview_1x, preview_4x)
    generate_previews.build_mockup_desktop_scene(base_dir, mockup_path)
    print("Updated contact sheets and mockup scene successfully!")

if __name__ == "__main__":
    run_flork_redraw()
