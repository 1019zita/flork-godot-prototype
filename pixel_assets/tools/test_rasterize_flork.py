"""
test_rasterize_flork.py
"""
import math
from PIL import Image, ImageDraw

# Let's sample the SVG cubic beziers directly
def cubic_bezier(p0, p1, p2, p3, n=50):
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        it = 1.0 - t
        x = it**3 * p0[0] + 3*it**2*t * p1[0] + 3*it*t**2 * p2[0] + t**3 * p3[0]
        y = it**3 * p0[1] + 3*it**2*t * p1[1] + 3*it*t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts

# Body path6 in SVG coordinates:
# m 40.633664, 92.227724
# c 0,0 -0.225239,-39.005568 6.683169,-55.871288
# (p0=(40.63, 92.23), p1=(40.63, 92.23), p2=(40.63-0.23, 92.23-39.01)=(40.40, 53.22), p3=(40.63+6.68, 92.23-55.87)=(47.31, 36.36))
# c 2.93874,-7.174443 9.88836,-13.834436 17.376239,-16.841584
# (p0=(47.31, 36.36), p1=(50.25, 29.19), p2=(57.20, 22.53), p3=(64.69, 19.52))
# c 8.600135,-3.453832 19.172133,-3.646235 27.80198,-0.267327
# (p0=(64.69, 19.52), p1=(73.29, 16.07), p2=(83.86, 15.87), p3=(92.49, 19.25))
# c 3.991457,1.562805 6.801574,5.070658 8.287128,8.821783
# (p0=(92.49, 19.25), p1=(96.48, 20.81), p2=(99.29, 24.32), p3=(100.78, 28.07))
# c 1.18118,2.982545 0,9.623761 0,9.623761
# (p0=(100.78, 28.07), p1=(101.96, 31.05), p2=(100.78, 37.69), p3=(100.78, 37.69))
# l -5.881187, -0.267324 -> (94.90, 37.42)
# l 2.673266, 55.60396 -> (97.57, 93.02)
# l back to (40.63, 92.23)

svg_pts = []
svg_pts.extend(cubic_bezier((40.63, 92.23), (40.63, 92.23), (40.40, 53.22), (47.31, 36.36)))
svg_pts.extend(cubic_bezier((47.31, 36.36), (50.25, 29.19), (57.20, 22.53), (64.69, 19.52)))
svg_pts.extend(cubic_bezier((64.69, 19.52), (73.29, 16.07), (83.86, 15.87), (92.49, 19.25)))
svg_pts.extend(cubic_bezier((92.49, 19.25), (96.48, 20.81), (99.29, 24.32), (100.78, 28.07)))
svg_pts.extend(cubic_bezier((100.78, 28.07), (101.96, 31.05), (100.78, 37.69), (100.78, 37.69)))
svg_pts.append((94.90, 37.42))
svg_pts.append((97.57, 93.02))
svg_pts.append((40.63, 92.23))

# Scale to 96x96
scale = 0.68
sx_center = 70.0
sy_top = 16.0
px_center = 48.0
py_top = 18.0

px_poly = []
for sx, sy in svg_pts:
    px = px_center + (sx - sx_center) * scale
    py = py_top + (sy - sy_top) * scale
    px_poly.append((round(px), round(py)))

# Remove adjacent duplicates
clean_poly = []
for p in px_poly:
    if not clean_poly or clean_poly[-1] != p:
        clean_poly.append(p)

print("Number of boundary points:", len(clean_poly))
print("Sample points:")
for p in clean_poly[::5]:
    print(" ", p)
