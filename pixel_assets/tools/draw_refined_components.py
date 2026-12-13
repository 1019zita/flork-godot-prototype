"""
draw_refined_components.py - Master generator for refined Priority-1 pixel components
with strict 3/4 oblique perspective, thickness, and contact shadows.
"""

import os
from PIL import Image
from pixel_canvas import (
    PixelCanvas, COLOR_BLACK, COLOR_WHITE, COLOR_LIGHT_GRAY,
    COLOR_MID_GRAY, COLOR_DARK_GRAY,
    WOOD_HIGH, WOOD_MID, WOOD_DARK, WOOD_DEEP,
    CLOTH_HIGH, CLOTH_MID, CLOTH_DARK, CLOTH_DEEP,
    JADE_SPECULAR, JADE_HIGH, JADE_MID, JADE_DEEP, JADE_DARK, JADE_OUTLINE
)

# Refined Shadow Color (Semi-transparent black/navy for contact shadow)
SHADOW_TINT = (15, 23, 42, 160)
SHADOW_DEEP = (15, 23, 42, 220)

# =========================================================================
# 1. SCENE: Wooden Table (128x72) & Tablecloths
# =========================================================================

def generate_refined_table_wood(out_path: str):
    canvas = PixelCanvas(128, 72)

    # A. Floor Contact Shadows for 4 legs
    # Back legs shadow
    canvas.rect(22, 60, 10, 3, fill=SHADOW_TINT)
    canvas.rect(96, 60, 10, 3, fill=SHADOW_TINT)
    # Front legs shadow
    canvas.rect(12, 68, 12, 3, fill=SHADOW_DEEP)
    canvas.rect(104, 68, 12, 3, fill=SHADOW_DEEP)

    # B. Back Legs (further back, darker shadow)
    # Left back leg (X=24..29, Y=28..61)
    canvas.rect(24, 28, 6, 33, fill=WOOD_DEEP, outline=COLOR_BLACK)
    # Right back leg (X=98..103, Y=28..61)
    canvas.rect(98, 28, 6, 33, fill=WOOD_DEEP, outline=COLOR_BLACK)
    # Back lower stretcher crossbar
    canvas.rect(28, 48, 72, 4, fill=WOOD_DEEP, outline=COLOR_BLACK)

    # C. Front Legs (closer, brighter front and dark side)
    # Left front leg: X=14..21, Y=33..69
    canvas.rect(14, 33, 8, 36, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.vline(15, 34, 68, WOOD_HIGH) # Left light edge
    canvas.vline(21, 34, 68, WOOD_DARK) # Right corner shade
    # Right front leg: X=106..113, Y=33..69
    canvas.rect(106, 33, 8, 36, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.vline(107, 34, 68, WOOD_HIGH)
    canvas.vline(113, 34, 68, WOOD_DARK)

    # Front cross-apron under table slab
    canvas.rect(22, 33, 84, 5, fill=WOOD_DARK, outline=COLOR_BLACK)
    canvas.hline(22, 105, 33, WOOD_HIGH)

    # D. Tabletop Slab: 3/4 Oblique Surface (Y=18 to Y=32, depth = 15 px)
    # Top surface plane
    for y in range(18, 33):
        # Trapezoid perspective: back width (x=16..111) expands to front width (x=8..119)
        t = (y - 18) / 14.0
        x0 = int(16 - t * 8)   # 16 -> 8
        x1 = int(111 + t * 8)  # 111 -> 119
        c = WOOD_HIGH if y == 18 else (WOOD_MID if y < 29 else WOOD_DARK)
        canvas.hline(x0, x1, y, c)
        canvas.set_pixel(x0, y, COLOR_BLACK)
        canvas.set_pixel(x1, y, COLOR_BLACK)
    canvas.hline(16, 111, 18, COLOR_BLACK) # back edge line

    # Fine wood grain streaks on tabletop
    canvas.hline(30, 80, 22, (217, 119, 6, 255))
    canvas.hline(45, 95, 27, (180, 83, 9, 255))

    # E. Tabletop Front Fascia / Thickness (Y=33 to Y=37, 5 px thick solid slab)
    canvas.rect(7, 33, 114, 5, fill=WOOD_DARK, outline=COLOR_BLACK)
    canvas.hline(8, 119, 33, (245, 158, 11, 255)) # Beveled top-front highlight line
    canvas.hline(8, 119, 37, WOOD_DEEP) # Underside shade

    canvas.save(out_path)

def generate_refined_tablecloth_runner(out_path: str):
    """
    Cover / Runner version: Laid flat across the center of the tabletop with subtle front lip drape.
    Leaves wood sides exposed. (72x30 px canvas, aligns to table top)
    """
    canvas = PixelCanvas(128, 48)

    # Runner sits from X=36 to X=92, Y=17 to Y=38
    # Top surface on table
    for y in range(17, 33):
        t = (y - 17) / 15.0
        x0 = int(40 - t * 4) # 40 -> 36
        x1 = int(88 + t * 4) # 88 -> 92
        c = CLOTH_HIGH if y == 17 else CLOTH_MID
        canvas.hline(x0, x1, y, c)
        canvas.set_pixel(x0, y, COLOR_BLACK)
        canvas.set_pixel(x1, y, COLOR_BLACK)
    canvas.hline(40, 88, 17, COLOR_BLACK)

    # Front lip drape over table edge (Y=33 to Y=40)
    canvas.rect(36, 33, 57, 6, fill=CLOTH_MID, outline=COLOR_BLACK)
    canvas.hline(37, 91, 33, CLOTH_HIGH) # top fold highlight
    # Subtle tassels / hem
    for x in range(36, 93, 4):
        canvas.vline(x, 39, 41, CLOTH_DEEP)
    canvas.hline(36, 92, 40, COLOR_BLACK)

    # Cast shadow under the runner lip
    canvas.rect(36, 41, 57, 2, fill=SHADOW_TINT)

    canvas.save(out_path)

def generate_refined_tablecloth_drape(out_path: str):
    """
    Full Draped version: Drapes completely over tabletop and hangs down in front with realistic folds.
    (128x72 px)
    """
    canvas = PixelCanvas(128, 72)

    # Top surface over table
    for y in range(17, 33):
        t = (y - 17) / 15.0
        x0 = int(14 - t * 6)
        x1 = int(113 + t * 6)
        c = CLOTH_HIGH if y == 17 else CLOTH_MID
        canvas.hline(x0, x1, y, c)
        canvas.set_pixel(x0, y, COLOR_BLACK)
        canvas.set_pixel(x1, y, COLOR_BLACK)
    canvas.hline(14, 113, 17, COLOR_BLACK)

    # Natural vertical fold crests
    crests = [20, 36, 52, 68, 84, 100, 112]

    # Front drape hanging down (Y=33 to Y=54)
    for y in range(33, 53):
        canvas.hline(8, 119, y, CLOTH_MID)
        canvas.set_pixel(8, y, COLOR_BLACK)
        canvas.set_pixel(119, y, COLOR_BLACK)
        # Folds
        for cr in crests:
            canvas.set_pixel(cr, y, CLOTH_HIGH)
            canvas.set_pixel(cr + 1, y, CLOTH_HIGH)
            canvas.set_pixel(cr + 3, y, CLOTH_DARK)
            canvas.set_pixel(cr + 4, y, CLOTH_DEEP)

    # Scalloped bottom hem (Y=53 to Y=56)
    import math
    for x in range(8, 120):
        wave = int(math.sin((x - 8) * 0.35) * 2.5)
        hem_y = 53 + wave
        canvas.vline(x, 52, hem_y, CLOTH_MID)
        canvas.set_pixel(x, hem_y, COLOR_BLACK)
        # Cast shadow on ground/legs below hem
        canvas.set_pixel(x, hem_y + 1, SHADOW_TINT)

    canvas.save(out_path)

# =========================================================================
# 2. PROPS: Stool, Flashlight, Magnifier, Machines
# =========================================================================

def generate_refined_small_stool(out_path: str):
    canvas = PixelCanvas(34, 36)
    # Stool height = 36 px (matches realistic sitting height for Flork)
    # A. Leg floor contact shadows
    canvas.ellipse(6, 33, 4, 2, fill=SHADOW_DEEP)
    canvas.ellipse(27, 33, 4, 2, fill=SHADOW_DEEP)
    canvas.ellipse(17, 34, 4, 2, fill=SHADOW_DEEP)

    # B. Back legs
    canvas.line(10, 14, 7, 32, WOOD_DEEP, width=2)
    canvas.line(23, 14, 26, 32, WOOD_DEEP, width=2)
    # Stretcher cross rung
    canvas.hline(8, 25, 24, WOOD_DEEP)
    canvas.hline(8, 25, 25, COLOR_BLACK)

    # C. Front legs (closer, with light edge)
    canvas.line(12, 14, 9, 34, WOOD_MID, width=2)
    canvas.line(11, 14, 8, 34, WOOD_HIGH, width=1)
    canvas.line(21, 14, 24, 34, WOOD_MID, width=2)
    canvas.line(20, 14, 23, 34, WOOD_HIGH, width=1)
    # Lower front cross rung
    canvas.hline(9, 23, 27, WOOD_MID)
    canvas.hline(9, 23, 28, WOOD_DARK)

    # D. Round 3/4 Elliptical Seat Slab (cx=17, cy=8, rx=13, ry=6)
    cx, cy, rx, ry = 17, 8, 12, 5
    canvas.ellipse(cx, cy, rx, ry, fill=WOOD_MID, outline=COLOR_BLACK)
    # Top highlight
    canvas.ellipse(cx - 1, cy - 1, rx - 3, ry - 2, fill=WOOD_HIGH)
    # Seat slab front thickness rim (cy=8 to 12)
    canvas.rect(cx - rx, cy, rx * 2 + 1, 4, fill=WOOD_DARK, outline=None)
    canvas.vline(cx - rx, cy, cy + 4, COLOR_BLACK)
    canvas.vline(cx + rx, cy, cy + 4, COLOR_BLACK)
    canvas.hline(cx - rx, cx + rx, cy + 4, COLOR_BLACK)
    canvas.hline(cx - rx + 1, cx + rx - 1, cy + 1, WOOD_HIGH) # bevel light

    canvas.save(out_path)

def generate_refined_flashlight(out_path: str):
    canvas = PixelCanvas(28, 14)
    # Lying flat on the table, oriented at a gentle 15-degree angle in 3/4 perspective
    # Contact shadow on table underneath
    canvas.rect(4, 11, 22, 2, fill=SHADOW_DEEP)

    # Cylindrical metal barrel (charcoal gray with knurling)
    # Tailcap (X=2..5, Y=6..10)
    canvas.rect(2, 6, 4, 5, fill=(51, 65, 85, 255), outline=COLOR_BLACK)
    canvas.vline(3, 7, 9, (100, 116, 139, 255))
    canvas.set_pixel(2, 8, (239, 68, 68, 255)) # Red rubber tail button

    # Grip Barrel (X=6..17, Y=5..10)
    canvas.rect(6, 5, 12, 6, fill=(30, 41, 59, 255), outline=COLOR_BLACK)
    # Top specular line
    canvas.hline(6, 17, 6, (148, 163, 184, 255))
    # Diamond knurling cross texture
    for x in range(7, 17, 2):
        canvas.set_pixel(x, 7, (71, 85, 105, 255))
        canvas.set_pixel(x + 1, 8, (71, 85, 105, 255))

    # Anti-roll Hexagonal Bezel Ring (X=18..20, Y=4..11)
    canvas.rect(18, 4, 3, 8, fill=(100, 116, 139, 255), outline=COLOR_BLACK)
    canvas.set_pixel(19, 5, (226, 232, 240, 255))

    # Flared Head & Lens Ring (X=21..25, Y=3..12)
    canvas.rect(21, 3, 5, 10, fill=(71, 85, 105, 255), outline=COLOR_BLACK)
    canvas.vline(22, 4, 11, (203, 213, 225, 255)) # Chrome bezel highlight
    # Optical Glass Lens & Cyan/White Reflector Cup
    canvas.vline(25, 4, 11, (56, 189, 248, 255))
    canvas.set_pixel(25, 6, COLOR_WHITE)
    canvas.set_pixel(25, 7, (224, 242, 254, 255))

    canvas.save(out_path)

def generate_refined_magnifier(out_path: str):
    canvas = PixelCanvas(26, 18)
    # 3-point table resting contact: brass ring bottom touches at (16, 15), handle touches at (3, 15)
    canvas.ellipse(15, 15, 7, 2, fill=SHADOW_DEEP)
    canvas.rect(2, 14, 5, 2, fill=SHADOW_DEEP)

    # Brass Lens Rim: 3/4 tilted ellipse (center 16, 8, rx=8, ry=6)
    canvas.ellipse(16, 8, 8, 6, fill=(224, 242, 254, 255), outline=(180, 83, 9, 255))
    canvas.ellipse(16, 8, 9, 7, fill=None, outline=COLOR_BLACK)
    # Brass rim highlights
    canvas.set_pixel(10, 4, (252, 211, 77, 255))
    canvas.set_pixel(11, 3, (252, 211, 77, 255))
    canvas.set_pixel(12, 3, (252, 211, 77, 255))

    # Glass lens specular glint streaks
    canvas.line(13, 5, 18, 10, COLOR_WHITE, width=1)
    canvas.set_pixel(14, 6, COLOR_WHITE)
    canvas.set_pixel(19, 11, (186, 230, 253, 255))

    # Handle connecting at (9, 11) extending down-left to (3, 15)
    canvas.line(9, 11, 3, 14, WOOD_DARK, width=2)
    canvas.line(8, 10, 3, 13, WOOD_HIGH, width=1)
    canvas.set_pixel(2, 14, (245, 158, 11, 255)) # Brass ferrule cap
    canvas.set_pixel(2, 15, COLOR_BLACK)

    canvas.save(out_path)

def generate_refined_stone_cutter(out_path: str):
    canvas = PixelCanvas(38, 34)
    # Heavy desktop stone cutting machine in 3/4 perspective
    # A. Tabletop contact shadow
    canvas.rect(4, 29, 31, 4, fill=SHADOW_DEEP)

    # B. Cast-Iron Base: 3D stepped block (X=4..34, Y=20..31)
    # Top plane of base (Y=20..24)
    canvas.rect(6, 20, 28, 4, fill=(100, 116, 139, 255), outline=COLOR_BLACK)
    canvas.hline(7, 33, 20, (148, 163, 184, 255))
    # Front face of base (Y=24..30)
    canvas.rect(5, 24, 30, 7, fill=(51, 65, 85, 255), outline=COLOR_BLACK)
    canvas.hline(6, 34, 24, (100, 116, 139, 255))
    canvas.hline(5, 34, 30, (30, 41, 59, 255))

    # Red emergency rocker switch on front panel
    canvas.rect(8, 26, 4, 3, fill=(239, 68, 68, 255), outline=COLOR_BLACK)
    canvas.set_pixel(9, 27, COLOR_WHITE)
    # Green status LED
    canvas.set_pixel(15, 27, (34, 197, 94, 255))

    # C. Motor & Gearbox Housing on Right (X=22..33, Y=10..22)
    canvas.rect(22, 10, 11, 12, fill=(30, 41, 59, 255), outline=COLOR_BLACK)
    canvas.vline(23, 11, 21, (71, 85, 105, 255))
    # Heat sink cooling fins
    canvas.vline(26, 12, 19, (51, 65, 85, 255))
    canvas.vline(29, 12, 19, (51, 65, 85, 255))

    # D. Semicircular Diamond Saw Blade & Guard Hood on Left
    # Teal protective water splash hood (X=8..22, Y=5..19)
    canvas.ellipse(15, 12, 7, 7, fill=(13, 148, 136, 255), outline=COLOR_BLACK)
    canvas.ellipse(15, 12, 5, 5, fill=(15, 118, 110, 255))
    canvas.set_pixel(12, 7, (45, 212, 191, 255)) # hood highlight

    # Diamond saw blade disk partially exposed below hood (Y=14..22)
    canvas.ellipse(15, 16, 5, 5, fill=(226, 232, 240, 255), outline=COLOR_BLACK)
    canvas.set_pixel(15, 16, (71, 85, 105, 255)) # central bolt
    canvas.set_pixel(14, 19, (148, 163, 184, 255)) # blade teeth glint
    canvas.set_pixel(17, 19, (148, 163, 184, 255))

    # Water coolant delivery pipe
    canvas.line(6, 10, 11, 13, (56, 189, 248, 255), width=1)

    canvas.save(out_path)

def generate_refined_digital_scale(out_path: str):
    canvas = PixelCanvas(32, 22)
    # Precision digital scale in 3/4 perspective
    # Contact shadow
    canvas.rect(4, 18, 24, 3, fill=SHADOW_DEEP)

    # 1. Stainless Steel Weighing Dish (Top 3/4 Ellipse: cx=16, cy=5, rx=11, ry=4)
    canvas.ellipse(16, 5, 11, 4, fill=(203, 213, 225, 255), outline=COLOR_BLACK)
    canvas.ellipse(16, 4, 9, 3, fill=(241, 245, 249, 255))
    canvas.hline(8, 24, 4, COLOR_WHITE) # polished reflection line

    # 2. Main Instrument Body (X=4..27, Y=8..19)
    # Inclined top chassis (Y=8..13)
    canvas.rect(4, 8, 24, 5, fill=(248, 250, 252, 255), outline=COLOR_BLACK)
    # Front vertical face (Y=13..18)
    canvas.rect(4, 13, 24, 6, fill=(226, 232, 240, 255), outline=COLOR_BLACK)
    canvas.hline(5, 26, 18, (148, 163, 184, 255))

    # 3. Cyan Backlit LCD Display (X=7..19, Y=14..17)
    canvas.rect(7, 14, 13, 4, fill=(14, 116, 144, 255), outline=COLOR_BLACK)
    # LED numbers "88.8"
    canvas.draw_bitmap(9, 15, ["# # #", "# # #"], {"#": (103, 232, 249, 255), " ": None})
    canvas.set_pixel(17, 16, (103, 232, 249, 255)) # "g"

    # Buttons (Red Tare, Blue Unit)
    canvas.rect(21, 14, 2, 2, fill=(239, 68, 68, 255), outline=COLOR_BLACK)
    canvas.rect(24, 14, 2, 2, fill=(59, 130, 246, 255), outline=COLOR_BLACK)

    # Rubber feet
    canvas.rect(5, 19, 3, 1, fill=COLOR_BLACK)
    canvas.rect(23, 19, 3, 1, fill=COLOR_BLACK)

    canvas.save(out_path)

# =========================================================================
# 3. GEMS & ROUGH STONES: 3D Volumetric Rocks & Jade
# =========================================================================

def generate_refined_raw_stone_gray(out_path: str):
    canvas = PixelCanvas(26, 20)
    # 3/4 perspective weathered jade rough stone
    # Contact shadow
    canvas.ellipse(13, 17, 10, 3, fill=SHADOW_DEEP)

    # 3D Rock Facets: Top facet (light), Front facet (mid), Right facet (dark)
    # Top Facet (Y=4..10, X=6..20)
    for y in range(4, 11):
        xl = int(10 - (y - 4) * 0.7)
        xr = int(18 + (y - 4) * 0.4)
        for x in range(xl, xr + 1):
            canvas.set_pixel(x, y, (161, 161, 170, 255) if (x + y) % 3 == 0 else (113, 113, 122, 255))

    # Front/Bottom Facet (Y=11..17, X=3..22)
    for y in range(11, 18):
        xl = int(5 - (y - 11) * 0.3)
        xr = int(21 - (y - 11) * 0.2)
        for x in range(xl, xr + 1):
            c = (82, 82, 91, 255) if x > 14 else (113, 113, 122, 255)
            if y == 17:
                c = (63, 63, 70, 255)
            canvas.set_pixel(x, y, c)

    # Natural cleavage cracks & sand texture
    canvas.line(10, 4, 13, 11, (63, 63, 70, 255), width=1)
    canvas.line(13, 11, 19, 14, (63, 63, 70, 255), width=1)
    canvas.set_pixel(8, 7, (212, 212, 216, 255)) # quartz glint grain
    canvas.set_pixel(15, 6, (212, 212, 216, 255))

    # Outline
    canvas.line(10, 4, 18, 5, (39, 39, 42, 255))
    canvas.line(18, 5, 22, 12, (39, 39, 42, 255))
    canvas.line(22, 12, 21, 17, (39, 39, 42, 255))
    canvas.line(21, 17, 4, 17, (39, 39, 42, 255))
    canvas.line(4, 17, 5, 10, (39, 39, 42, 255))
    canvas.line(5, 10, 10, 4, (39, 39, 42, 255))

    canvas.save(out_path)

def generate_refined_raw_stone_marked(out_path: str):
    canvas = PixelCanvas(26, 20)
    # Base gray stone
    generate_refined_raw_stone_gray(out_path)
    im = Image.open(out_path).convert("RGBA")
    c = PixelCanvas(26, 20)
    c.image = im

    # Black oily planning cut line drawn across top facet (Y=6..13, X=7..20)
    c.line(8, 6, 18, 12, COLOR_BLACK, width=1)
    # Dashed continuation
    c.set_pixel(19, 13, COLOR_BLACK)
    c.set_pixel(21, 15, COLOR_BLACK)

    # Water mist shine dots (misted by spray bottle to inspect grain)
    c.set_pixel(11, 8, (186, 230, 253, 255))
    c.set_pixel(14, 10, (186, 230, 253, 255))

    c.save(out_path)

def generate_refined_raw_stone_open_green(out_path: str):
    canvas = PixelCanvas(26, 20)
    # Generate base stone first
    generate_refined_raw_stone_gray(out_path)
    im = Image.open(out_path).convert("RGBA")
    c = PixelCanvas(26, 20)
    c.image = im

    # Carve a brilliant window slice on front-right face (X=11..20, Y=7..15)
    for wy in range(8, 15):
        for wx in range(12, 21):
            dx = (wx - 16) / 4.0
            dy = (wy - 11.5) / 3.0
            if dx*dx + dy*dy <= 1.0:
                if dx + dy < -0.3:
                    c.set_pixel(wx, wy, JADE_SPECULAR) # Mirror glint
                elif dx + dy < 0.2:
                    c.set_pixel(wx, wy, JADE_HIGH)
                elif dx + dy < 0.8:
                    c.set_pixel(wx, wy, JADE_MID)
                else:
                    c.set_pixel(wx, wy, JADE_DEEP)

    # Window cut edge outline
    for wy in range(7, 16):
        for wx in range(11, 22):
            dx = (wx - 16) / 4.0
            dy = (wy - 11.5) / 3.0
            d = dx*dx + dy*dy
            if 0.85 < d <= 1.25:
                c.set_pixel(wx, wy, JADE_OUTLINE)

    c.save(out_path)

def generate_refined_jade_cabochon(out_path: str, palette: dict):
    canvas = PixelCanvas(18, 14)
    # 3/4 Perspective dome cabochon (2:1 ellipse: cx=9, cy=7, rx=7, ry=4)
    # Contact shadow
    canvas.ellipse(9, 10, 7, 2, fill=SHADOW_DEEP)

    cx, cy, rx, ry = 9, 6, 6, 3
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / float(rx)
            dy = (y - cy) / float(ry)
            d = dx*dx + dy*dy
            if d <= 1.0:
                light = dx + dy # -2 to +2
                if light < -0.7:
                    canvas.set_pixel(x, y, palette["specular"])
                elif light < -0.1:
                    canvas.set_pixel(x, y, palette["high"])
                elif light < 0.5:
                    canvas.set_pixel(x, y, palette["mid"])
                else:
                    canvas.set_pixel(x, y, palette["deep"])
            elif d <= 1.3:
                canvas.set_pixel(x, y, palette["outline"])

    # Double specular glint pinpricks
    canvas.set_pixel(7, 4, COLOR_WHITE)
    canvas.set_pixel(8, 4, COLOR_WHITE)

    canvas.save(out_path)

def generate_refined_jade_floating_flower(out_path: str):
    canvas = PixelCanvas(18, 14)
    canvas.ellipse(9, 10, 7, 2, fill=SHADOW_DEEP)
    cx, cy, rx, ry = 9, 6, 6, 3
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / float(rx)
            dy = (y - cy) / float(ry)
            d = dx*dx + dy*dy
            if d <= 1.0:
                c = COLOR_WHITE if dx + dy < -0.2 else ((241, 245, 249, 255) if dx + dy < 0.5 else (203, 213, 225, 255))
                canvas.set_pixel(x, y, c)
            elif d <= 1.3:
                canvas.set_pixel(x, y, (100, 116, 139, 255))

    # Organic emerald floating flower moss flecks
    canvas.set_pixel(7, 6, JADE_MID)
    canvas.set_pixel(8, 7, JADE_HIGH)
    canvas.set_pixel(11, 6, JADE_MID)
    canvas.set_pixel(7, 4, COLOR_WHITE)

    canvas.save(out_path)

def generate_refined_jade_bangle(out_path: str):
    canvas = PixelCanvas(28, 18)
    # Flat lying hollow 3/4 elliptical ring
    canvas.ellipse(14, 13, 11, 4, fill=SHADOW_DEEP)

    cx, cy = 14, 8
    rx_out, ry_out = 11, 5
    rx_in, ry_in = 6, 3

    for y in range(cy - ry_out - 1, cy + ry_out + 2):
        for x in range(cx - rx_out - 1, cx + rx_out + 2):
            d_out = ((x - cx)**2) / (rx_out**2) + ((y - cy)**2) / (ry_out**2)
            d_in = ((x - cx)**2) / (rx_in**2) + ((y - cy)**2) / (ry_in**2)

            if d_in >= 1.0 and d_out <= 1.0:
                angle = (x - cx) + (y - cy) * 1.5
                if angle < -4:
                    canvas.set_pixel(x, y, JADE_SPECULAR)
                elif angle < 1:
                    canvas.set_pixel(x, y, JADE_HIGH)
                elif angle < 6:
                    canvas.set_pixel(x, y, JADE_MID)
                else:
                    canvas.set_pixel(x, y, JADE_DEEP)
            elif (0.85 < d_in < 1.1) or (0.9 < d_out <= 1.15):
                canvas.set_pixel(x, y, JADE_OUTLINE)

    # Top-left specular shine arc
    canvas.set_pixel(8, 4, COLOR_WHITE)
    canvas.set_pixel(9, 4, COLOR_WHITE)
    canvas.set_pixel(7, 5, COLOR_WHITE)

    canvas.save(out_path)

# =========================================================================
# 4. SIGNS: Tripod Wooden Stand Signboards
# =========================================================================

def draw_tripod_sign_base(canvas: PixelCanvas):
    # Two rear angled strut legs and front support cross
    canvas.ellipse(12, 41, 5, 2, fill=SHADOW_DEEP)
    canvas.ellipse(28, 41, 5, 2, fill=SHADOW_DEEP)

    # Vertical post uprights
    canvas.rect(11, 24, 3, 17, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.rect(26, 24, 3, 17, fill=WOOD_MID, outline=COLOR_BLACK)
    # Sturdy cross base foot
    canvas.rect(8, 39, 9, 3, fill=WOOD_DARK, outline=COLOR_BLACK)
    canvas.rect(23, 39, 9, 3, fill=WOOD_DARK, outline=COLOR_BLACK)

    # Wooden Signboard Panel (X=3..37, Y=4..25)
    canvas.rect(3, 4, 34, 21, fill=WOOD_HIGH, outline=COLOR_BLACK)
    canvas.rect(5, 6, 30, 17, fill=(254, 243, 199, 255), outline=WOOD_DARK)

def generate_refined_sign_browse(out_path: str):
    canvas = PixelCanvas(40, 44)
    draw_tripod_sign_base(canvas)

    # Little emerald cabochon in header
    canvas.ellipse(20, 10, 4, 3, fill=JADE_MID, outline=JADE_OUTLINE)
    canvas.set_pixel(19, 9, JADE_SPECULAR)

    # Text: "BROWSE" (Clean 3x5 font)
    # B R O W S E
    chars = [
        ("B", ["## ", "# #", "## ", "# #", "## "]),
        ("R", ["## ", "# #", "## ", "# #", "# #"]),
        ("O", ["###", "# #", "# #", "###"]),
        ("W", ["# #", "# #", "###", "# #"]),
        ("S", ["###", "#  ", "###", "  #", "###"]),
        ("E", ["###", "#  ", "## ", "#  ", "###"]),
    ]
    cur_x = 7
    for ch, bmp in chars:
        canvas.draw_bitmap(cur_x, 16, bmp, {"#": COLOR_BLACK, " ": None})
        cur_x += 4 if ch in ("B", "R", "O", "S", "E") else 5

    canvas.save(out_path)

def generate_refined_sign_one_cut(out_path: str):
    canvas = PixelCanvas(42, 44)
    # Post & base
    canvas.ellipse(12, 41, 5, 2, fill=SHADOW_DEEP)
    canvas.ellipse(30, 41, 5, 2, fill=SHADOW_DEEP)
    canvas.rect(11, 24, 3, 17, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.rect(28, 24, 3, 17, fill=WOOD_MID, outline=COLOR_BLACK)
    canvas.rect(8, 39, 9, 3, fill=WOOD_DARK, outline=COLOR_BLACK)
    canvas.rect(25, 39, 9, 3, fill=WOOD_DARK, outline=COLOR_BLACK)

    # Signboard Panel
    canvas.rect(3, 4, 36, 21, fill=(220, 38, 38, 255), outline=COLOR_BLACK) # Red alert border
    canvas.rect(5, 6, 32, 17, fill=(254, 243, 199, 255), outline=WOOD_DARK)

    # Split rock graphic in center (left gray, right neon emerald green)
    canvas.rect(18, 9, 3, 5, fill=(100, 116, 139, 255), outline=COLOR_BLACK)
    canvas.rect(22, 9, 3, 5, fill=JADE_MID, outline=JADE_OUTLINE)
    canvas.set_pixel(22, 10, JADE_SPECULAR)

    # Text "1 CUT" (Top) and "RICH!" (Bottom)
    canvas.draw_bitmap(9, 10, [" # ", "## ", " # ", "###"], {"#": (220, 38, 38, 255), " ": None})
    canvas.draw_bitmap(28, 10, ["###", "#  ", "#  ", "###"], {"#": COLOR_BLACK, " ": None}) # C
    canvas.draw_bitmap(33, 10, ["# #", "# #", "###"], {"#": COLOR_BLACK, " ": None}) # U

    # Bottom "RICH!"
    canvas.draw_bitmap(10, 17, ["## ", "# #", "## ", "# #"], {"#": (22, 163, 74, 255), " ": None}) # R
    canvas.draw_bitmap(15, 17, ["###", " # ", " # ", "###"], {"#": (22, 163, 74, 255), " ": None}) # I
    canvas.draw_bitmap(20, 17, ["###", "#  ", "#  ", "###"], {"#": (22, 163, 74, 255), " ": None}) # C
    canvas.draw_bitmap(25, 17, ["# #", "###", "# #"], {"#": (22, 163, 74, 255), " ": None}) # H
    canvas.draw_bitmap(30, 17, ["#", "#", " ", "#"], {"#": (220, 38, 38, 255), " ": None}) # !

    canvas.save(out_path)

# =========================================================================
# 5. BUBBLES: Refined Rounded Pixel Speech Bubbles
# =========================================================================

def draw_refined_bubble_base(canvas: PixelCanvas):
    # 56x42 px canvas
    # Soft 1px drop shadow
    canvas.rect(6, 4, 46, 28, fill=(203, 213, 225, 255), outline=None)
    # White bubble body
    canvas.rect(5, 3, 46, 28, fill=COLOR_WHITE, outline=None)
    canvas.rect(3, 5, 50, 24, fill=COLOR_WHITE, outline=None)

    # Outlines
    canvas.hline(5, 50, 3, COLOR_BLACK)
    canvas.hline(5, 50, 30, COLOR_BLACK)
    canvas.vline(3, 5, 28, COLOR_BLACK)
    canvas.vline(52, 5, 28, COLOR_BLACK)
    canvas.set_pixel(4, 4, COLOR_BLACK)
    canvas.set_pixel(51, 4, COLOR_BLACK)
    canvas.set_pixel(4, 29, COLOR_BLACK)
    canvas.set_pixel(51, 29, COLOR_BLACK)

    # Bottom pointer tail pointing down-left at (16, 31) -> (11, 38)
    tail = [(16, 31), (17, 31), (15, 32), (16, 32), (14, 33), (15, 33),
            (13, 34), (14, 34), (12, 35), (13, 35), (11, 36), (12, 36), (10, 37)]
    for tx, ty in tail:
        canvas.set_pixel(tx, ty, COLOR_WHITE)
    canvas.line(18, 31, 11, 38, COLOR_BLACK, width=1)
    canvas.line(14, 31, 10, 38, COLOR_BLACK, width=1)

def generate_refined_bubble_waiting(out_path: str):
    canvas = PixelCanvas(56, 42)
    draw_refined_bubble_base(canvas)

    # Hourglass icon
    canvas.draw_bitmap(8, 12, [
        "#####",
        " #*# ",
        "  #  ",
        " #*# ",
        "#####"
    ], {"#": COLOR_DARK_GRAY, "*": (234, 179, 8, 255), " ": None})

    # Text "WAITING..."
    font = {
        "W": ["# #", "# #", "###", "# #"],
        "A": [" # ", "###", "# #", "# #"],
        "I": ["###", " # ", " # ", "###"],
        "T": ["###", " # ", " # ", " # "],
        "N": ["## ", "# #", "# #", "# #"],
        "G": ["###", "#  ", "# #", "###"]
    }
    cur_x = 17
    for ch in "WAITING":
        if ch in font:
            canvas.draw_bitmap(cur_x, 13, font[ch], {"#": COLOR_BLACK, " ": None})
        cur_x += 4
    canvas.set_pixel(46, 16, COLOR_BLACK)
    canvas.set_pixel(48, 16, COLOR_BLACK)

    canvas.save(out_path)

def generate_refined_bubble_opened_green(out_path: str):
    canvas = PixelCanvas(56, 42)
    draw_refined_bubble_base(canvas)

    # Sparkling Emerald Gem icon
    canvas.ellipse(11, 15, 4, 3, fill=JADE_HIGH, outline=JADE_OUTLINE)
    canvas.set_pixel(10, 14, JADE_SPECULAR)
    canvas.set_pixel(7, 11, (34, 197, 94, 255))
    canvas.set_pixel(15, 10, (34, 197, 94, 255))

    # Text "GREEN!"
    canvas.draw_bitmap(19, 12, ["###", "#  ", "# #", "###"], {"#": (22, 163, 74, 255), " ": None}) # G
    canvas.draw_bitmap(24, 12, ["## ", "# #", "## ", "# #"], {"#": (22, 163, 74, 255), " ": None}) # R
    canvas.draw_bitmap(29, 12, ["###", "## ", "#  ", "###"], {"#": (22, 163, 74, 255), " ": None}) # E
    canvas.draw_bitmap(34, 12, ["###", "## ", "#  ", "###"], {"#": (22, 163, 74, 255), " ": None}) # E
    canvas.draw_bitmap(39, 12, ["## ", "# #", "# #", "# #"], {"#": (22, 163, 74, 255), " ": None}) # N
    canvas.draw_bitmap(44, 12, ["#", "#", " ", "#"], {"#": (220, 38, 38, 255), " ": None}) # !
    canvas.draw_bitmap(47, 12, ["#", "#", " ", "#"], {"#": (220, 38, 38, 255), " ": None}) # !

    canvas.save(out_path)

def generate_refined_bubble_looks_good(out_path: str):
    canvas = PixelCanvas(56, 42)
    draw_refined_bubble_base(canvas)

    # Thumbs up icon
    canvas.draw_bitmap(8, 12, [
        "  ## ",
        "  ## ",
        "#####",
        "#####",
        " ### "
    ], {"#": (34, 197, 94, 255), " ": None})

    # Text "GOOD!"
    canvas.draw_bitmap(18, 13, ["###", "#  ", "# #", "###"], {"#": (34, 197, 94, 255), " ": None}) # G
    canvas.draw_bitmap(24, 13, ["###", "# #", "# #", "###"], {"#": (34, 197, 94, 255), " ": None}) # O
    canvas.draw_bitmap(30, 13, ["###", "# #", "# #", "###"], {"#": (34, 197, 94, 255), " ": None}) # O
    canvas.draw_bitmap(36, 13, ["## ", "# #", "# #", "## "], {"#": (34, 197, 94, 255), " ": None}) # D
    canvas.draw_bitmap(42, 13, ["#", "#", " ", "#"], {"#": (220, 38, 38, 255), " ": None}) # !

    canvas.save(out_path)

# =========================================================================
# BUILD RUNNER FOR REFINED COMPONENTS
# =========================================================================

def build_all_refined_priority1(base_dir: str):
    scene_dir = os.path.join(base_dir, "scene")
    props_dir = os.path.join(base_dir, "props")
    gems_dir = os.path.join(base_dir, "gems")
    signs_dir = os.path.join(base_dir, "signs")

    print("[1/5] Building Refined Table and Tablecloths...")
    generate_refined_table_wood(os.path.join(scene_dir, "scene_table_wood.png"))
    generate_refined_tablecloth_runner(os.path.join(scene_dir, "scene_table_cloth_runner.png"))
    generate_refined_tablecloth_drape(os.path.join(scene_dir, "scene_table_cloth_drape.png"))
    # Also update scene_table_complete with the new 3D table and drape
    # We can composite the table and drape
    t_wood = Image.open(os.path.join(scene_dir, "scene_table_wood.png")).convert("RGBA")
    t_drape = Image.open(os.path.join(scene_dir, "scene_table_cloth_drape.png")).convert("RGBA")
    comp_t = Image.new("RGBA", (128, 72), (0, 0, 0, 0))
    comp_t.alpha_composite(t_wood)
    comp_t.alpha_composite(t_drape)
    comp_t.save(os.path.join(scene_dir, "scene_table_complete.png"))

    print("[2/5] Building Refined Props & Tools...")
    generate_refined_small_stool(os.path.join(props_dir, "prop_small_stool.png"))
    generate_refined_flashlight(os.path.join(props_dir, "prop_flashlight.png"))
    generate_refined_magnifier(os.path.join(props_dir, "prop_magnifier.png"))
    generate_refined_stone_cutter(os.path.join(props_dir, "prop_stone_cutter.png"))
    generate_refined_digital_scale(os.path.join(props_dir, "prop_digital_scale.png"))

    print("[3/5] Building Refined 3D Volumetric Gems & Stones...")
    generate_refined_raw_stone_gray(os.path.join(gems_dir, "gem_raw_stone_gray.png"))
    generate_refined_raw_stone_marked(os.path.join(gems_dir, "gem_raw_stone_marked.png"))
    generate_refined_raw_stone_open_green(os.path.join(gems_dir, "gem_raw_stone_open_green.png"))

    # 5 Polished Jades
    generate_refined_jade_cabochon(os.path.join(gems_dir, "gem_jade_imperial_green.png"), {
        "specular": JADE_SPECULAR, "high": JADE_HIGH, "mid": JADE_MID, "deep": JADE_DEEP, "outline": JADE_OUTLINE
    })
    generate_refined_jade_cabochon(os.path.join(gems_dir, "gem_jade_white.png"), {
        "specular": (255, 255, 255, 255), "high": (248, 250, 252, 255), "mid": (226, 232, 240, 255), "deep": (148, 163, 184, 255), "outline": (100, 116, 139, 255)
    })
    generate_refined_jade_cabochon(os.path.join(gems_dir, "gem_jade_purple.png"), {
        "specular": (245, 208, 254, 255), "high": (216, 180, 254, 255), "mid": (168, 85, 247, 255), "deep": (126, 34, 206, 255), "outline": (88, 28, 135, 255)
    })
    generate_refined_jade_floating_flower(os.path.join(gems_dir, "gem_jade_floating_flower.png"))
    generate_refined_jade_bangle(os.path.join(gems_dir, "gem_jade_bangle.png"))

    print("[4/5] Building Refined Tripod Signs & Bubbles...")
    generate_refined_sign_browse(os.path.join(signs_dir, "sign_browse_freely.png"))
    generate_refined_sign_one_cut(os.path.join(signs_dir, "sign_one_cut_rich_or_broke.png"))
    generate_refined_bubble_waiting(os.path.join(signs_dir, "bubble_waiting.png"))
    generate_refined_bubble_opened_green(os.path.join(signs_dir, "bubble_opened_green.png"))
    generate_refined_bubble_looks_good(os.path.join(signs_dir, "bubble_looks_good.png"))

    print("All Priority-1 refined components successfully generated!")

if __name__ == "__main__":
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    build_all_refined_priority1(base_dir)
