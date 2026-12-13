"""
compute_flork_pixel_coords.py
"""
import math

# Target canvas 96x96
# SVG points:
# Body:
# Top head: (65, 19.5) -> (92.5, 19.3)
# Snout tip: (100.8, 28.1) down to (100.8, 37.7)
# Chin step: from (100.8, 37.7) steps in to (94.9, 37.4)
# Belly/Front: from (94.9, 37.4) down to (97.6, 93.0)
# Bottom: (97.6, 93.0) to (40.6, 92.2)
# Back: (40.6, 92.2) up to (47.3, 36.4), then curves to (65, 19.5)
# Left eye: (69.2, 31.7)
# Right eye: (91.6, 31.4)
# Mouth: line (56.9, 36.9) to (94.6, 37.2)
# Left arm shoulder: (43.8, 44.6), hand: (28.3, 76.2)
# Right arm shoulder: (96.2, 45.7), hand: (110.7, 72.2)
# Left leg: hip (56.1, 93.3), foot (50.8, 119.2)
# Right leg: hip (83.7, 93.8), foot (88.0, 118.7)

scale = 0.68
sx_center = 70.0
sy_top = 18.0
px_center = 48.0
py_top = 18.0

def to_px(sx, sy):
    px = int(round(px_center + (sx - sx_center) * scale))
    py = int(round(py_top + (sy - sy_top) * scale))
    return px, py

print("--- Transformed Pixel Coordinates ---")
print("Top head left:", to_px(64.7, 19.5))
print("Top head right:", to_px(92.5, 19.3))
print("Snout top-front:", to_px(100.8, 28.1))
print("Snout bottom-front:", to_px(100.8, 37.7))
print("Chin step-in:", to_px(94.9, 37.4))
print("Chest/belly front:", to_px(97.6, 93.0))
print("Back bottom:", to_px(40.6, 92.2))
print("Back middle:", to_px(47.3, 36.4))
print("Left eye:", to_px(69.2, 31.7))
print("Right eye:", to_px(91.6, 31.4))
print("Mouth start:", to_px(56.9, 36.9))
print("Mouth end (chin):", to_px(94.6, 37.2))
print("Left leg hip/foot:", to_px(56.1, 93.3), to_px(50.8, 119.2))
print("Right leg hip/foot:", to_px(83.7, 93.8), to_px(88.0, 118.7))
print("Left arm shoulder/hand:", to_px(43.8, 44.6), to_px(28.3, 76.2))
print("Right arm shoulder/hand:", to_px(96.2, 45.7), to_px(110.7, 72.2))
