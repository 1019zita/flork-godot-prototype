"""
test_generate_new_flork.py
"""
import os
from PIL import Image
from pixel_canvas import PixelCanvas, COLOR_BLACK, COLOR_WHITE, COLOR_LIGHT_GRAY

def build_flork_body_45(canvas: PixelCanvas):
    # 1. Legs
    # Rear leg (Left)
    canvas.line(38, 70, 34, 86, COLOR_BLACK, width=2)
    canvas.hline(33, 38, 86, COLOR_BLACK) # foot
    # Front leg (Right)
    canvas.line(56, 70, 58, 86, COLOR_BLACK, width=2)
    canvas.hline(57, 63, 86, COLOR_BLACK) # foot

    # 2. Body scanlines
    scanlines = {}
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

    for y in range(33, 71):
        xl = int(31 - (y - 33) * (3.0 / 37.0))
        if y <= 35:
            xr = 65
        elif y <= 48:
            xr = 66
        else:
            xr = 67
        scanlines[y] = (xl, xr)

    # Fill body
    for y, (xl, xr) in scanlines.items():
        for x in range(xl, xr + 1):
            # Subtle back & bottom shadow
            if x <= xl + 1 or y >= 68:
                canvas.set_pixel(x, y, COLOR_LIGHT_GRAY)
            else:
                canvas.set_pixel(x, y, COLOR_WHITE)

    # Outline
    for y, (xl, xr) in scanlines.items():
        canvas.set_pixel(xl, y, COLOR_BLACK)
        canvas.set_pixel(xr, y, COLOR_BLACK)

    # Top dome cap
    top_xl, top_xr = scanlines[19]
    canvas.hline(top_xl, top_xr, 19, COLOR_BLACK)

    # Bottom closure
    bot_xl, bot_xr = scanlines[70]
    canvas.hline(bot_xl, bot_xr, 70, COLOR_BLACK)

    # Horizontal snout underside outline at y=32 (from x=65 to 70)
    canvas.hline(65, 70, 32, COLOR_BLACK)

    # 3. Eyes
    # Rear eye (47, 26) size 2x3
    canvas.rect(47, 25, 2, 3, fill=COLOR_BLACK)
    # Front eye (63, 26) size 2x3
    canvas.rect(63, 25, 2, 3, fill=COLOR_BLACK)

def draw_fingers_3(canvas: PixelCanvas, hx: int, hy: int, direction="down-right"):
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

# Test build
c = PixelCanvas(96, 96)
build_flork_body_45(c)
# Flat mouth
c.hline(41, 65, 33, COLOR_BLACK)
# Arms
c.line(32, 42, 26, 52, COLOR_BLACK, width=2)
c.line(26, 52, 33, 58, COLOR_BLACK, width=2)
draw_fingers_3(c, 33, 58, "down-right")

c.line(66, 43, 73, 52, COLOR_BLACK, width=2)
c.line(73, 52, 67, 59, COLOR_BLACK, width=2)
draw_fingers_3(c, 67, 59, "down-left")

c.save("pixel_assets/tools/test_flork_45_perfect.png")
print("Saved test_flork_45_perfect.png")
