"""
test_flork_scanlines.py
"""
from PIL import Image

def build_flork_45_scanlines():
    # Return dict of y -> (x_left, x_right)
    scanlines = {}
    # Dome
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

    # Snout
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

    # Chin step-in & chest
    for y in range(33, 71):
        # Back edge gently slopes 31 -> 28
        xl = int(31 - (y - 33) * (3.0 / 37.0))
        # Front edge: at 33-35 is 65, then expands to 66 at 45, and 67 at 58..70
        if y <= 35:
            xr = 65
        elif y <= 50:
            xr = 66
        else:
            xr = 67
        scanlines[y] = (xl, xr)

    return scanlines

scanlines = build_flork_45_scanlines()
print(f"Total scanline rows: {len(scanlines)}")
print("Row 31:", scanlines[31])
print("Row 32 (snout):", scanlines[32])
print("Row 33 (chin):", scanlines[33])
print("Row 70 (bottom):", scanlines[70])
