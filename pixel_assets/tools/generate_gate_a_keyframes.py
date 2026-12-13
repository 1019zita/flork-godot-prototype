"""
generate_gate_a_keyframes.py - Generates Gate A: 10 Keyframes for Stone Cutting Animation.
Follows SPACE_CONTRACT.md coordinates and authentic frame-by-frame pixel drawing.
"""

import os
from PIL import Image, ImageDraw, ImageFont

# Canvas dimensions
CANVAS_W = 240
CANVAS_H = 140

# Colors
COLOR_BLACK = (24, 24, 27, 255)
COLOR_WHITE = (255, 255, 255, 255)
COLOR_LIGHT_GRAY = (226, 232, 240, 255)
COLOR_MID_GRAY = (113, 113, 122, 255)
COLOR_DARK_GRAY = (63, 63, 70, 255)
TONGUE_PINK = (251, 113, 133, 255)
TONGUE_DARK = (225, 29, 72, 255)
JADE_GREEN = (22, 163, 74, 255)
JADE_HIGH = (74, 222, 128, 255)
JADE_SPEC = (240, 253, 244, 255)
SHADOW_DEEP = (15, 23, 42, 180)

# Paths
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASSETS_DIR = BASE_DIR
ANIM_DIR = os.path.join(BASE_DIR, "animations", "stone_cutting")
KEYFRAMES_DIR = os.path.join(ANIM_DIR, "keyframes")
PREVIEWS_DIR = os.path.join(ANIM_DIR, "previews")

# Preload static reusable scenery
IMG_TABLE_WOOD = Image.open(os.path.join(ASSETS_DIR, "scene", "scene_table_wood.png")).convert("RGBA")
IMG_RUNNER = Image.open(os.path.join(ASSETS_DIR, "scene", "scene_table_cloth_runner.png")).convert("RGBA")
IMG_STOOL = Image.open(os.path.join(ASSETS_DIR, "props", "prop_small_stool.png")).convert("RGBA")
IMG_SIGN = Image.open(os.path.join(ASSETS_DIR, "signs", "sign_browse_freely.png")).convert("RGBA")
IMG_CUTTER = Image.open(os.path.join(ASSETS_DIR, "props", "prop_stone_cutter.png")).convert("RGBA")
IMG_RAW_STONE = Image.open(os.path.join(ASSETS_DIR, "gems", "gem_raw_stone_gray.png")).convert("RGBA")
IMG_OPEN_STONE = Image.open(os.path.join(ASSETS_DIR, "gems", "gem_raw_stone_open_green.png")).convert("RGBA")
IMG_FLASHLIGHT = Image.open(os.path.join(ASSETS_DIR, "props", "prop_flashlight.png")).convert("RGBA")
IMG_JADE_GEM = Image.open(os.path.join(ASSETS_DIR, "gems", "gem_jade_imperial_green.png")).convert("RGBA")

# ---------------- Helper: Background & Scenery ----------------

def draw_scenery(canvas: Image, table_drop=0):
    """
    Renders background scenery: stool, table, tablecloth runner, and left signboard.
    """
    # 1. Stool (behind table on the right)
    canvas.alpha_composite(IMG_STOOL, (180, 47))

    # 2. Table and Runner at (76, 44 + table_drop)
    tbl_x, tbl_y = 76, 44 + table_drop
    canvas.alpha_composite(IMG_TABLE_WOOD, (tbl_x, tbl_y))
    canvas.alpha_composite(IMG_RUNNER, (tbl_x, tbl_y))

    # 3. Signboard on open ground to the left (feet at Y=114)
    canvas.alpha_composite(IMG_SIGN, (20, 71))

def draw_noodle_fingers(draw: ImageDraw.Draw, hx: int, hy: int, direction="down-right"):
    if direction == "down-right":
        draw.point([(hx+1, hy), (hx+2, hy+1), (hx+1, hy+2)], fill=COLOR_BLACK)
    elif direction == "down-left":
        draw.point([(hx-1, hy), (hx-2, hy+1), (hx-1, hy+2)], fill=COLOR_BLACK)
    elif direction == "forward":
        draw.point([(hx+1, hy-1), (hx+2, hy), (hx+1, hy+1)], fill=COLOR_BLACK)
    elif direction == "up":
        draw.point([(hx-1, hy-1), (hx, hy-2), (hx+1, hy-1)], fill=COLOR_BLACK)
    elif direction == "hold-cup":
        draw.point([(hx-1, hy-1), (hx-2, hy), (hx-1, hy+1)], fill=COLOR_BLACK)

# ---------------- Frame Drawing Functions ----------------

def render_F01_idle(out_path: str):
    """F01: Flork stands behind table in neutral idle, looking down-right at desk."""
    im = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    # Scenery
    draw_scenery(im)

    # Flork Body behind table (hx=128, hy=22)
    # Head dome & 3/4 snout
    hx, hy = 128, 22
    # Body polygon
    poly = [
        (hx - 12, hy + 40), (hx - 12, hy + 24), (hx - 9, hy + 12), (hx - 4, hy + 3),
        (hx + 4, hy), (hx + 12, hy), (hx + 17, hy + 4),
        (hx + 21, hy + 8), (hx + 21, hy + 13), # Snout overhang
        (hx + 16, hy + 14),                     # Chin step-in
        (hx + 16, hy + 20), (hx + 18, hy + 40)
    ]
    draw.polygon(poly, fill=COLOR_WHITE)
    draw.line(poly + [(hx - 12, hy + 40)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 16, hy + 13), (hx + 21, hy + 13)], fill=COLOR_BLACK, width=1) # under snout

    # Eyes: looking down at desk
    draw.rectangle([hx + 3, hy + 7, hx + 4, hy + 9], fill=COLOR_BLACK)   # rear eye
    draw.rectangle([hx + 15, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK) # front eye
    # Mouth: flat line
    draw.line([(hx - 1, hy + 14), (hx + 16, hy + 14)], fill=COLOR_BLACK, width=1)

    # Re-composite table to enforce table-layer occlusion over Flork's lower body
    im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
    im.alpha_composite(IMG_RUNNER, (76, 44))

    # Flork Idle Arms resting over table edge
    # Left arm (rear): from shoulder (hx-10, hy+22) -> (hx-15, hy+33) -> (hx-8, hy+38)
    draw.line([(hx - 10, hy + 22), (hx - 15, hy + 33)], fill=COLOR_BLACK, width=2)
    draw.line([(hx - 15, hy + 33), (hx - 8, hy + 38)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, hx - 8, hy + 38, "down-right")

    # Right arm (front): from chest (hx+16, hy+24) -> (hx+22, hy+33) -> (hx+17, hy+39)
    draw.line([(hx + 16, hy + 24), (hx + 22, hy + 33)], fill=COLOR_BLACK, width=2)
    draw.line([(hx + 22, hy + 33), (hx + 17, hy + 39)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, hx + 17, hy + 39, "down-left")

    # Tabletop Props:
    # Raw stone waiting on table at (152, 56)
    im.alpha_composite(IMG_RAW_STONE, (152, 56))
    # Small jade pebble at (168, 60)
    im.alpha_composite(IMG_JADE_GEM, (168, 60))
    # Flashlight resting at (136, 62)
    im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    im.save(out_path)

def render_F05_reach_stash(out_path: str):
    """F05: Flork leans back-down, reaching behind into stash, sinking under anticipated weight."""
    im = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw_scenery(im)

    # Flork leans back-left, body compressed/sunk 3px (hx=123, hy=26)
    hx, hy = 123, 26
    # Body angled backwards
    poly = [
        (hx - 16, hy + 38), (hx - 15, hy + 22), (hx - 11, hy + 10), (hx - 5, hy + 2),
        (hx + 3, hy), (hx + 11, hy + 1), (hx + 16, hy + 5),
        (hx + 19, hy + 10), (hx + 19, hy + 14), # snout
        (hx + 14, hy + 15),                     # chin
        (hx + 15, hy + 22), (hx + 17, hy + 38)
    ]
    draw.polygon(poly, fill=COLOR_WHITE)
    draw.line(poly + [(hx - 16, hy + 38)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 14, hy + 14), (hx + 19, hy + 14)], fill=COLOR_BLACK, width=1)

    # Eyes looking down-left towards stash
    draw.rectangle([hx + 1, hy + 8, hx + 2, hy + 10], fill=COLOR_BLACK)
    draw.rectangle([hx + 12, hy + 8, hx + 13, hy + 10], fill=COLOR_BLACK)
    # Tense mouth line
    draw.line([(hx - 2, hy + 15), (hx + 14, hy + 15)], fill=COLOR_BLACK, width=1)

    # Left arm (rear) reaching far back-down into stash area behind back
    draw.line([(hx - 12, hy + 20), (hx - 20, hy + 32)], fill=COLOR_BLACK, width=2)
    draw.line([(hx - 20, hy + 32), (hx - 12, hy + 46)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, hx - 12, hy + 46, "down-right")

    # Table occludes Flork lower body
    im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
    im.alpha_composite(IMG_RUNNER, (76, 44))

    # Right arm (front) reaching down-back towards machine front handle
    draw.line([(hx + 14, hy + 22), (hx + 10, hy + 34)], fill=COLOR_BLACK, width=2)
    draw.line([(hx + 10, hy + 34), (hx + 2, hy + 44)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, hx + 2, hy + 44, "down-left")

    # Tabletop Props:
    im.alpha_composite(IMG_RAW_STONE, (152, 56))
    im.alpha_composite(IMG_JADE_GEM, (168, 60))
    im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    im.save(out_path)

def render_F08_lift_machine(out_path: str):
    """F08: Flork heaves machine up, carrying it at chest height with strain."""
    im = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw_scenery(im)

    # Flork arched back slightly under heavy load (hx=129, hy=20)
    hx, hy = 129, 20
    poly = [
        (hx - 11, hy + 42), (hx - 10, hy + 24), (hx - 6, hy + 12), (hx - 2, hy + 3),
        (hx + 6, hy), (hx + 14, hy), (hx + 18, hy + 4),
        (hx + 21, hy + 9), (hx + 21, hy + 14), # snout
        (hx + 16, hy + 15),
        (hx + 17, hy + 22), (hx + 19, hy + 42)
    ]
    draw.polygon(poly, fill=COLOR_WHITE)
    draw.line(poly + [(hx - 11, hy + 42)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

    # Eyes: strained/wide looking down at machine
    draw.rectangle([hx + 4, hy + 7, hx + 5, hy + 9], fill=COLOR_BLACK)
    draw.rectangle([hx + 16, hy + 7, hx + 17, hy + 9], fill=COLOR_BLACK)
    # Strained wavy mouth
    draw.line([(hx, hy + 15), (hx + 16, hy + 15)], fill=COLOR_BLACK, width=1)

    # Cutting Machine held at chest level (X=116, Y=36)
    im.alpha_composite(IMG_CUTTER, (116, 36))

    # Flork's hands clutching the machine:
    # Left arm (rear) grasping motor/rear handle (122, 48)
    draw.line([(hx - 9, hy + 22), (hx - 15, hy + 30)], fill=COLOR_BLACK, width=2)
    draw.line([(hx - 15, hy + 30), (122, 48)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 122, 48, "down-right")

    # Right arm (front) cupping machine bottom front base (144, 60)
    draw.line([(hx + 17, hy + 22), (hx + 24, hy + 36)], fill=COLOR_BLACK, width=2)
    draw.line([(hx + 24, hy + 36), (144, 58)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 144, 58, "hold-cup")

    # Table occludes lower body & lower edge of carried machine
    im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
    im.alpha_composite(IMG_RUNNER, (76, 44))

    # Tabletop Props:
    im.alpha_composite(IMG_RAW_STONE, (152, 56))
    im.alpha_composite(IMG_JADE_GEM, (168, 60))
    im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    im.save(out_path)

def render_F11_carry_forward(out_path: str):
    """F11: Flork leans forward over table, machine held out just above table surface."""
    im = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw_scenery(im)

    # Flork leans forward over table (hx=135, hy=24)
    hx, hy = 135, 24
    poly = [
        (hx - 14, hy + 38), (hx - 12, hy + 22), (hx - 8, hy + 11), (hx - 3, hy + 3),
        (hx + 5, hy), (hx + 13, hy + 1), (hx + 18, hy + 5),
        (hx + 21, hy + 9), (hx + 21, hy + 14),
        (hx + 16, hy + 15),
        (hx + 17, hy + 22), (hx + 18, hy + 38)
    ]
    draw.polygon(poly, fill=COLOR_WHITE)
    draw.line(poly + [(hx - 14, hy + 38)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

    draw.rectangle([hx + 4, hy + 7, hx + 5, hy + 9], fill=COLOR_BLACK)
    draw.rectangle([hx + 16, hy + 7, hx + 17, hy + 9], fill=COLOR_BLACK)
    draw.line([(hx + 1, hy + 15), (hx + 16, hy + 15)], fill=COLOR_BLACK, width=1)

    # Table occludes Flork lower body
    im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
    im.alpha_composite(IMG_RUNNER, (76, 44))

    # Machine carried forward over tabletop at (114, 43) - 3 px above table surface!
    im.alpha_composite(IMG_CUTTER, (114, 43))

    # Hands holding machine:
    draw.line([(hx - 11, hy + 22), (118, 52)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 118, 52, "down-right")
    draw.line([(hx + 17, hy + 24), (145, 62)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 145, 62, "hold-cup")

    # Tabletop Props:
    im.alpha_composite(IMG_RAW_STONE, (152, 56))
    im.alpha_composite(IMG_JADE_GEM, (168, 60))
    im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    im.save(out_path)

def render_F13_impact_drop(out_path: str):
    """F13: Impact frame! Machine hits table, table depresses 1px, cloth ripples, small pebble hops!"""
    im = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    # Table physically depressed by 1px (table_drop = 1)
    draw_scenery(im, table_drop=1)

    # Flork shoulders jolted down 1px on impact (hx=135, hy=25)
    hx, hy = 135, 25
    poly = [
        (hx - 14, hy + 38), (hx - 12, hy + 22), (hx - 8, hy + 11), (hx - 3, hy + 3),
        (hx + 5, hy), (hx + 13, hy + 1), (hx + 18, hy + 5),
        (hx + 21, hy + 9), (hx + 21, hy + 14),
        (hx + 16, hy + 15),
        (hx + 17, hy + 22), (hx + 18, hy + 38)
    ]
    draw.polygon(poly, fill=COLOR_WHITE)
    draw.line(poly + [(hx - 14, hy + 38)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

    # Startled wide eyes
    draw.rectangle([hx + 3, hy + 6, hx + 5, hy + 9], fill=COLOR_BLACK)
    draw.rectangle([hx + 15, hy + 6, hx + 17, hy + 9], fill=COLOR_BLACK)
    draw.line([(hx + 1, hy + 15), (hx + 16, hy + 15)], fill=COLOR_BLACK, width=1)

    # Re-composite depressed table
    im.alpha_composite(IMG_TABLE_WOOD, (76, 45))
    im.alpha_composite(IMG_RUNNER, (76, 45))

    # Machine firmly impacts tabletop at (114, 47) - exactly resting on table Y=77!
    im.alpha_composite(IMG_CUTTER, (114, 47))

    # Impact shock dust / lines at base of machine
    draw.line([(114, 76), (111, 74)], fill=(148, 163, 184, 255), width=1)
    draw.line([(148, 76), (152, 74)], fill=(148, 163, 184, 255), width=1)

    # Hands absorbing shock:
    draw.line([(hx - 11, hy + 22), (118, 55)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 118, 55, "down-right")
    draw.line([(hx + 17, hy + 24), (146, 65)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 146, 65, "hold-cup")

    # Tabletop Props responding to shock:
    # Raw stone jolted slightly
    im.alpha_composite(IMG_RAW_STONE, (152, 56))
    # Small jade pebble bounces up 2px to Y=58!
    im.alpha_composite(IMG_JADE_GEM, (168, 58))
    # Bounce motion line under pebble
    draw.line([(176, 64), (176, 66)], fill=(148, 163, 184, 255), width=1)

    im.alpha_composite(IMG_FLASHLIGHT, (136, 63))

    im.save(out_path)

def render_F18_align_stone(out_path: str):
    """F18: Flork positions raw stone directly against cutter blade; hands firmly set."""
    im = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw_scenery(im, table_drop=0)

    # Flork leaning intently forward (hx=134, hy=23)
    hx, hy = 134, 23
    poly = [
        (hx - 13, hy + 39), (hx - 11, hy + 23), (hx - 7, hy + 12), (hx - 2, hy + 3),
        (hx + 6, hy), (hx + 14, hy + 1), (hx + 18, hy + 5),
        (hx + 21, hy + 9), (hx + 21, hy + 14),
        (hx + 16, hy + 15),
        (hx + 17, hy + 22), (hx + 18, hy + 39)
    ]
    draw.polygon(poly, fill=COLOR_WHITE)
    draw.line(poly + [(hx - 13, hy + 39)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

    # Eyes focused down-left on the blade-stone junction
    draw.rectangle([hx + 2, hy + 7, hx + 3, hy + 9], fill=COLOR_BLACK)
    draw.rectangle([hx + 14, hy + 7, hx + 15, hy + 9], fill=COLOR_BLACK)
    draw.line([(hx, hy + 15), (hx + 15, hy + 15)], fill=COLOR_BLACK, width=1)

    # Re-composite table
    im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
    im.alpha_composite(IMG_RUNNER, (76, 44))

    # Cutting Machine firmly on table at (114, 46)
    im.alpha_composite(IMG_CUTTER, (114, 46))

    # Raw Stone moved and positioned right against blade slot (X=120, Y=52)!
    im.alpha_composite(IMG_RAW_STONE, (120, 52))

    # Left arm reaching to red power switch on machine front (124, 72)
    draw.line([(hx - 11, hy + 22), (124, 66)], fill=COLOR_BLACK, width=2)
    draw.line([(124, 66), (124, 72)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 124, 72, "down")

    # Right arm pressing stone firmly against blade guide fence (144, 60)
    draw.line([(hx + 17, hy + 23), (144, 52)], fill=COLOR_BLACK, width=2)
    draw.line([(144, 52), (144, 60)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 144, 60, "hold-cup")

    # Other props settled
    im.alpha_composite(IMG_JADE_GEM, (168, 60))
    im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    im.save(out_path)

def draw_flork_concentrate_face(draw: ImageDraw.ImageDraw, hx: int, hy: int):
    """
    Flork 认真专注神态：下意识舔左上唇
    - 左眼（后眼）：眯成一条锐利的水平平线 (hx+1..hx+5, hy+8)
    - 右眼（前眼）：圆点大眼紧盯切石点 (hx+14..hx+16, hy+7..hy+9)
    - 嘴部：黑色嘴线 (hx+2..hx+15, hy+15)
    - 舌头：出现在左边嘴角，向斜左上方（约10点半方向）伸展舔舐左上唇
      * 舌尖与轮廓清晰，黑线包边保持简笔画/精致像素风格
      * 舌身粉色填充，微带暗粉色中褶立体阴影
    """
    # Rear eye (left): Squinted shut into a sharp horizontal slit!
    draw.line([(hx + 1, hy + 8), (hx + 5, hy + 8)], fill=COLOR_BLACK, width=1)
    # Front eye (right): Wide, bead-like, intense focus on cutting point
    draw.rectangle([hx + 14, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK)

    # Mouth line from left corner (hx+2) to right (hx+15)
    draw.line([(hx + 2, hy + 15), (hx + 15, hy + 15)], fill=COLOR_BLACK, width=1)

    # Tongue outline (licking diagonally up-left over the upper-left lip)
    draw.point([(hx - 1, hy + 11), (hx, hy + 11)], fill=COLOR_BLACK)                  # top tip outline
    draw.point([(hx - 2, hy + 12), (hx - 2, hy + 13)], fill=COLOR_BLACK)              # outer-left curve
    draw.point([(hx - 1, hy + 14)], fill=COLOR_BLACK)                                 # bottom-left transition
    draw.point([(hx + 1, hy + 12), (hx + 2, hy + 13), (hx + 2, hy + 14)], fill=COLOR_BLACK) # inner-right curve

    # Tongue pink fill
    draw.point([(hx - 1, hy + 12), (hx, hy + 12)], fill=TONGUE_PINK)                  # tip pink
    draw.point([(hx - 1, hy + 13), (hx + 1, hy + 13)], fill=TONGUE_PINK)              # mid pink
    draw.point([(hx, hy + 13)], fill=TONGUE_DARK)                                     # tongue crease / center fold
    draw.point([(hx, hy + 14), (hx + 1, hy + 14)], fill=TONGUE_PINK)                  # base on lip

    # Mouth line under tongue base (closing bottom corner)
    draw.point([(hx, hy + 15), (hx + 1, hy + 15)], fill=COLOR_BLACK)

def render_F21_concentrate_tongue(out_path: str):
    """F21: Concentration face! One eye squinted, tongue licking upper-left lip, ready to cut."""
    im = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw_scenery(im, table_drop=0)

    # Flork concentrated stance (hx=134, hy=23)
    hx, hy = 134, 23
    poly = [
        (hx - 13, hy + 39), (hx - 11, hy + 23), (hx - 7, hy + 12), (hx - 2, hy + 3),
        (hx + 6, hy), (hx + 14, hy + 1), (hx + 18, hy + 5),
        (hx + 21, hy + 9), (hx + 21, hy + 14),
        (hx + 16, hy + 15),
        (hx + 17, hy + 22), (hx + 18, hy + 39)
    ]
    draw.polygon(poly, fill=COLOR_WHITE)
    draw.line(poly + [(hx - 13, hy + 39)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

    # Iconic Flork Concentration Face (licking upper-left lip)
    draw_flork_concentrate_face(draw, hx, hy)

    # Table
    im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
    im.alpha_composite(IMG_RUNNER, (76, 44))

    # Machine on table
    im.alpha_composite(IMG_CUTTER, (114, 46))
    im.alpha_composite(IMG_RAW_STONE, (120, 52))

    # Hands: Left hand flicks switch, Right hand locks stone
    draw.line([(hx - 11, hy + 22), (123, 72)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 123, 72, "down")
    draw.line([(hx + 17, hy + 23), (144, 60)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 144, 60, "hold-cup")

    im.alpha_composite(IMG_JADE_GEM, (168, 60))
    im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    im.save(out_path)

def render_F26_cutting_debris(out_path: str):
    """F26: Cutting in full swing! Blade spinning, stone pushed in, stone dust & sparks flying, licking lip!"""
    im = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw_scenery(im, table_drop=0)

    # Flork tensed body, pressing down (hx=134, hy=24)
    hx, hy = 134, 24
    poly = [
        (hx - 13, hy + 39), (hx - 11, hy + 23), (hx - 7, hy + 12), (hx - 2, hy + 3),
        (hx + 6, hy), (hx + 14, hy + 1), (hx + 18, hy + 5),
        (hx + 21, hy + 9), (hx + 21, hy + 14),
        (hx + 16, hy + 15),
        (hx + 17, hy + 22), (hx + 18, hy + 39)
    ]
    draw.polygon(poly, fill=COLOR_WHITE)
    draw.line(poly + [(hx - 13, hy + 39)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

    # Concentration face (licking upper-left lip, follows head shift)
    draw_flork_concentrate_face(draw, hx, hy)

    # Table
    im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
    im.alpha_composite(IMG_RUNNER, (76, 44))

    # Machine vibrating slightly (+1px X shift illusion)
    im.alpha_composite(IMG_CUTTER, (114, 46))

    # Blade rotation motion lines / circular blur
    draw.arc([124, 57, 134, 67], start=45, end=270, fill=(241, 245, 249, 255), width=1)

    # Stone pushed deep into cutter slot (X=118, Y=52)
    im.alpha_composite(IMG_RAW_STONE, (118, 52))

    # Hands pressing
    draw.line([(hx - 11, hy + 22), (124, 56)], fill=COLOR_BLACK, width=2) # Left hand pressing guard
    draw_noodle_fingers(draw, 124, 56, "down")
    draw.line([(hx + 17, hy + 23), (142, 60)], fill=COLOR_BLACK, width=2) # Right hand pushing stone
    draw_noodle_fingers(draw, 142, 60, "hold-cup")

    # Debris FX Layer: Arc of flying stone dust, sparks, and green flecks!
    debris_pts = [
        # (x, y, color)
        (127, 60, (255, 255, 255, 255)),
        (126, 58, (226, 232, 240, 255)),
        (124, 56, (148, 163, 184, 255)),
        (122, 54, (203, 213, 225, 255)),
        (120, 52, (100, 116, 139, 255)),
        (129, 58, (245, 158, 11, 255)),  # tiny friction spark
        (125, 63, JADE_HIGH),             # emerald reveal speck!
        (123, 65, JADE_GREEN),
        (128, 62, (255, 255, 255, 255)),
        (131, 61, (226, 232, 240, 255)),
    ]
    for dx, dy, col in debris_pts:
        im.putpixel((dx, dy), col)

    # Props on table
    im.alpha_composite(IMG_JADE_GEM, (168, 60))
    im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    im.save(out_path)

def render_F33_stone_extracted(out_path: str):
    """F33: Stone cut cleanly in half! Flork lifts cut stone out from blade slot."""
    im = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw_scenery(im, table_drop=0)

    # Flork body straightening up, looking at separated stone (hx=132, hy=22)
    hx, hy = 132, 22
    poly = [
        (hx - 12, hy + 40), (hx - 11, hy + 24), (hx - 7, hy + 12), (hx - 3, hy + 3),
        (hx + 5, hy), (hx + 13, hy + 1), (hx + 17, hy + 5),
        (hx + 21, hy + 9), (hx + 21, hy + 14),
        (hx + 16, hy + 15),
        (hx + 17, hy + 22), (hx + 18, hy + 40)
    ]
    draw.polygon(poly, fill=COLOR_WHITE)
    draw.line(poly + [(hx - 12, hy + 40)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

    # Eyes: looking down at the cut seam in hands
    draw.rectangle([hx + 3, hy + 8, hx + 4, hy + 10], fill=COLOR_BLACK)
    draw.rectangle([hx + 15, hy + 8, hx + 16, hy + 10], fill=COLOR_BLACK)
    # Neutral/curious mouth
    draw.line([(hx - 1, hy + 15), (hx + 16, hy + 15)], fill=COLOR_BLACK, width=1)

    # Table
    im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
    im.alpha_composite(IMG_RUNNER, (76, 44))

    # Cutter machine stopped on table
    im.alpha_composite(IMG_CUTTER, (114, 46))

    # Waste cutoff half stone left at machine slot (small grey chunk)
    draw.polygon([(118, 62), (122, 60), (124, 65), (119, 66)], fill=(113, 113, 122, 255), outline=COLOR_BLACK)

    # Main cut stone lifted up to (126, 46), starting to turn cut green face towards camera!
    im.alpha_composite(IMG_OPEN_STONE, (126, 46))

    # Hands lifting stone:
    # Left hand under bottom of stone (132, 64)
    draw.line([(hx - 10, hy + 22), (128, 54)], fill=COLOR_BLACK, width=2)
    draw.line([(128, 54), (132, 64)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 132, 64, "up")

    # Right hand grasping right side of stone (150, 56)
    draw.line([(hx + 17, hy + 23), (150, 48)], fill=COLOR_BLACK, width=2)
    draw.line([(150, 48), (150, 56)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 150, 56, "hold-cup")

    # Props
    im.alpha_composite(IMG_JADE_GEM, (168, 60))
    im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    im.save(out_path)

def render_F38_reveal_triumph(out_path: str):
    """F38: Triumph presentation! Flork holds stone high at chest, cut green face shining brilliantly!"""
    im = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw_scenery(im, table_drop=0)

    # Flork standing proud and upright, chest puffed (hx=130, hy=19)
    hx, hy = 130, 19
    poly = [
        (hx - 12, hy + 43), (hx - 11, hy + 24), (hx - 7, hy + 12), (hx - 3, hy + 3),
        (hx + 5, hy), (hx + 13, hy + 1), (hx + 17, hy + 5),
        (hx + 21, hy + 9), (hx + 21, hy + 14),
        (hx + 16, hy + 15),
        (hx + 17, hy + 22), (hx + 19, hy + 43)
    ]
    draw.polygon(poly, fill=COLOR_WHITE)
    draw.line(poly + [(hx - 12, hy + 43)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

    # Happy smug squint eyes (^ ^)
    draw.line([(hx + 2, hy + 7), (hx + 4, hy + 5)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 4, hy + 5), (hx + 6, hy + 7)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 14, hy + 7), (hx + 16, hy + 5)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 16, hy + 5), (hx + 18, hy + 7)], fill=COLOR_BLACK, width=1)

    # Wide proud smile!
    draw.line([(hx, hy + 14), (hx + 5, hy + 16)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 5, hy + 16), (hx + 12, hy + 16)], fill=COLOR_BLACK, width=1)
    draw.line([(hx + 12, hy + 16), (hx + 16, hy + 13)], fill=COLOR_BLACK, width=1)

    # Table
    im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
    im.alpha_composite(IMG_RUNNER, (76, 44))

    # Cutter stopped on table
    im.alpha_composite(IMG_CUTTER, (114, 46))
    # Cutoff half left on table
    draw.polygon([(118, 62), (122, 60), (124, 65), (119, 66)], fill=(113, 113, 122, 255), outline=COLOR_BLACK)

    # Stone held proudly high at chest level (X=130, Y=34)!
    im.alpha_composite(IMG_OPEN_STONE, (130, 34))

    # Both hands firmly holding stone:
    # Left hand under bottom-left corner (134, 52)
    draw.line([(hx - 9, hy + 22), (128, 42)], fill=COLOR_BLACK, width=2)
    draw.line([(128, 42), (134, 52)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 134, 52, "up")

    # Right hand cupping bottom-right corner (154, 50)
    draw.line([(hx + 17, hy + 23), (156, 38)], fill=COLOR_BLACK, width=2)
    draw.line([(156, 38), (154, 50)], fill=COLOR_BLACK, width=2)
    draw_noodle_fingers(draw, 154, 50, "hold-cup")

    # Shine FX Layer: Brilliant 4-point radiant emerald sparkle on the jade window face! (146, 43)
    sx, sy = 146, 43
    # Vertical ray
    draw.line([(sx, sy - 6), (sx, sy + 6)], fill=JADE_HIGH, width=1)
    draw.line([(sx, sy - 3), (sx, sy + 3)], fill=JADE_SPEC, width=1)
    # Horizontal ray
    draw.line([(sx - 6, sy), (sx + 6, sy)], fill=JADE_HIGH, width=1)
    draw.line([(sx - 3, sy), (sx + 3, sy)], fill=JADE_SPEC, width=1)
    # Center core
    draw.rectangle([sx - 1, sy - 1, sx + 1, sy + 1], fill=COLOR_WHITE)
    # Satellites
    draw.point([(sx - 3, sy - 3), (sx + 3, sy + 3), (sx - 3, sy + 3), (sx + 3, sy - 3)], fill=JADE_HIGH)

    # Tabletop Props
    im.alpha_composite(IMG_JADE_GEM, (168, 60))
    im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    im.save(out_path)

# ---------------- Storyboard & Preview Generators ----------------

def make_panel(w, h):
    im = Image.new("RGBA", (w, h))
    for y in range(0, h, 8):
        for x in range(0, w, 8):
            c = (250, 252, 255, 255) if ((x//8) + (y//8)) % 2 == 0 else (240, 244, 248, 255)
            im.paste(c, (x, y, x+8, y+8))
    return im

def build_gate_a_storyboard(keyframes: list, out_path_1x: str, out_path_4x: str):
    """
    Assembles the 10 Gate A keyframes into a professional 2x5 storyboard overview.
    """
    cols = 2
    rows = 5
    card_w = CANVAS_W
    card_h = CANVAS_H
    pad_x = 20
    pad_y = 28

    sheet_w = cols * card_w + (cols + 1) * pad_x
    sheet_h = 50 + rows * (card_h + pad_y)

    board = make_panel(sheet_w, sheet_h)
    draw = ImageDraw.Draw(board)

    # Title header
    draw.rectangle([0, 0, sheet_w, 42], fill=(30, 41, 59, 255))
    draw.text((20, 12), "FLORK PIXEL DESK PET · PHASE A1 STONE CUTTING · GATE A STORYBOARD (10 KEYFRAMES)",
              fill=(255, 255, 255, 255))

    for idx, (frame_num, label, desc, img_path) in enumerate(keyframes):
        col = idx % cols
        row = idx // cols

        x = pad_x + col * (card_w + pad_x)
        y = 54 + row * (card_h + pad_y)

        # Slot border
        draw.rectangle([x - 1, y - 1, x + card_w, y + card_h], outline=(203, 213, 225, 255), width=1)

        # Frame image
        frame_img = Image.open(img_path).convert("RGBA")
        board.alpha_composite(frame_img, (x, y))

        # Badge tag
        draw.rectangle([x, y, x + 44, y + 16], fill=(15, 23, 42, 220))
        draw.text((x + 4, y + 2), frame_num, fill=(255, 255, 255, 255))

        # Description text below card
        draw.text((x + 4, y + card_h + 4), f"{label} · {desc}", fill=(51, 65, 85, 255))

    board.save(out_path_1x, "PNG")
    board_4x = board.resize((sheet_w * 4, sheet_h * 4), resample=Image.Resampling.NEAREST)
    board_4x.save(out_path_4x, "PNG")
    print(f"Storyboard saved: {out_path_1x} and {out_path_4x}")

def build_gate_a_gif(keyframes: list, out_path_gif: str):
    """
    Compiles the 10 keyframes into an animated GIF at storytelling pacing
    so the user can immediately experience the continuous motion arc.
    """
    images = []
    durations = [
        600,  # F01: Idle glance
        400,  # F05: Reach back to stash
        400,  # F08: Heavy lift
        350,  # F11: Forward carry
        300,  # F13: Impact drop & shock!
        500,  # F18: Position stone
        500,  # F21: Squint & tongue concentration
        600,  # F26: Cutting & flying debris
        500,  # F33: Extraction
        1000, # F38: Triumph jade reveal & sparkle!
    ]
    for _, _, _, img_path in keyframes:
        images.append(Image.open(img_path).convert("RGBA"))

    # Convert RGBA to P with transparency for clean GIF
    gif_frames = []
    for im in images:
        # 2x upscale for comfortable viewing
        up = im.resize((CANVAS_W * 2, CANVAS_H * 2), resample=Image.Resampling.NEAREST)
        p_frame = up.convert("RGB")
        gif_frames.append(p_frame)

    gif_frames[0].save(
        out_path_gif,
        save_all=True,
        append_images=gif_frames[1:],
        duration=durations,
        loop=0
    )
    print(f"Animated GIF preview saved: {out_path_gif}")

# ---------------- Main Build Runner ----------------

def main():
    print("Building Gate A Keyframes for Stone Cutting Animation...")
    os.makedirs(KEYFRAMES_DIR, exist_ok=True)
    os.makedirs(PREVIEWS_DIR, exist_ok=True)

    keyframes_data = [
        ("F01", "待机审视", "低头看桌面，准备转向身后", os.path.join(KEYFRAMES_DIR, "F01_idle.png"), render_F01_idle),
        ("F05", "探身储物", "身体后倾下沉，双手伸向身后摸机", os.path.join(KEYFRAMES_DIR, "F05_reach_stash.png"), render_F05_reach_stash),
        ("F08", "重物抬起", "吃力后弓抱起机器，机器露出身前", os.path.join(KEYFRAMES_DIR, "F08_lift_machine.png"), render_F08_lift_machine),
        ("F11", "前倾送台", "身体前探，双臂承重悬于桌面上方", os.path.join(KEYFRAMES_DIR, "F11_carry_forward.png"), render_F11_carry_forward),
        ("F13", "落桌冲击", "底座砸桌！桌子下压1px，小玉石弹跳", os.path.join(KEYFRAMES_DIR, "F13_impact_drop.png"), render_F13_impact_drop),
        ("F18", "推石对位", "左手搭开关，右手推石紧贴刀槽", os.path.join(KEYFRAMES_DIR, "F18_align_stone.png"), render_F18_align_stone),
        ("F21", "认真舔唇", "单眼眯缝紧盯，舌头自左嘴角斜舔上唇", os.path.join(KEYFRAMES_DIR, "F21_concentrate_tongue.png"), render_F21_concentrate_tongue),
        ("F26", "飞屑切割", "锯片飞旋碎屑迸发，保持舔唇专注神态", os.path.join(KEYFRAMES_DIR, "F26_cutting_debris.png"), render_F26_cutting_debris),
        ("F33", "取出切石", "关机收势，双手小心取出分开切石", os.path.join(KEYFRAMES_DIR, "F33_stone_extracted.png"), render_F33_stone_extracted),
        ("F38", "高光展示", "举石至胸，切面迎客，翠绿星芒闪烁", os.path.join(KEYFRAMES_DIR, "F38_reveal_triumph.png"), render_F38_reveal_triumph),
    ]

    for f_num, label, desc, path, render_fn in keyframes_data:
        render_fn(path)
        print(f"  [OK] Rendered {f_num}: {label}")

    # Build Storyboard overview
    sb_list = [(d[0], d[1], d[2], d[3]) for d in keyframes_data]
    out_sb_1x = os.path.join(PREVIEWS_DIR, "STORYBOARD_GATE_A_1x.png")
    out_sb_4x = os.path.join(PREVIEWS_DIR, "STORYBOARD_GATE_A.png")
    build_gate_a_storyboard(sb_list, out_sb_1x, out_sb_4x)

    # Build GIF preview
    out_gif = os.path.join(PREVIEWS_DIR, "GATE_A_KEYFRAMES_PREVIEW.gif")
    build_gate_a_gif(sb_list, out_gif)

    print("\nGate A build completed successfully!")

if __name__ == "__main__":
    main()
