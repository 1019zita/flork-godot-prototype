"""
render_flork_prototype.py
"""
from PIL import Image, ImageDraw

def render_flork(neutral=True, smile=False, reach=False, apron=False):
    img = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Colors
    BLACK = (24, 24, 27, 255)
    WHITE = (255, 255, 255, 255)
    SHADOW = (226, 232, 240, 255)
    DEEP_SHADOW = (203, 213, 225, 255)

    # 1. Legs (stick legs)
    # Left leg (rear)
    draw.line([(38, 70), (34, 86)], fill=BLACK, width=2)
    draw.line([(34, 86), (39, 86)], fill=BLACK, width=2) # foot pointing right
    # Right leg (front)
    draw.line([(57, 70), (59, 86)], fill=BLACK, width=2)
    draw.line([(59, 86), (65, 86)], fill=BLACK, width=2) # foot pointing right

    # 2. Body Polygon
    # Trace scanlines for crisp pixel art
    # Let's define the left edge and right edge for every y from 19 to 70
    poly_pts = [
        # Back (bottom to top)
        (28, 70), (28, 62), (29, 52), (30, 42), (32, 33), (35, 27), (39, 23), (44, 20),
        # Top head
        (50, 19), (57, 19), (62, 20),
        # Forehead & snout (bulging forward to the right)
        (66, 22), (68, 25), (70, 28), (70, 32),
        # Chin step-in (under the snout)
        (65, 33),
        # Front chest & belly (descending down to bottom)
        (65, 38), (66, 48), (67, 58), (67, 70),
    ]

    draw.polygon(poly_pts, fill=WHITE)
    draw.line(poly_pts + [(28, 70)], fill=BLACK, width=1)

    # Add subtle shading along back edge and bottom
    for y in range(55, 70):
        img.putpixel((29, y), SHADOW)
        img.putpixel((30, y), SHADOW)
    for x in range(30, 67):
        img.putpixel((x, 69), SHADOW)

    # 3. Eyes (Flork's derpy, wide-spaced black dot eyes)
    # Left eye: farther back on head (47, 26), 2x3 pixels
    draw.rectangle([47, 25, 48, 27], fill=BLACK)
    # Right eye: near the protruding snout (63, 26), 2x3 pixels
    draw.rectangle([63, 25, 64, 27], fill=BLACK)

    # 4. Mouth (Flork's iconic long horizontal mouth under the snout)
    if neutral or reach or apron:
        # Straight flat line running from deep inside the face out to under the snout (x=41 to 65 at y=33)
        draw.line([(41, 33), (65, 33)], fill=BLACK, width=1)
    elif smile:
        # Smiling: curves slightly down and tips up on the left
        draw.line([(43, 33), (65, 33)], fill=BLACK, width=1)
        draw.line([(39, 31), (43, 33)], fill=BLACK, width=1) # upturn corner

    # 5. Apron (if stall owner version)
    if apron:
        APRON_NAVY = (30, 41, 59, 255)
        APRON_HIGH = (51, 65, 85, 255)
        APRON_TRIM = (226, 232, 240, 255)
        # Neck strap from back shoulder to chest
        draw.line([(44, 40), (49, 44)], fill=BLACK, width=1)
        # Apron bib and skirt covering front/side of torso
        apron_pts = [
            (40, 45), (65, 44), (66, 70), (34, 70), (35, 52)
        ]
        draw.polygon(apron_pts, fill=APRON_NAVY)
        draw.line(apron_pts + [(40, 45)], fill=BLACK, width=1)
        # Pocket
        draw.rectangle([44, 54, 56, 62], fill=APRON_HIGH, outline=APRON_TRIM)
        # Top trim
        draw.line([(40, 45), (65, 44)], fill=APRON_TRIM, width=1)

    # 6. Arms
    if neutral or smile or apron:
        # Left arm (rear arm from back shoulder x=32, y=43)
        # Reaching down-right towards the middle
        draw.line([(32, 43), (26, 54)], fill=BLACK, width=2)
        draw.line([(26, 54), (33, 60)], fill=BLACK, width=2)
        # 3 little finger lines at (33, 60)
        draw.line([(33, 60), (36, 59)], fill=BLACK, width=1)
        draw.line([(33, 60), (37, 61)], fill=BLACK, width=1)
        draw.line([(33, 60), (35, 63)], fill=BLACK, width=1)

        # Right arm (front arm from chest under chin x=66, y=44)
        # Extending down-forward
        draw.line([(66, 44), (73, 53)], fill=BLACK, width=2)
        draw.line([(73, 53), (67, 61)], fill=BLACK, width=2)
        # 3 little fingers
        draw.line([(67, 61), (64, 60)], fill=BLACK, width=1)
        draw.line([(67, 61), (63, 62)], fill=BLACK, width=1)
        draw.line([(67, 61), (64, 64)], fill=BLACK, width=1)

    elif reach:
        # Left arm: resting beside body
        draw.line([(32, 43), (28, 60)], fill=BLACK, width=2)
        draw.line([(28, 60), (27, 63)], fill=BLACK, width=1)
        draw.line([(28, 60), (29, 63)], fill=BLACK, width=1)

        # Right arm: extending forward-downwards towards table
        draw.line([(66, 44), (76, 50)], fill=BLACK, width=2)
        draw.line([(76, 50), (84, 57)], fill=BLACK, width=2)
        # Pointing fingers
        draw.line([(84, 57), (88, 56)], fill=BLACK, width=1)
        draw.line([(84, 57), (89, 58)], fill=BLACK, width=1)
        draw.line([(84, 57), (87, 60)], fill=BLACK, width=1)

    return img

img_neutral = render_flork(neutral=True)
img_neutral.save("pixel_assets/tools/test_flork_new.png")
print("Saved test_flork_new.png")
