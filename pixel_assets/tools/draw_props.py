"""
draw_props.py - Generates pixel art props and tools for Flork jade stall.
"""

import os
from pixel_canvas import (
    PixelCanvas, COLOR_BLACK, COLOR_DARK_GRAY, COLOR_MID_GRAY, COLOR_LIGHT_GRAY,
    COLOR_WHITE, WOOD_HIGH, WOOD_MID, WOOD_DARK, WOOD_DEEP
)

def generate_flashlight(out_path: str):
    canvas = PixelCanvas(32, 32)
    # Tactical 45-degree angle flashlight pointing top-right
    # Colors
    METAL_LIGHT = (203, 213, 225, 255)
    METAL_MID = (100, 116, 139, 255)
    METAL_DARK = (51, 65, 85, 255)
    LENS_GLOW = (56, 189, 248, 255)
    LENS_SPEC = (255, 255, 255, 255)
    BUTTON_RED = (239, 68, 68, 255)

    # Tail cap (x=6 to 9, y=22 to 25)
    canvas.line(6, 25, 9, 22, BUTTON_RED, width=2)

    # Barrel with knurled grip (x=10..18, y=14..22)
    for i in range(8):
        bx = 9 + i
        by = 22 - i
        canvas.set_pixel(bx, by, METAL_MID)
        canvas.set_pixel(bx - 1, by + 1, METAL_DARK)
        canvas.set_pixel(bx + 1, by - 1, METAL_LIGHT)
        # knurl texture
        if i % 2 == 0:
            canvas.set_pixel(bx, by, METAL_DARK)

    # Flared Head (x=17..23, y=9..15)
    head_coords = [
        (17, 13), (18, 12), (19, 11), (20, 10), (21, 9),
        (18, 14), (19, 13), (20, 12), (21, 11), (22, 10),
        (19, 15), (20, 14), (21, 13), (22, 12), (23, 11),
        (20, 16), (21, 15), (22, 14), (23, 13), (24, 12)
    ]
    for hx, hy in head_coords:
        canvas.set_pixel(hx, hy, METAL_LIGHT if (hx + hy) % 2 == 0 else METAL_MID)

    # Front Lens Bezel & Glass (x=22..26, y=6..10)
    canvas.line(22, 11, 26, 7, METAL_LIGHT, width=2)
    canvas.set_pixel(24, 8, LENS_GLOW)
    canvas.set_pixel(25, 7, LENS_SPEC)
    canvas.set_pixel(23, 9, LENS_GLOW)

    # Outlines
    canvas.set_pixel(5, 26, COLOR_BLACK)
    canvas.set_pixel(27, 6, COLOR_BLACK)
    canvas.line(5, 25, 22, 8, COLOR_BLACK, width=1)
    canvas.line(9, 27, 26, 10, COLOR_BLACK, width=1)
    canvas.line(22, 8, 27, 7, COLOR_BLACK, width=1)
    canvas.line(6, 26, 10, 27, COLOR_BLACK, width=1)

    canvas.save(out_path)

def generate_digital_scale(out_path: str):
    canvas = PixelCanvas(48, 32)
    # Scale body (x=6 to x=41, y=14 to y=26)
    BODY_COLOR = (241, 245, 249, 255)
    BODY_SHADE = (148, 163, 184, 255)
    PAN_METAL = (203, 213, 225, 255)
    PAN_HIGH = (248, 250, 252, 255)
    LCD_BG = (14, 116, 144, 255)      # Cyan dark LCD
    LCD_DIGIT = (103, 232, 249, 255)  # Bright cyan LED readout
    BTN_RED = (239, 68, 68, 255)
    BTN_BLUE = (59, 130, 246, 255)

    # Stainless steel weighing platform (pan) at top
    canvas.rect(12, 7, 24, 4, fill=PAN_METAL, outline=COLOR_BLACK)
    canvas.hline(13, 34, 7, PAN_HIGH)
    canvas.rect(21, 11, 6, 3, fill=PAN_METAL, outline=COLOR_BLACK) # Pan stem

    # Lower chassis
    canvas.rect(6, 14, 36, 13, fill=BODY_COLOR, outline=COLOR_BLACK)
    canvas.hline(7, 40, 26, BODY_SHADE)
    canvas.vline(40, 15, 26, BODY_SHADE)

    # LCD screen
    canvas.rect(10, 17, 16, 7, fill=LCD_BG, outline=COLOR_BLACK)
    # Digits "88.8g"
    canvas.draw_bitmap(13, 19, [
        "# # #",
        "# # #",
        "# # #",
    ], {"#": LCD_DIGIT, " ": None})
    canvas.set_pixel(20, 21, LCD_DIGIT) # dot
    canvas.set_pixel(22, 19, LCD_DIGIT) # g
    canvas.set_pixel(22, 21, LCD_DIGIT)

    # Buttons
    canvas.rect(30, 17, 4, 3, fill=BTN_RED, outline=COLOR_BLACK)   # Power/Tare
    canvas.rect(35, 17, 4, 3, fill=BTN_BLUE, outline=COLOR_BLACK)  # Mode/Unit

    # Rubber feet
    canvas.rect(9, 27, 4, 2, fill=COLOR_BLACK)
    canvas.rect(35, 27, 4, 2, fill=COLOR_BLACK)

    canvas.save(out_path)

def generate_stone_cutter(out_path: str):
    canvas = PixelCanvas(48, 40)
    # Machine base
    CAST_IRON = (71, 85, 105, 255)
    CAST_DARK = (30, 41, 59, 255)
    BLADE_SILVER = (226, 232, 240, 255)
    BLADE_DARK = (148, 163, 184, 255)
    SWITCH_RED = (239, 68, 68, 255)
    GUARD_TEAL = (15, 118, 110, 255)
    GUARD_HIGH = (45, 212, 191, 255)

    # Base platform
    canvas.rect(6, 26, 36, 10, fill=CAST_IRON, outline=COLOR_BLACK)
    canvas.hline(7, 40, 26, (100, 116, 139, 255))
    canvas.hline(7, 40, 35, CAST_DARK)

    # Power switch & indicator
    canvas.rect(10, 29, 5, 4, fill=SWITCH_RED, outline=COLOR_BLACK)
    canvas.rect(18, 30, 3, 2, fill=(34, 197, 94, 255), outline=COLOR_BLACK) # Green LED

    # Motor housing on right
    canvas.rect(26, 16, 14, 10, fill=CAST_DARK, outline=COLOR_BLACK)
    canvas.vline(30, 17, 25, CAST_IRON)
    canvas.vline(34, 17, 25, CAST_IRON)

    # Splash guard hood (semi-circular)
    canvas.rect(10, 10, 16, 16, fill=GUARD_TEAL, outline=COLOR_BLACK)
    canvas.hline(12, 23, 10, GUARD_HIGH)
    canvas.vline(10, 12, 23, GUARD_HIGH)

    # Circular diamond saw blade exposed below hood
    canvas.ellipse(18, 18, 7, 7, fill=BLADE_SILVER, outline=COLOR_BLACK)
    canvas.set_pixel(18, 18, COLOR_BLACK) # Central arbor bolt
    # Teeth glints
    canvas.set_pixel(18, 11, BLADE_DARK)
    canvas.set_pixel(25, 18, BLADE_DARK)
    canvas.set_pixel(18, 25, BLADE_DARK)
    canvas.set_pixel(11, 18, BLADE_DARK)

    # Water coolant hose
    canvas.line(8, 14, 12, 18, (56, 189, 248, 255), width=1)

    canvas.save(out_path)

def generate_magnifier(out_path: str):
    canvas = PixelCanvas(32, 32)
    # Brass circular rim, glass lens with reflection, wooden handle
    BRASS_HIGH = (252, 211, 77, 255)
    BRASS_MID = (245, 158, 11, 255)
    BRASS_DARK = (180, 83, 9, 255)
    LENS_BLUE = (224, 242, 254, 255)
    LENS_SHINE = (255, 255, 255, 255)

    # Circular Lens at top-right (center=(19, 12), radius=8)
    canvas.ellipse(19, 12, 8, 8, fill=LENS_BLUE, outline=BRASS_MID)
    # Brass rim thicker outline
    canvas.ellipse(19, 12, 9, 9, fill=None, outline=COLOR_BLACK)

    # High reflection glint streak across lens
    canvas.line(16, 8, 22, 14, LENS_SHINE, width=2)
    canvas.set_pixel(19, 12, (186, 230, 253, 255))

    # Handle connecting to rim at (13, 18) and pointing down-left to (5, 27)
    canvas.line(13, 18, 5, 26, WOOD_DARK, width=3)
    canvas.line(13, 18, 5, 26, WOOD_HIGH, width=1)
    canvas.line(14, 19, 6, 27, COLOR_BLACK, width=1)
    canvas.line(12, 17, 4, 25, COLOR_BLACK, width=1)
    canvas.set_pixel(4, 27, COLOR_BLACK)

    canvas.save(out_path)

def generate_marker_pen(out_path: str):
    canvas = PixelCanvas(24, 24)
    # Complete marker with cap on (angled)
    canvas.line(5, 19, 18, 6, (30, 41, 59, 255), width=3)
    canvas.line(5, 19, 18, 6, (71, 85, 105, 255), width=1)
    # Cap (top right)
    canvas.line(15, 9, 19, 5, (15, 23, 42, 255), width=3)
    # Clip
    canvas.set_pixel(14, 8, (148, 163, 184, 255))
    canvas.set_pixel(13, 9, (148, 163, 184, 255))
    # Outlines
    canvas.line(4, 20, 18, 5, COLOR_BLACK, width=1)
    canvas.line(6, 21, 20, 7, COLOR_BLACK, width=1)
    canvas.save(out_path)

def generate_marker_body(out_path: str):
    canvas = PixelCanvas(24, 24)
    # Marker body without cap, exposing chisel tip
    canvas.line(5, 19, 14, 10, (30, 41, 59, 255), width=3)
    canvas.line(5, 19, 14, 10, (71, 85, 105, 255), width=1)
    # Chisel tip (black felt tip)
    canvas.line(15, 9, 18, 6, COLOR_BLACK, width=2)
    canvas.set_pixel(19, 5, COLOR_BLACK) # Sharp point
    # Outlines
    canvas.line(4, 20, 14, 9, COLOR_BLACK, width=1)
    canvas.line(6, 21, 16, 11, COLOR_BLACK, width=1)
    canvas.save(out_path)

def generate_marker_cap(out_path: str):
    canvas = PixelCanvas(16, 16)
    # Separated cap
    canvas.rect(4, 5, 8, 7, fill=(15, 23, 42, 255), outline=COLOR_BLACK)
    canvas.vline(5, 6, 10, (71, 85, 105, 255))
    # Cap clip
    canvas.vline(12, 6, 10, (148, 163, 184, 255))
    canvas.set_pixel(12, 11, COLOR_BLACK)
    canvas.save(out_path)

def generate_spray_bottle(out_path: str):
    canvas = PixelCanvas(24, 24)
    # Clear blue water bottle with white trigger
    WATER_BLUE = (56, 189, 248, 255)
    WATER_SHINE = (186, 230, 253, 255)
    BOTTLE_PLASTIC = (241, 245, 249, 255)

    # Bottle body (x=7 to x=16, y=10 to y=21)
    canvas.rect(7, 10, 10, 12, fill=WATER_BLUE, outline=COLOR_BLACK)
    canvas.hline(8, 15, 11, WATER_SHINE) # water meniscus
    canvas.vline(8, 12, 20, WATER_SHINE)

    # Bottle neck
    canvas.rect(10, 7, 4, 3, fill=BOTTLE_PLASTIC, outline=COLOR_BLACK)

    # Spray trigger head (x=6 to x=15, y=3 to y=6)
    canvas.rect(8, 3, 7, 4, fill=BOTTLE_PLASTIC, outline=COLOR_BLACK)
    canvas.set_pixel(6, 4, COLOR_BLACK) # Nozzle
    canvas.line(8, 6, 7, 9, COLOR_BLACK, width=1) # Trigger lever

    canvas.save(out_path)

def generate_hand_fan(out_path: str):
    canvas = PixelCanvas(32, 32)
    # Heart-shaped woven bamboo leaf fan
    STRAW_LIGHT = (254, 240, 138, 255)
    STRAW_MID = (234, 179, 8, 255)
    STRAW_DARK = (161, 98, 7, 255)

    # Fan leaf (y=4 to y=19, x=7 to x=24)
    canvas.ellipse(16, 12, 9, 8, fill=STRAW_MID, outline=COLOR_BLACK)
    canvas.ellipse(16, 11, 7, 6, fill=STRAW_LIGHT)
    # Woven pattern ribs
    canvas.line(16, 5, 16, 19, STRAW_DARK, width=1)
    canvas.line(10, 9, 22, 15, STRAW_DARK, width=1)
    canvas.line(10, 15, 22, 9, STRAW_DARK, width=1)

    # Handle extending downwards
    canvas.line(16, 19, 16, 28, WOOD_DARK, width=2)
    canvas.line(15, 19, 15, 28, COLOR_BLACK, width=1)
    canvas.line(17, 19, 17, 28, COLOR_BLACK, width=1)
    canvas.hline(15, 17, 28, COLOR_BLACK)

    canvas.save(out_path)

def generate_work_glove(out_path: str):
    canvas = PixelCanvas(28, 28)
    GLOVE_CANVAS = (248, 250, 252, 255)
    GLOVE_RUBBER = (37, 99, 235, 255) # Blue rubber grip
    GLOVE_RIB = (239, 68, 68, 255)    # Red cuff trim

    # Hand palm (x=8 to x=20, y=8 to y=19)
    canvas.rect(8, 8, 13, 12, fill=GLOVE_RUBBER, outline=COLOR_BLACK)

    # 4 Fingers
    for f in range(4):
        fx = 8 + f * 3
        canvas.rect(fx, 3, 3, 6, fill=GLOVE_RUBBER, outline=COLOR_BLACK)
    # Thumb
    canvas.rect(5, 10, 4, 5, fill=GLOVE_RUBBER, outline=COLOR_BLACK)

    # Canvas Cuff (y=20 to y=25)
    canvas.rect(8, 20, 13, 5, fill=GLOVE_CANVAS, outline=COLOR_BLACK)
    canvas.hline(8, 20, 24, GLOVE_RIB)

    canvas.save(out_path)

def generate_jade_tray(out_path: str):
    canvas = PixelCanvas(48, 28)
    # Mahogany wood tray with plush red velvet lining
    TRAY_WOOD = (120, 53, 15, 255)
    TRAY_WOOD_DARK = (69, 26, 3, 255)
    VELVET_RED = (220, 38, 38, 255)
    VELVET_DARK = (153, 27, 27, 255)

    # Outer tray frame (x=4 to x=43, y=8 to y=22)
    canvas.rect(4, 8, 40, 15, fill=TRAY_WOOD, outline=COLOR_BLACK)
    canvas.hline(5, 42, 8, WOOD_HIGH)
    canvas.hline(5, 42, 22, TRAY_WOOD_DARK)

    # Inner recessed velvet cushion (x=7 to x=40, y=10 to y=19)
    canvas.rect(7, 10, 34, 10, fill=VELVET_RED, outline=TRAY_WOOD_DARK)
    canvas.hline(8, 39, 10, VELVET_DARK) # Inner rim shadow
    canvas.vline(7, 10, 19, VELVET_DARK)

    # Corner gold brackets
    canvas.set_pixel(5, 9, (252, 211, 77, 255))
    canvas.set_pixel(42, 9, (252, 211, 77, 255))
    canvas.set_pixel(5, 21, (252, 211, 77, 255))
    canvas.set_pixel(42, 21, (252, 211, 77, 255))

    canvas.save(out_path)

def generate_payment_sign(out_path: str):
    canvas = PixelCanvas(32, 32)
    # Acrylic L-stand with WeChat green and Alipay blue QR
    canvas.rect(7, 5, 18, 22, fill=(248, 250, 252, 255), outline=COLOR_BLACK)
    # WeChat green pay header
    canvas.rect(8, 6, 7, 4, fill=(34, 197, 94, 255))
    # Alipay blue pay header
    canvas.rect(17, 6, 7, 4, fill=(59, 130, 246, 255))

    # QR Code matrix pattern
    canvas.rect(9, 12, 14, 12, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255))
    # Corner alignment squares
    canvas.rect(10, 13, 3, 3, fill=COLOR_BLACK)
    canvas.rect(19, 13, 3, 3, fill=COLOR_BLACK)
    canvas.rect(10, 20, 3, 3, fill=COLOR_BLACK)
    canvas.set_pixel(15, 15, COLOR_BLACK)
    canvas.set_pixel(16, 17, COLOR_BLACK)
    canvas.set_pixel(14, 19, COLOR_BLACK)

    # Stand base feet
    canvas.rect(5, 26, 22, 2, fill=(148, 163, 184, 255), outline=COLOR_BLACK)

    canvas.save(out_path)

def generate_apron_standalone(out_path: str):
    canvas = PixelCanvas(48, 48)
    APRON_MAIN = (30, 41, 59, 255)
    APRON_HIGH = (51, 65, 85, 255)
    APRON_TRIM = (226, 232, 240, 255)
    APRON_OUTLINE = (15, 23, 42, 255)

    # Bib
    canvas.rect(17, 10, 14, 9, fill=APRON_MAIN, outline=APRON_OUTLINE)
    canvas.hline(18, 29, 10, APRON_TRIM)
    # Neck strap
    canvas.line(18, 10, 24, 4, APRON_TRIM, width=1)
    canvas.line(29, 10, 24, 4, APRON_TRIM, width=1)

    # Skirt
    canvas.rect(11, 19, 26, 20, fill=APRON_MAIN, outline=APRON_OUTLINE)
    # Pocket
    canvas.rect(19, 24, 10, 8, fill=APRON_HIGH, outline=APRON_TRIM)

    # Waist tie strings hanging down
    canvas.line(11, 20, 7, 28, APRON_TRIM, width=1)
    canvas.line(36, 20, 40, 28, APRON_TRIM, width=1)

    canvas.save(out_path)

def generate_all_props(props_dir: str):
    generate_flashlight(os.path.join(props_dir, "prop_flashlight.png"))
    generate_digital_scale(os.path.join(props_dir, "prop_digital_scale.png"))
    generate_stone_cutter(os.path.join(props_dir, "prop_stone_cutter.png"))
    generate_magnifier(os.path.join(props_dir, "prop_magnifier.png"))
    generate_marker_pen(os.path.join(props_dir, "prop_marker_pen.png"))
    generate_marker_body(os.path.join(props_dir, "prop_marker_body.png"))
    generate_marker_cap(os.path.join(props_dir, "prop_marker_cap.png"))
    generate_spray_bottle(os.path.join(props_dir, "prop_spray_bottle.png"))
    generate_hand_fan(os.path.join(props_dir, "prop_hand_fan.png"))
    generate_work_glove(os.path.join(props_dir, "prop_work_glove.png"))
    generate_jade_tray(os.path.join(props_dir, "prop_jade_tray.png"))
    generate_payment_sign(os.path.join(props_dir, "prop_payment_sign.png"))
    generate_apron_standalone(os.path.join(props_dir, "prop_apron.png"))
    print("Props generated successfully!")
