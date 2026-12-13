"""
draw_gems.py - Generates pixel art gems, rough stones, and jade jewelry.
"""

import os
from pixel_canvas import (
    PixelCanvas, COLOR_BLACK, COLOR_WHITE, COLOR_LIGHT_GRAY,
    COLOR_MID_GRAY, COLOR_DARK_GRAY,
    JADE_SPECULAR, JADE_HIGH, JADE_MID, JADE_DEEP, JADE_DARK, JADE_OUTLINE
)

def generate_raw_stone_gray(out_path: str):
    canvas = PixelCanvas(36, 32)
    # Chunky angular rough stone
    STONE_HIGH = (161, 161, 170, 255) # #A1A1AA
    STONE_MID = (113, 113, 122, 255)  # #71717A
    STONE_DARK = (82, 82, 91, 255)    # #52525B
    STONE_DEEP = (63, 63, 70, 255)    # #3F3F46
    STONE_OUT = (39, 39, 42, 255)     # #27272A

    # Polygon profile
    pts = [
        (13, 6), (23, 7), (29, 13), (32, 21), (29, 27),
        (7, 27), (4, 21), (5, 14), (8, 9)
    ]
    # Fill rough rock
    for y in range(6, 28):
        # Scanline fill
        # Calculate x boundaries roughly
        if y < 10:
            xl, xr = 13 - (y - 6), 23 + (y - 6)
        elif y < 22:
            xl, xr = 4, 32
        else:
            xl, xr = 4 + (y - 21), 32 - (y - 21)
        for x in range(xl, xr + 1):
            # Facet lighting: top left is high/mid, bottom right is dark/deep
            if x < 18 and y < 16:
                c = STONE_HIGH if (x + y) % 3 == 0 else STONE_MID
            elif y > 20:
                c = STONE_DEEP if (x + y) % 2 == 0 else STONE_DARK
            else:
                c = STONE_MID if x < 24 else STONE_DARK
            canvas.set_pixel(x, y, c)

    # Rock facets and natural crack lines
    canvas.line(13, 6, 18, 16, STONE_DEEP, width=1)
    canvas.line(18, 16, 29, 18, STONE_DEEP, width=1)
    canvas.line(18, 16, 16, 27, STONE_DEEP, width=1)
    canvas.line(8, 14, 18, 16, STONE_HIGH, width=1) # Facet ridge

    # Rock crust outline
    canvas.line(13, 6, 23, 7, STONE_OUT)
    canvas.line(23, 7, 29, 13, STONE_OUT)
    canvas.line(29, 13, 32, 21, STONE_OUT)
    canvas.line(32, 21, 29, 27, STONE_OUT)
    canvas.line(29, 27, 7, 27, STONE_OUT)
    canvas.line(7, 27, 4, 21, STONE_OUT)
    canvas.line(4, 21, 5, 14, STONE_OUT)
    canvas.line(5, 14, 8, 9, STONE_OUT)
    canvas.line(8, 9, 13, 6, STONE_OUT)

    canvas.save(out_path)

def generate_raw_stone_open_green(out_path: str):
    canvas = PixelCanvas(36, 32)
    # Generate base gray stone first
    STONE_HIGH = (161, 161, 170, 255)
    STONE_MID = (113, 113, 122, 255)
    STONE_DARK = (82, 82, 91, 255)
    STONE_DEEP = (63, 63, 70, 255)
    STONE_OUT = (39, 39, 42, 255)

    for y in range(6, 28):
        if y < 10:
            xl, xr = 13 - (y - 6), 23 + (y - 6)
        elif y < 22:
            xl, xr = 4, 32
        else:
            xl, xr = 4 + (y - 21), 32 - (y - 21)
        for x in range(xl, xr + 1):
            if x < 18 and y < 16:
                c = STONE_HIGH if (x + y) % 3 == 0 else STONE_MID
            elif y > 20:
                c = STONE_DEEP if (x + y) % 2 == 0 else STONE_DARK
            else:
                c = STONE_MID if x < 24 else STONE_DARK
            canvas.set_pixel(x, y, c)

    # Outlines
    canvas.line(13, 6, 23, 7, STONE_OUT)
    canvas.line(23, 7, 29, 13, STONE_OUT)
    canvas.line(29, 13, 32, 21, STONE_OUT)
    canvas.line(32, 21, 29, 27, STONE_OUT)
    canvas.line(29, 27, 7, 27, STONE_OUT)
    canvas.line(7, 27, 4, 21, STONE_OUT)
    canvas.line(4, 21, 5, 14, STONE_OUT)
    canvas.line(5, 14, 8, 9, STONE_OUT)
    canvas.line(8, 9, 13, 6, STONE_OUT)

    # Now carve a large open window on the right side exposing pure vivid emerald!
    # Window slice from (17, 9) to (29, 20)
    for wy in range(9, 21):
        for wx in range(17, 30):
            # Elliptical cut window
            dx = (wx - 23) / 6.0
            dy = (wy - 15) / 5.5
            if dx*dx + dy*dy <= 1.0:
                if dx < -0.3 and dy < -0.3:
                    canvas.set_pixel(wx, wy, JADE_SPECULAR) # Bright glint
                elif dx + dy < 0:
                    canvas.set_pixel(wx, wy, JADE_HIGH)
                elif dx + dy < 0.6:
                    canvas.set_pixel(wx, wy, JADE_MID)
                else:
                    canvas.set_pixel(wx, wy, JADE_DEEP)

    # Window cut edge outline
    for wy in range(8, 22):
        for wx in range(16, 31):
            dx = (wx - 23) / 6.0
            dy = (wy - 15) / 5.5
            d = dx*dx + dy*dy
            if 0.85 < d <= 1.15:
                canvas.set_pixel(wx, wy, JADE_OUTLINE)

    canvas.save(out_path)

def generate_jade_cabochon(out_path: str, palette: dict):
    canvas = PixelCanvas(24, 24)
    # Oval cabochon gem centered at (12, 12), rx=8, ry=6
    cx, cy, rx, ry = 12, 12, 8, 6

    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / float(rx)
            dy = (y - cy) / float(ry)
            d = dx*dx + dy*dy
            if d <= 1.0:
                # Shading based on distance and light from top-left
                light_val = dx + dy # -2 to +2
                if light_val < -0.9:
                    canvas.set_pixel(x, y, palette["specular"])
                elif light_val < -0.2:
                    canvas.set_pixel(x, y, palette["high"])
                elif light_val < 0.5:
                    canvas.set_pixel(x, y, palette["mid"])
                elif light_val < 1.0:
                    canvas.set_pixel(x, y, palette["deep"])
                else:
                    canvas.set_pixel(x, y, palette["dark"])
            elif d <= 1.25:
                canvas.set_pixel(x, y, palette["outline"])

    # Double specular glint dot at (9, 9)
    canvas.set_pixel(9, 9, COLOR_WHITE)
    canvas.set_pixel(10, 9, COLOR_WHITE)
    canvas.set_pixel(9, 10, COLOR_WHITE)

    canvas.save(out_path)

def generate_jade_floating_flower(out_path: str):
    canvas = PixelCanvas(24, 24)
    cx, cy, rx, ry = 12, 12, 8, 6
    # Icy translucent white base with emerald floating moss flecks
    BASE_HIGH = (255, 255, 255, 255)
    BASE_MID = (241, 245, 249, 255)
    BASE_DARK = (203, 213, 225, 255)
    BASE_OUT = (100, 116, 139, 255)

    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / float(rx)
            dy = (y - cy) / float(ry)
            d = dx*dx + dy*dy
            if d <= 1.0:
                light_val = dx + dy
                c = BASE_HIGH if light_val < -0.4 else (BASE_MID if light_val < 0.6 else BASE_DARK)
                canvas.set_pixel(x, y, c)
            elif d <= 1.25:
                canvas.set_pixel(x, y, BASE_OUT)

    # Green floating flower moss specks
    flower_pts = [(9, 11), (10, 11), (10, 12), (14, 13), (15, 13), (15, 14), (12, 9), (13, 10)]
    for fx, fy in flower_pts:
        canvas.set_pixel(fx, fy, JADE_MID)
    canvas.set_pixel(10, 12, JADE_HIGH)
    canvas.set_pixel(15, 13, JADE_HIGH)

    # Specular glint
    canvas.set_pixel(9, 9, COLOR_WHITE)
    canvas.set_pixel(10, 9, COLOR_WHITE)

    canvas.save(out_path)

def generate_jade_pebbles(out_path: str):
    canvas = PixelCanvas(28, 24)
    # A cluster of small colorful jade pebbles
    pebbles = [
        # (cx, cy, rx, ry, color_mid, color_high, color_out)
        (8, 14, 4, 3, JADE_MID, JADE_HIGH, JADE_OUTLINE),
        (16, 13, 5, 4, (241, 245, 249, 255), COLOR_WHITE, (100, 116, 139, 255)), # White jade
        (23, 15, 3, 3, (168, 85, 247, 255), (192, 132, 252, 255), (88, 28, 135, 255)), # Lavender
        (12, 18, 4, 3, (245, 158, 11, 255), (252, 211, 77, 255), (120, 53, 15, 255)), # Yellow
        (20, 19, 4, 3, JADE_HIGH, JADE_SPECULAR, JADE_OUTLINE)
    ]
    for cx, cy, rx, ry, c_mid, c_high, c_out in pebbles:
        canvas.ellipse(cx, cy, rx, ry, fill=c_mid, outline=c_out)
        canvas.set_pixel(cx - 1, cy - 1, c_high)
        canvas.set_pixel(cx, cy - 1, COLOR_WHITE)

    canvas.save(out_path)

def generate_jade_bangle(out_path: str):
    canvas = PixelCanvas(32, 32)
    # Circular jade ring: outer radius 11, inner radius 6
    cx, cy = 16, 16
    for y in range(4, 28):
        for x in range(4, 28):
            d = ((x - cx)**2 + (y - cy)**2)**0.5
            if 6.0 <= d <= 11.0:
                # Angle around ring
                angle = (x - cx) + (y - cy)
                if angle < -8:
                    canvas.set_pixel(x, y, JADE_SPECULAR)
                elif angle < -2:
                    canvas.set_pixel(x, y, JADE_HIGH)
                elif angle < 6:
                    canvas.set_pixel(x, y, JADE_MID)
                else:
                    canvas.set_pixel(x, y, JADE_DEEP)
            elif 5.0 <= d < 6.0 or 11.0 < d <= 12.0:
                canvas.set_pixel(x, y, JADE_OUTLINE)

    # Specular shine arc at top-left
    canvas.set_pixel(11, 7, COLOR_WHITE)
    canvas.set_pixel(10, 8, COLOR_WHITE)
    canvas.set_pixel(9, 9, COLOR_WHITE)
    canvas.set_pixel(8, 10, COLOR_WHITE)

    canvas.save(out_path)

def generate_jade_pendant(out_path: str):
    canvas = PixelCanvas(24, 32)
    # Red braided silk cord at top
    RED_CORD = (220, 38, 38, 255)
    RED_DARK = (153, 27, 27, 255)
    canvas.line(12, 3, 12, 8, RED_CORD, width=2)
    canvas.rect(10, 8, 5, 3, fill=RED_DARK, outline=COLOR_BLACK) # Cord knot

    # Rectangular jade tablet (x=6 to x=18, y=11 to y=27)
    canvas.rect(6, 11, 13, 17, fill=JADE_MID, outline=JADE_OUTLINE)
    canvas.vline(7, 12, 26, JADE_HIGH)
    canvas.hline(7, 17, 12, JADE_HIGH)
    canvas.vline(17, 12, 26, JADE_DEEP)
    canvas.hline(7, 17, 26, JADE_DEEP)

    # Carved cloud motif lines inside
    canvas.set_pixel(11, 15, JADE_SPECULAR)
    canvas.set_pixel(12, 16, JADE_SPECULAR)
    canvas.set_pixel(13, 15, JADE_SPECULAR)
    canvas.set_pixel(12, 20, JADE_HIGH)

    canvas.save(out_path)

def generate_jade_bead_bracelet(out_path: str):
    canvas = PixelCanvas(32, 32)
    # Ring of 8 glossy round jade beads
    import math
    cx, cy = 16, 16
    radius = 9.5
    for i in range(8):
        theta = i * (2 * math.pi / 8)
        bx = int(cx + radius * math.cos(theta))
        by = int(cy + radius * math.sin(theta))
        canvas.circle = canvas.ellipse # alias
        canvas.ellipse(bx, by, 3, 3, fill=JADE_MID, outline=JADE_OUTLINE)
        canvas.set_pixel(bx - 1, by - 1, JADE_HIGH)
        canvas.set_pixel(bx - 1, by - 1, COLOR_WHITE)

    canvas.save(out_path)

def generate_all_gems(gems_dir: str):
    # Core
    generate_raw_stone_gray(os.path.join(gems_dir, "gem_raw_stone_gray.png"))
    generate_raw_stone_open_green(os.path.join(gems_dir, "gem_raw_stone_open_green.png"))

    # Imperial Green
    generate_jade_cabochon(os.path.join(gems_dir, "gem_jade_imperial_green.png"), {
        "specular": JADE_SPECULAR, "high": JADE_HIGH, "mid": JADE_MID,
        "deep": JADE_DEEP, "dark": JADE_DARK, "outline": JADE_OUTLINE
    })

    # White Jade
    generate_jade_cabochon(os.path.join(gems_dir, "gem_jade_white.png"), {
        "specular": (255, 255, 255, 255), "high": (248, 250, 252, 255),
        "mid": (226, 232, 240, 255), "deep": (203, 213, 225, 255),
        "dark": (148, 163, 184, 255), "outline": (100, 116, 139, 255)
    })

    # Lavender Jade
    generate_jade_cabochon(os.path.join(gems_dir, "gem_jade_purple.png"), {
        "specular": (245, 208, 254, 255), "high": (216, 180, 254, 255),
        "mid": (168, 85, 247, 255), "deep": (126, 34, 206, 255),
        "dark": (88, 28, 135, 255), "outline": (59, 7, 100, 255)
    })

    # Yellow Jade
    generate_jade_cabochon(os.path.join(gems_dir, "gem_jade_yellow.png"), {
        "specular": (254, 240, 138, 255), "high": (250, 204, 21, 255),
        "mid": (217, 119, 6, 255), "deep": (180, 83, 9, 255),
        "dark": (120, 53, 15, 255), "outline": (69, 26, 3, 255)
    })

    # Light Green Jade
    generate_jade_cabochon(os.path.join(gems_dir, "gem_jade_light_green.png"), {
        "specular": (236, 253, 245, 255), "high": (167, 243, 208, 255),
        "mid": (52, 211, 153, 255), "deep": (16, 185, 129, 255),
        "dark": (5, 150, 105, 255), "outline": (4, 120, 87, 255)
    })

    # Floating Flower
    generate_jade_floating_flower(os.path.join(gems_dir, "gem_jade_floating_flower.png"))

    # Jewelry & Pebbles
    generate_jade_pebbles(os.path.join(gems_dir, "gem_jade_pebbles.png"))
    generate_jade_bangle(os.path.join(gems_dir, "gem_jade_bangle.png"))
    generate_jade_pendant(os.path.join(gems_dir, "gem_jade_pendant.png"))
    generate_jade_bead_bracelet(os.path.join(gems_dir, "gem_jade_bead_bracelet.png"))
    print("Gems generated successfully!")
