"""
Flork 像素逐帧动画 · Stone Cutting (切石头) 完整 40 帧全量生成管线
- 严格继承 Gate A 10 张已通过核心关键帧（0 像素差异）
- 补全 30 张过渡帧，实现高水准动作学、力学重量感、手部接触连续性与特效演变
- 输出 240x140 连续帧 PNG、Godot 适配 Spritesheet (含元数据 JSON)、Storyboard 看板及动态预览 GIF
"""

import os
import sys
import json
from PIL import Image, ImageDraw, ImageFont

# Add tools directory to sys.path to access Gate A keyframe renderers
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(CURRENT_DIR)
import generate_gate_a_keyframes as gk

# Canvas dimensions
CANVAS_W = 240
CANVAS_H = 140
GROUND_BASELINE_Y = 114

# Color Palette
COLOR_BLACK = gk.COLOR_BLACK
COLOR_WHITE = gk.COLOR_WHITE
COLOR_LIGHT_GRAY = gk.COLOR_LIGHT_GRAY
COLOR_MID_GRAY = gk.COLOR_MID_GRAY
COLOR_DARK_GRAY = gk.COLOR_DARK_GRAY
TONGUE_PINK = gk.TONGUE_PINK
TONGUE_DARK = gk.TONGUE_DARK
JADE_GREEN = gk.JADE_GREEN
JADE_HIGH = gk.JADE_HIGH
JADE_SPEC = gk.JADE_SPEC
SPARK_ORANGE = (245, 158, 11, 255)
SPARK_YELLOW = (253, 224, 71, 255)

# Paths
BASE_DIR = gk.BASE_DIR
ASSETS_DIR = gk.ASSETS_DIR
ANIM_DIR = gk.ANIM_DIR
FRAMES_DIR = os.path.join(ANIM_DIR, "frames")
KEYFRAMES_DIR = gk.KEYFRAMES_DIR
PREVIEWS_DIR = gk.PREVIEWS_DIR
SHEETS_DIR = os.path.join(ANIM_DIR, "spritesheets")

os.makedirs(FRAMES_DIR, exist_ok=True)
os.makedirs(PREVIEWS_DIR, exist_ok=True)
os.makedirs(SHEETS_DIR, exist_ok=True)

# Shared assets from Gate A
IMG_TABLE_WOOD = gk.IMG_TABLE_WOOD
IMG_RUNNER = gk.IMG_RUNNER
IMG_SIGN = gk.IMG_SIGN
IMG_STOOL = gk.IMG_STOOL
IMG_CUTTER = gk.IMG_CUTTER
IMG_RAW_STONE = gk.IMG_RAW_STONE
IMG_OPEN_STONE = gk.IMG_OPEN_STONE
IMG_FLASHLIGHT = gk.IMG_FLASHLIGHT
IMG_JADE_GEM = gk.IMG_JADE_GEM

# ---------------- Reusable Drawing Primitives ----------------

def draw_scenery(im: Image.Image, table_drop: int = 0):
    """Draw baseline scenery (stool, table, runner, sign) matching Gate A contract."""
    gk.draw_scenery(im, table_drop=table_drop)

def draw_noodle_fingers(draw: ImageDraw.ImageDraw, x: int, y: int, direction: str = "down"):
    gk.draw_noodle_fingers(draw, x, y, direction)

def draw_flork_concentrate_face(draw: ImageDraw.ImageDraw, hx: int, hy: int):
    """Call the exact user-approved licking-upper-left-lip concentration face from Gate A."""
    gk.draw_flork_concentrate_face(draw, hx, hy)

# ---------------- Keyframe Dispatcher & Intermediate Renderers ----------------

def render_frame_to_image(f_idx: int) -> Image.Image:
    """Render frame f_idx (1-indexed, 1..40) directly into an RGBA Image."""
    im = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    # 1. Exact Gate A Keyframes (10 frames)
    if f_idx == 1:
        return Image.open(os.path.join(KEYFRAMES_DIR, "F01_idle.png")).convert("RGBA")
    elif f_idx == 5:
        return Image.open(os.path.join(KEYFRAMES_DIR, "F05_reach_stash.png")).convert("RGBA")
    elif f_idx == 8:
        return Image.open(os.path.join(KEYFRAMES_DIR, "F08_lift_machine.png")).convert("RGBA")
    elif f_idx == 11:
        return Image.open(os.path.join(KEYFRAMES_DIR, "F11_carry_forward.png")).convert("RGBA")
    elif f_idx == 13:
        return Image.open(os.path.join(KEYFRAMES_DIR, "F13_impact_drop.png")).convert("RGBA")
    elif f_idx == 18:
        return Image.open(os.path.join(KEYFRAMES_DIR, "F18_align_stone.png")).convert("RGBA")
    elif f_idx == 21:
        return Image.open(os.path.join(KEYFRAMES_DIR, "F21_concentrate_tongue.png")).convert("RGBA")
    elif f_idx == 26:
        return Image.open(os.path.join(KEYFRAMES_DIR, "F26_cutting_debris.png")).convert("RGBA")
    elif f_idx == 33:
        return Image.open(os.path.join(KEYFRAMES_DIR, "F33_stone_extracted.png")).convert("RGBA")
    elif f_idx == 38:
        return Image.open(os.path.join(KEYFRAMES_DIR, "F38_reveal_triumph.png")).convert("RGBA")

    # 2. Intermediate Frames (30 frames)
    # ---------------- Phase 1: Stash & Lift (F02..F07) ----------------
    if f_idx == 2:
        # F02: Glance toward stash behind
        draw_scenery(im, table_drop=0)
        hx, hy = 127, 23
        poly = [
            (hx - 13, hy + 39), (hx - 13, hy + 23), (hx - 10, hy + 11), (hx - 5, hy + 2),
            (hx + 3, hy), (hx + 12, hy + 1), (hx + 17, hy + 4),
            (hx + 21, hy + 8), (hx + 21, hy + 13),
            (hx + 16, hy + 14), (hx + 16, hy + 21), (hx + 18, hy + 39)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 13, hy + 39)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 13), (hx + 21, hy + 13)], fill=COLOR_BLACK, width=1)

        # Eyes glancing back-left
        draw.rectangle([hx + 1, hy + 7, hx + 2, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 13, hy + 7, hx + 14, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx - 1, hy + 14), (hx + 15, hy + 14)], fill=COLOR_BLACK, width=1)

        # Re-composite table
        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))

        # Left arm lifting off table reaching back
        draw.line([(hx - 10, hy + 22), (hx - 16, hy + 31)], fill=COLOR_BLACK, width=2)
        draw.line([(hx - 16, hy + 31), (hx - 10, hy + 40)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, hx - 10, hy + 40, "down-right")
        # Right arm still on desk
        draw.line([(hx + 16, hy + 24), (hx + 21, hy + 33)], fill=COLOR_BLACK, width=2)
        draw.line([(hx + 21, hy + 33), (hx + 16, hy + 39)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, hx + 16, hy + 39, "down-left")

        im.alpha_composite(IMG_RAW_STONE, (152, 56))
        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    elif f_idx == 3:
        # F03: Leaning back-down toward stash
        draw_scenery(im, table_drop=0)
        hx, hy = 125, 24
        poly = [
            (hx - 14, hy + 38), (hx - 14, hy + 22), (hx - 10, hy + 10), (hx - 5, hy + 2),
            (hx + 3, hy), (hx + 11, hy + 1), (hx + 16, hy + 5),
            (hx + 20, hy + 9), (hx + 20, hy + 14),
            (hx + 15, hy + 15), (hx + 15, hy + 21), (hx + 17, hy + 38)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 14, hy + 38)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 15, hy + 14), (hx + 20, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.rectangle([hx + 1, hy + 8, hx + 2, hy + 10], fill=COLOR_BLACK)
        draw.rectangle([hx + 13, hy + 8, hx + 14, hy + 10], fill=COLOR_BLACK)
        draw.line([(hx - 1, hy + 15), (hx + 14, hy + 15)], fill=COLOR_BLACK, width=1)

        # Left arm reaching lower
        draw.line([(hx - 11, hy + 21), (hx - 18, hy + 31)], fill=COLOR_BLACK, width=2)
        draw.line([(hx - 18, hy + 31), (hx - 11, hy + 43)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, hx - 11, hy + 43, "down-right")

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))

        # Right arm lifting off table
        draw.line([(hx + 15, hy + 23), (hx + 17, hy + 33)], fill=COLOR_BLACK, width=2)
        draw.line([(hx + 17, hy + 33), (hx + 10, hy + 41)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, hx + 10, hy + 41, "down-left")

        im.alpha_composite(IMG_RAW_STONE, (152, 56))
        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    elif f_idx == 4:
        # F04: Deeper reach into stash
        draw_scenery(im, table_drop=0)
        hx, hy = 124, 25
        poly = [
            (hx - 15, hy + 38), (hx - 14, hy + 22), (hx - 11, hy + 10), (hx - 5, hy + 2),
            (hx + 3, hy), (hx + 11, hy + 1), (hx + 16, hy + 5),
            (hx + 19, hy + 10), (hx + 19, hy + 14),
            (hx + 14, hy + 15), (hx + 15, hy + 22), (hx + 17, hy + 38)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 15, hy + 38)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 14, hy + 14), (hx + 19, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.rectangle([hx + 1, hy + 8, hx + 2, hy + 10], fill=COLOR_BLACK)
        draw.rectangle([hx + 12, hy + 8, hx + 13, hy + 10], fill=COLOR_BLACK)
        draw.line([(hx - 2, hy + 15), (hx + 14, hy + 15)], fill=COLOR_BLACK, width=1)

        # Left arm reaching close to cutter in stash
        draw.line([(hx - 12, hy + 20), (hx - 19, hy + 32)], fill=COLOR_BLACK, width=2)
        draw.line([(hx - 19, hy + 32), (hx - 12, hy + 45)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, hx - 12, hy + 45, "down-right")

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))

        # Right arm reaching down-back towards machine front handle
        draw.line([(hx + 14, hy + 22), (hx + 12, hy + 33)], fill=COLOR_BLACK, width=2)
        draw.line([(hx + 12, hy + 33), (hx + 5, hy + 43)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, hx + 5, hy + 43, "down-left")

        im.alpha_composite(IMG_RAW_STONE, (152, 56))
        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    elif f_idx == 6:
        # F06: Heave & brace! Machine begins lifting in stash (114, 56)
        draw_scenery(im, table_drop=0)
        # Cutter rising behind table
        im.alpha_composite(IMG_CUTTER, (114, 56))

        hx, hy = 125, 23
        poly = [
            (hx - 14, hy + 40), (hx - 13, hy + 23), (hx - 9, hy + 11), (hx - 4, hy + 2),
            (hx + 4, hy), (hx + 12, hy), (hx + 17, hy + 4),
            (hx + 20, hy + 9), (hx + 20, hy + 14),
            (hx + 15, hy + 15), (hx + 16, hy + 22), (hx + 18, hy + 40)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 14, hy + 40)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 15, hy + 14), (hx + 20, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.rectangle([hx + 2, hy + 7, hx + 3, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 14, hy + 7, hx + 15, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx - 1, hy + 15), (hx + 15, hy + 15)], fill=COLOR_BLACK, width=1)

        # Hands gripping machine
        draw.line([(hx - 11, hy + 21), (hx - 17, hy + 31)], fill=COLOR_BLACK, width=2)
        draw.line([(hx - 17, hy + 31), (118, 54)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 118, 54, "down-right")

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))

        draw.line([(hx + 15, hy + 22), (hx + 18, hy + 34)], fill=COLOR_BLACK, width=2)
        draw.line([(hx + 18, hy + 34), (138, 64)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 138, 64, "hold-cup")

        im.alpha_composite(IMG_RAW_STONE, (152, 56))
        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    elif f_idx == 7:
        # F07: Cutter rising through table lip (115, 45)
        draw_scenery(im, table_drop=0)
        im.alpha_composite(IMG_CUTTER, (115, 45))

        hx, hy = 127, 21
        poly = [
            (hx - 12, hy + 41), (hx - 11, hy + 23), (hx - 8, hy + 11), (hx - 3, hy + 2),
            (hx + 5, hy), (hx + 13, hy), (hx + 17, hy + 4),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 41)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 12, hy + 41)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.rectangle([hx + 3, hy + 7, hx + 4, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx, hy + 15), (hx + 16, hy + 15)], fill=COLOR_BLACK, width=1)

        draw.line([(hx - 10, hy + 22), (hx - 16, hy + 30)], fill=COLOR_BLACK, width=2)
        draw.line([(hx - 16, hy + 30), (120, 50)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 120, 50, "down-right")

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))

        draw.line([(hx + 16, hy + 22), (hx + 21, hy + 35)], fill=COLOR_BLACK, width=2)
        draw.line([(hx + 21, hy + 35), (142, 60)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 142, 60, "hold-cup")

        im.alpha_composite(IMG_RAW_STONE, (152, 56))
        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    # ---------------- Phase 2: Move & Drop (F09, F10, F12, F14, F15) ----------------
    elif f_idx == 9:
        # F09: Torso rotates forward towards table, cutter at (115, 38)
        draw_scenery(im, table_drop=0)
        hx, hy = 131, 21
        poly = [
            (hx - 12, hy + 40), (hx - 11, hy + 23), (hx - 7, hy + 11), (hx - 3, hy + 2),
            (hx + 5, hy), (hx + 13, hy), (hx + 18, hy + 4),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 40)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 12, hy + 40)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.rectangle([hx + 3, hy + 7, hx + 4, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx, hy + 15), (hx + 16, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_CUTTER, (115, 38))

        draw.line([(hx - 10, hy + 22), (120, 50)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 120, 50, "down-right")
        draw.line([(hx + 17, hy + 23), (145, 60)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 145, 60, "hold-cup")

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))

        im.alpha_composite(IMG_RAW_STONE, (152, 56))
        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    elif f_idx == 10:
        # F10: Torso leaning forward over table, cutter lowers to (114, 40)
        draw_scenery(im, table_drop=0)
        hx, hy = 133, 22
        poly = [
            (hx - 13, hy + 39), (hx - 12, hy + 23), (hx - 8, hy + 11), (hx - 3, hy + 3),
            (hx + 5, hy), (hx + 13, hy + 1), (hx + 18, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 39)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 13, hy + 39)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.rectangle([hx + 3, hy + 7, hx + 4, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx, hy + 15), (hx + 16, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_CUTTER, (114, 40))

        draw.line([(hx - 11, hy + 22), (119, 51)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 119, 51, "down-right")
        draw.line([(hx + 17, hy + 23), (145, 61)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 145, 61, "hold-cup")

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))

        im.alpha_composite(IMG_RAW_STONE, (152, 56))
        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    elif f_idx == 12:
        # F12: Base contacts tabletop (114, 45) pre-shock
        draw_scenery(im, table_drop=0)
        hx, hy = 135, 24
        poly = [
            (hx - 14, hy + 38), (hx - 12, hy + 22), (hx - 8, hy + 11), (hx - 3, hy + 3),
            (hx + 5, hy), (hx + 13, hy + 1), (hx + 18, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 38)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 14, hy + 38)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.rectangle([hx + 3, hy + 7, hx + 4, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx, hy + 15), (hx + 16, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))

        # Cutter base touches table Y=75
        im.alpha_composite(IMG_CUTTER, (114, 45))

        draw.line([(hx - 11, hy + 22), (118, 54)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 118, 54, "down-right")
        draw.line([(hx + 17, hy + 24), (145, 63)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 145, 63, "hold-cup")

        im.alpha_composite(IMG_RAW_STONE, (152, 56))
        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    elif f_idx == 14:
        # F14: Desk rebounds to Y=44, pebble lands at Y=59
        draw_scenery(im, table_drop=0)
        hx, hy = 135, 24
        poly = [
            (hx - 14, hy + 38), (hx - 12, hy + 22), (hx - 8, hy + 11), (hx - 3, hy + 3),
            (hx + 5, hy), (hx + 13, hy + 1), (hx + 18, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 38)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 14, hy + 38)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        # Eyes blink/relax from shock
        draw.rectangle([hx + 3, hy + 7, hx + 4, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx, hy + 15), (hx + 15, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))

        # Cutter settling at (114, 46)
        im.alpha_composite(IMG_CUTTER, (114, 46))

        draw.line([(hx - 11, hy + 22), (118, 54)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 118, 54, "down-right")
        draw.line([(hx + 17, hy + 24), (145, 63)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 145, 63, "hold-cup")

        im.alpha_composite(IMG_RAW_STONE, (152, 56))
        # Pebble landing at (168, 59)
        im.alpha_composite(IMG_JADE_GEM, (168, 59))
        im.alpha_composite(IMG_FLASHLIGHT, (136, 62))

    elif f_idx == 15:
        # F15: Settle stable on desk
        draw_scenery(im, table_drop=0)
        hx, hy = 134, 23
        poly = [
            (hx - 13, hy + 39), (hx - 11, hy + 23), (hx - 7, hy + 12), (hx - 2, hy + 3),
            (hx + 6, hy), (hx + 14, hy + 1), (hx + 18, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 39)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 13, hy + 39)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.rectangle([hx + 3, hy + 7, hx + 4, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx, hy + 15), (hx + 15, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))

        draw.line([(hx - 11, hy + 22), (118, 53)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 118, 53, "down-right")
        draw.line([(hx + 17, hy + 23), (145, 62)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 145, 62, "hold-cup")

        im.alpha_composite(IMG_RAW_STONE, (152, 56))
        # Pebble resting at (168, 60)
        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    # ---------------- Phase 3: Position & Focus (F16, F17, F19, F20) ----------------
    elif f_idx == 16:
        # F16: Reach for raw stone & switch
        draw_scenery(im, table_drop=0)
        hx, hy = 134, 23
        poly = [
            (hx - 13, hy + 39), (hx - 11, hy + 23), (hx - 7, hy + 12), (hx - 2, hy + 3),
            (hx + 6, hy), (hx + 14, hy + 1), (hx + 18, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 39)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 13, hy + 39)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        # Eyes looking down at raw stone
        draw.rectangle([hx + 3, hy + 7, hx + 4, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx, hy + 15), (hx + 15, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))
        im.alpha_composite(IMG_RAW_STONE, (152, 56))

        # Left hand moving to switch (120, 68), Right hand reaching for stone (150, 58)
        draw.line([(hx - 11, hy + 22), (122, 68)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 122, 68, "down")
        draw.line([(hx + 17, hy + 23), (150, 58)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 150, 58, "hold-cup")

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    elif f_idx == 17:
        # F17: Sliding stone across desk (X=136, Y=54)
        draw_scenery(im, table_drop=0)
        hx, hy = 134, 23
        poly = [
            (hx - 13, hy + 39), (hx - 11, hy + 23), (hx - 7, hy + 12), (hx - 2, hy + 3),
            (hx + 6, hy), (hx + 14, hy + 1), (hx + 18, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 39)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 13, hy + 39)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.rectangle([hx + 3, hy + 7, hx + 4, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx, hy + 15), (hx + 15, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))
        # Stone sliding
        im.alpha_composite(IMG_RAW_STONE, (136, 54))

        draw.line([(hx - 11, hy + 22), (124, 70)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 124, 70, "down")
        draw.line([(hx + 17, hy + 23), (148, 59)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 148, 59, "hold-cup")

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    elif f_idx == 19:
        # F19: Stone locked against blade, eye focus
        draw_scenery(im, table_drop=0)
        hx, hy = 134, 23
        poly = [
            (hx - 13, hy + 39), (hx - 11, hy + 23), (hx - 7, hy + 12), (hx - 2, hy + 3),
            (hx + 6, hy), (hx + 14, hy + 1), (hx + 18, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 39)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 13, hy + 39)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        # Eyes concentrating downward
        draw.rectangle([hx + 2, hy + 7, hx + 3, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 14, hy + 7, hx + 15, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx, hy + 15), (hx + 15, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))
        im.alpha_composite(IMG_RAW_STONE, (120, 52))

        draw.line([(hx - 11, hy + 22), (124, 72)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 124, 72, "down")
        draw.line([(hx + 17, hy + 23), (144, 60)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 144, 60, "hold-cup")

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    elif f_idx == 20:
        # F20: Expression transition: squint begins, tongue peeking at left corner
        draw_scenery(im, table_drop=0)
        hx, hy = 134, 23
        poly = [
            (hx - 13, hy + 39), (hx - 11, hy + 23), (hx - 7, hy + 12), (hx - 2, hy + 3),
            (hx + 6, hy), (hx + 14, hy + 1), (hx + 18, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 39)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 13, hy + 39)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        # Eye starts squinting (3px line)
        draw.line([(hx + 1, hy + 8), (hx + 4, hy + 8)], fill=COLOR_BLACK, width=1)
        draw.rectangle([hx + 14, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx + 2, hy + 15), (hx + 15, hy + 15)], fill=COLOR_BLACK, width=1)
        # Small tongue peeking diagonally at left corner
        draw.point([(hx, hy + 13), (hx + 1, hy + 14)], fill=TONGUE_PINK)
        draw.point([(hx - 1, hy + 12), (hx, hy + 12)], fill=COLOR_BLACK)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))
        im.alpha_composite(IMG_RAW_STONE, (120, 52))

        draw.line([(hx - 11, hy + 22), (124, 72)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 124, 72, "down")
        draw.line([(hx + 17, hy + 23), (144, 60)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 144, 60, "hold-cup")

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    # ---------------- Phase 4: Cutting Action (F22..F25, F27..F31) ----------------
    elif 22 <= f_idx <= 31:
        draw_scenery(im, table_drop=0)
        hx = 134
        hy = 24 if 23 <= f_idx <= 28 else 23
        poly = [
            (hx - 13, hy + 39), (hx - 11, hy + 23), (hx - 7, hy + 12), (hx - 2, hy + 3),
            (hx + 6, hy), (hx + 14, hy + 1), (hx + 18, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 39)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 13, hy + 39)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        if f_idx <= 29:
            # Maintain exact approved licking-lip face
            draw_flork_concentrate_face(draw, hx, hy)
        elif f_idx == 30:
            # Power off: squint begins relaxing
            draw.rectangle([hx + 2, hy + 8, hx + 4, hy + 9], fill=COLOR_BLACK)
            draw.rectangle([hx + 14, hy + 7, hx + 16, hy + 9], fill=COLOR_BLACK)
            draw.line([(hx, hy + 15), (hx + 15, hy + 15)], fill=COLOR_BLACK, width=1)
            draw.point([(hx + 1, hy + 14)], fill=TONGUE_PINK)
        else: # f_idx == 31
            # Motor stopped, neutral face looking down
            draw.rectangle([hx + 2, hy + 7, hx + 3, hy + 9], fill=COLOR_BLACK)
            draw.rectangle([hx + 14, hy + 7, hx + 15, hy + 9], fill=COLOR_BLACK)
            draw.line([(hx, hy + 15), (hx + 15, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))

        # Cutter slight jitter during peak cutting
        cutter_x = 114 if f_idx % 2 == 0 else 115
        im.alpha_composite(IMG_CUTTER, (cutter_x, 46))

        # Blade blur arc
        if f_idx <= 30:
            arc_start = 45 if f_idx % 2 == 0 else 90
            draw.arc([cutter_x + 10, 57, cutter_x + 20, 67], start=arc_start, end=arc_start + 225, fill=(241, 245, 249, 255), width=1)

        # Stone advances
        stone_x = 120
        if f_idx == 23:
            stone_x = 119
        elif 24 <= f_idx <= 26:
            stone_x = 118
        elif f_idx >= 27:
            stone_x = 117

        im.alpha_composite(IMG_RAW_STONE, (stone_x, 52))

        # Severing kerf line in frame 29+
        if f_idx >= 29:
            draw.line([(stone_x + 8, 54), (stone_x + 8, 64)], fill=COLOR_BLACK, width=1)

        # Hands
        if f_idx <= 29:
            draw.line([(hx - 11, hy + 22), (124, 56)], fill=COLOR_BLACK, width=2)
            draw_noodle_fingers(draw, 124, 56, "down")
            draw.line([(hx + 17, hy + 23), (142, 60)], fill=COLOR_BLACK, width=2)
            draw_noodle_fingers(draw, 142, 60, "hold-cup")
        elif f_idx == 30:
            draw.line([(hx - 11, hy + 22), (124, 72)], fill=COLOR_BLACK, width=2)
            draw_noodle_fingers(draw, 124, 72, "down")
            draw.line([(hx + 17, hy + 23), (143, 60)], fill=COLOR_BLACK, width=2)
            draw_noodle_fingers(draw, 143, 60, "hold-cup")
        else: # 31
            draw.line([(hx - 11, hy + 22), (124, 64)], fill=COLOR_BLACK, width=2)
            draw_noodle_fingers(draw, 124, 64, "down")
            draw.line([(hx + 17, hy + 23), (144, 60)], fill=COLOR_BLACK, width=2)
            draw_noodle_fingers(draw, 144, 60, "hold-cup")

        # Debris particles
        if f_idx == 22:
            # 1 tiny spark
            im.putpixel((124, 58), SPARK_YELLOW)
            im.putpixel((125, 57), SPARK_ORANGE)
        elif f_idx == 23:
            # First puff
            im.putpixel((124, 58), COLOR_WHITE)
            im.putpixel((125, 57), COLOR_LIGHT_GRAY)
            im.putpixel((127, 56), SPARK_YELLOW)
        elif f_idx == 24:
            pts = [(126, 58, COLOR_WHITE), (124, 56, COLOR_LIGHT_GRAY), (128, 55, SPARK_ORANGE), (130, 57, COLOR_LIGHT_GRAY)]
            for px, py, col in pts:
                im.putpixel((px, py), col)
        elif f_idx == 25:
            pts = [
                (127, 60, COLOR_WHITE), (126, 58, COLOR_LIGHT_GRAY), (124, 56, (148, 163, 184, 255)),
                (128, 57, SPARK_ORANGE), (125, 63, JADE_HIGH), (130, 61, COLOR_LIGHT_GRAY)
            ]
            for px, py, col in pts:
                im.putpixel((px, py), col)
        elif f_idx == 27:
            pts = [
                (126, 61, COLOR_WHITE), (128, 62, COLOR_LIGHT_GRAY), (130, 64, (148, 163, 184, 255)),
                (132, 65, JADE_HIGH), (133, 64, SPARK_ORANGE), (129, 66, COLOR_LIGHT_GRAY)
            ]
            for px, py, col in pts:
                im.putpixel((px, py), col)
        elif f_idx == 28:
            pts = [(128, 63, COLOR_LIGHT_GRAY), (131, 65, (148, 163, 184, 255)), (133, 66, COLOR_LIGHT_GRAY)]
            for px, py, col in pts:
                im.putpixel((px, py), col)
        elif f_idx == 29:
            pts = [(129, 64, COLOR_LIGHT_GRAY), (132, 66, (203, 213, 225, 255))]
            for px, py, col in pts:
                im.putpixel((px, py), col)
        elif f_idx in (30, 31):
            # Dust settles on table
            pts = [(128, 67, COLOR_LIGHT_GRAY), (131, 68, (148, 163, 184, 255))]
            for px, py, col in pts:
                im.putpixel((px, py), col)

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    # ---------------- Phase 5: Extract & Inspect (F32, F34, F35) ----------------
    elif f_idx == 32:
        # F32: Reaching to grab separated halves
        draw_scenery(im, table_drop=0)
        hx, hy = 133, 22
        poly = [
            (hx - 12, hy + 40), (hx - 11, hy + 24), (hx - 7, hy + 12), (hx - 3, hy + 3),
            (hx + 5, hy), (hx + 13, hy + 1), (hx + 17, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 40)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 12, hy + 40)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.rectangle([hx + 3, hy + 8, hx + 4, hy + 10], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 8, hx + 16, hy + 10], fill=COLOR_BLACK)
        draw.line([(hx - 1, hy + 15), (hx + 16, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))

        # Severed stone in slot
        im.alpha_composite(IMG_RAW_STONE, (117, 52))
        draw.line([(117 + 8, 54), (117 + 8, 64)], fill=COLOR_BLACK, width=1)

        draw.line([(hx - 10, hy + 22), (126, 56)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 126, 56, "down-right")
        draw.line([(hx + 17, hy + 23), (146, 54)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 146, 54, "hold-cup")

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    elif f_idx == 34:
        # F34: Inspecting lifted stone higher, turning slightly
        draw_scenery(im, table_drop=0)
        hx, hy = 131, 21
        poly = [
            (hx - 12, hy + 41), (hx - 11, hy + 24), (hx - 7, hy + 12), (hx - 3, hy + 3),
            (hx + 5, hy), (hx + 13, hy + 1), (hx + 17, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 41)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 12, hy + 41)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        # Surprised excited eyes
        draw.rectangle([hx + 3, hy + 6, hx + 5, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 6, hx + 17, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx + 2, hy + 15), (hx + 8, hy + 16)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 8, hy + 16), (hx + 15, hy + 14)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))
        draw.polygon([(118, 62), (122, 60), (124, 65), (119, 66)], fill=COLOR_MID_GRAY, outline=COLOR_BLACK)

        # Stone at (128, 40)
        im.alpha_composite(IMG_OPEN_STONE, (128, 40))

        draw.line([(hx - 10, hy + 22), (128, 48)], fill=COLOR_BLACK, width=2)
        draw.line([(128, 48), (132, 58)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 132, 58, "up")
        draw.line([(hx + 17, hy + 23), (152, 44)], fill=COLOR_BLACK, width=2)
        draw.line([(152, 44), (152, 52)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 152, 52, "hold-cup")

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    elif f_idx == 35:
        # F35: Rotating cut stone facing camera at chest
        draw_scenery(im, table_drop=0)
        hx, hy = 130, 20
        poly = [
            (hx - 12, hy + 42), (hx - 11, hy + 24), (hx - 7, hy + 12), (hx - 3, hy + 3),
            (hx + 5, hy), (hx + 13, hy + 1), (hx + 17, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 18, hy + 42)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 12, hy + 42)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        # Happy eyes
        draw.rectangle([hx + 3, hy + 7, hx + 5, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 7, hx + 17, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx + 1, hy + 15), (hx + 6, hy + 16)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 6, hy + 16), (hx + 14, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))
        draw.polygon([(118, 62), (122, 60), (124, 65), (119, 66)], fill=COLOR_MID_GRAY, outline=COLOR_BLACK)

        # Stone at (130, 36)
        im.alpha_composite(IMG_OPEN_STONE, (130, 36))

        draw.line([(hx - 9, hy + 22), (128, 44)], fill=COLOR_BLACK, width=2)
        draw.line([(128, 44), (134, 54)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 134, 54, "up")
        draw.line([(hx + 17, hy + 23), (154, 40)], fill=COLOR_BLACK, width=2)
        draw.line([(154, 40), (154, 52)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 154, 52, "hold-cup")

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    # ---------------- Phase 6: Reveal & Hold (F36, F37, F39, F40) ----------------
    elif f_idx == 36:
        # F36: Pushing gem forward proudly, beginning smile
        draw_scenery(im, table_drop=0)
        hx, hy = 130, 20
        poly = [
            (hx - 12, hy + 42), (hx - 11, hy + 24), (hx - 7, hy + 12), (hx - 3, hy + 3),
            (hx + 5, hy), (hx + 13, hy + 1), (hx + 17, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 19, hy + 42)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 12, hy + 42)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.line([(hx + 2, hy + 7), (hx + 4, hy + 5)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 4, hy + 5), (hx + 6, hy + 7)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 14, hy + 7), (hx + 16, hy + 5)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 5), (hx + 18, hy + 7)], fill=COLOR_BLACK, width=1)
        draw.line([(hx, hy + 14), (hx + 5, hy + 16)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 5, hy + 16), (hx + 12, hy + 16)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 12, hy + 16), (hx + 16, hy + 13)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))
        draw.polygon([(118, 62), (122, 60), (124, 65), (119, 66)], fill=COLOR_MID_GRAY, outline=COLOR_BLACK)

        im.alpha_composite(IMG_OPEN_STONE, (130, 35))

        draw.line([(hx - 9, hy + 22), (128, 43)], fill=COLOR_BLACK, width=2)
        draw.line([(128, 43), (134, 53)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 134, 53, "up")
        draw.line([(hx + 17, hy + 23), (155, 39)], fill=COLOR_BLACK, width=2)
        draw.line([(155, 39), (154, 51)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 154, 51, "hold-cup")

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    elif f_idx == 37:
        # F37: Radiance blooms, first small star glint at (146, 43)
        draw_scenery(im, table_drop=0)
        hx, hy = 130, 19
        poly = [
            (hx - 12, hy + 43), (hx - 11, hy + 24), (hx - 7, hy + 12), (hx - 3, hy + 3),
            (hx + 5, hy), (hx + 13, hy + 1), (hx + 17, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 19, hy + 43)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 12, hy + 43)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.line([(hx + 2, hy + 7), (hx + 4, hy + 5)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 4, hy + 5), (hx + 6, hy + 7)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 14, hy + 7), (hx + 16, hy + 5)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 5), (hx + 18, hy + 7)], fill=COLOR_BLACK, width=1)
        draw.line([(hx, hy + 14), (hx + 5, hy + 16)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 5, hy + 16), (hx + 12, hy + 16)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 12, hy + 16), (hx + 16, hy + 13)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))
        draw.polygon([(118, 62), (122, 60), (124, 65), (119, 66)], fill=COLOR_MID_GRAY, outline=COLOR_BLACK)

        im.alpha_composite(IMG_OPEN_STONE, (130, 34))

        draw.line([(hx - 9, hy + 22), (128, 42)], fill=COLOR_BLACK, width=2)
        draw.line([(128, 42), (134, 52)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 134, 52, "up")
        draw.line([(hx + 17, hy + 23), (156, 38)], fill=COLOR_BLACK, width=2)
        draw.line([(156, 38), (154, 50)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 154, 50, "hold-cup")

        # Small 3px cross glint
        sx, sy = 146, 43
        draw.line([(sx, sy - 2), (sx, sy + 2)], fill=JADE_HIGH, width=1)
        draw.line([(sx - 2, sy), (sx + 2, sy)], fill=JADE_HIGH, width=1)
        draw.point([(sx, sy)], fill=COLOR_WHITE)

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    elif f_idx == 39:
        # F39: Star sparkle decay into 45-degree diamond glint
        draw_scenery(im, table_drop=0)
        hx, hy = 130, 19
        poly = [
            (hx - 12, hy + 43), (hx - 11, hy + 24), (hx - 7, hy + 12), (hx - 3, hy + 3),
            (hx + 5, hy), (hx + 13, hy + 1), (hx + 17, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 19, hy + 43)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 12, hy + 43)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        draw.line([(hx + 2, hy + 7), (hx + 4, hy + 5)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 4, hy + 5), (hx + 6, hy + 7)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 14, hy + 7), (hx + 16, hy + 5)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 5), (hx + 18, hy + 7)], fill=COLOR_BLACK, width=1)
        draw.line([(hx, hy + 14), (hx + 5, hy + 16)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 5, hy + 16), (hx + 12, hy + 16)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 12, hy + 16), (hx + 16, hy + 13)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))
        draw.polygon([(118, 62), (122, 60), (124, 65), (119, 66)], fill=COLOR_MID_GRAY, outline=COLOR_BLACK)

        im.alpha_composite(IMG_OPEN_STONE, (130, 34))

        draw.line([(hx - 9, hy + 22), (128, 42)], fill=COLOR_BLACK, width=2)
        draw.line([(128, 42), (134, 52)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 134, 52, "up")
        draw.line([(hx + 17, hy + 23), (156, 38)], fill=COLOR_BLACK, width=2)
        draw.line([(156, 38), (154, 50)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 154, 50, "hold-cup")

        # Rotated 45-degree diamond sparkle
        sx, sy = 146, 43
        draw.line([(sx - 3, sy - 3), (sx + 3, sy + 3)], fill=JADE_HIGH, width=1)
        draw.line([(sx - 3, sy + 3), (sx + 3, sy - 3)], fill=JADE_HIGH, width=1)
        draw.point([(sx, sy)], fill=COLOR_WHITE)

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    elif f_idx == 40:
        # F40: Final Stable Hold - warm content smile, ready to transition to idle!
        draw_scenery(im, table_drop=0)
        hx, hy = 130, 20
        poly = [
            (hx - 12, hy + 42), (hx - 11, hy + 24), (hx - 7, hy + 12), (hx - 3, hy + 3),
            (hx + 5, hy), (hx + 13, hy + 1), (hx + 17, hy + 5),
            (hx + 21, hy + 9), (hx + 21, hy + 14),
            (hx + 16, hy + 15), (hx + 17, hy + 22), (hx + 19, hy + 42)
        ]
        draw.polygon(poly, fill=COLOR_WHITE)
        draw.line(poly + [(hx - 12, hy + 42)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 16, hy + 14), (hx + 21, hy + 14)], fill=COLOR_BLACK, width=1)

        # Content warm open eyes & curve smile
        draw.rectangle([hx + 3, hy + 7, hx + 5, hy + 9], fill=COLOR_BLACK)
        draw.rectangle([hx + 15, hy + 7, hx + 17, hy + 9], fill=COLOR_BLACK)
        draw.line([(hx + 1, hy + 15), (hx + 6, hy + 16)], fill=COLOR_BLACK, width=1)
        draw.line([(hx + 6, hy + 16), (hx + 14, hy + 15)], fill=COLOR_BLACK, width=1)

        im.alpha_composite(IMG_TABLE_WOOD, (76, 44))
        im.alpha_composite(IMG_RUNNER, (76, 44))
        im.alpha_composite(IMG_CUTTER, (114, 46))
        draw.polygon([(118, 62), (122, 60), (124, 65), (119, 66)], fill=COLOR_MID_GRAY, outline=COLOR_BLACK)

        im.alpha_composite(IMG_OPEN_STONE, (130, 35))

        draw.line([(hx - 9, hy + 22), (128, 43)], fill=COLOR_BLACK, width=2)
        draw.line([(128, 43), (134, 53)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 134, 53, "up")
        draw.line([(hx + 17, hy + 23), (155, 39)], fill=COLOR_BLACK, width=2)
        draw.line([(155, 39), (154, 51)], fill=COLOR_BLACK, width=2)
        draw_noodle_fingers(draw, 154, 51, "hold-cup")

        # Soft steady specular highlight on gem face
        draw.point([(145, 42), (146, 42)], fill=COLOR_WHITE)
        draw.point([(145, 43)], fill=JADE_HIGH)

        im.alpha_composite(IMG_JADE_GEM, (168, 60))
        im.alpha_composite(IMG_FLASHLIGHT, (138, 62))

    return im

# ---------------- Storyboard & Preview Generators ----------------

def build_full_storyboard(frames: list, out_path_1x: str, out_path_4x: str):
    """Build 5 columns x 8 rows = 40 frames storyboard overview."""
    cols = 5
    rows = 8
    pad = 12
    card_w = CANVAS_W
    card_h = CANVAS_H + 20

    sb_w = pad + cols * (card_w + pad)
    sb_h = 50 + pad + rows * (card_h + pad)

    sb = Image.new("RGBA", (sb_w, sb_h), (15, 23, 42, 255))
    draw = ImageDraw.Draw(sb)

    font_title = None
    font_lbl = None
    try:
        font_title = ImageFont.truetype("msyh.ttc", 22)
        font_lbl = ImageFont.truetype("msyh.ttc", 11)
    except Exception:
        pass

    if font_title:
        draw.text((pad, 14), "Flork 像素桌宠 · Stone Cutting (切石头) 40 帧完整动作序列看板", fill=(248, 250, 252, 255), font=font_title)
    else:
        draw.text((pad, 14), "Flork Pixel Pet: Stone Cutting 40-Frame Animation Storyboard", fill=(248, 250, 252, 255))

    frame_labels = [
        "F01:待机审视", "F02:侧头回看", "F03:后倾探身", "F04:下潜深探", "F05:摸机接触",
        "F06:用力提气", "F07:托出桌后", "F08:重物抱胸", "F09:前移转向", "F10:前倾下送",
        "F11:悬空待落", "F12:触桌前夕", "F13:砸桌冲击", "F14:长桌回弹", "F15:震颤沉定",
        "F16:上手准备", "F17:滑石推进", "F18:卡入导槽", "F19:对准切线", "F20:神态转换",
        "F21:认真舔唇", "F22:开机启动", "F23:锯片飞旋", "F24:碎屑初起", "F25:深入切割",
        "F26:飞屑高潮", "F27:碎屑下落", "F28:即将切透", "F29:切断断开", "F30:关机收势",
        "F31:碎屑沉定", "F32:松手机身", "F33:取出切石", "F34:惊喜初探", "F35:翻转朝前",
        "F36:端石至胸", "F37:绿光荧起", "F38:高光闪烁", "F39:星芒微烁", "F40:微笑定格"
    ]

    for idx, (frame_im, lbl) in enumerate(zip(frames, frame_labels)):
        r = idx // cols
        c = idx % cols
        x = pad + c * (card_w + pad)
        y = 50 + pad + r * (card_h + pad)

        draw.rectangle([x, y, x + card_w, y + card_h], fill=(30, 41, 59, 255), outline=(51, 65, 85, 255), width=1)
        sb.alpha_composite(frame_im, (x, y))

        is_key = (idx + 1) in [1, 5, 8, 11, 13, 18, 21, 26, 33, 38]
        col_lbl = (56, 189, 248, 255) if is_key else (203, 213, 225, 255)
        tag = " [KEY]" if is_key else ""
        if font_lbl:
            draw.text((x + 6, y + CANVAS_H + 3), lbl + tag, fill=col_lbl, font=font_lbl)
        else:
            draw.text((x + 6, y + CANVAS_H + 3), lbl + tag, fill=col_lbl)

    sb.save(out_path_1x)
    sb_4x = sb.resize((sb.width * 4, sb.height * 4), Image.Resampling.NEAREST)
    sb_4x.save(out_path_4x)

def build_spritesheet(frames: list, out_png: str, out_json: str):
    """Build Godot-ready Spritesheet (8 cols x 5 rows = 40 frames, 1920x700 px)."""
    cols = 8
    rows = 5
    sheet_w = cols * CANVAS_W
    sheet_h = rows * CANVAS_H

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))
    metadata = {
        "name": "stone_cutting",
        "format": "RGBA",
        "frame_width": CANVAS_W,
        "frame_height": CANVAS_H,
        "columns": cols,
        "rows": rows,
        "total_frames": len(frames),
        "fps": 8,
        "frames": []
    }

    for idx, f_im in enumerate(frames):
        c = idx % cols
        r = idx // cols
        x = c * CANVAS_W
        y = r * CANVAS_H
        sheet.alpha_composite(f_im, (x, y))

        dur = 125
        if (idx + 1) == 1:
            dur = 500
        elif (idx + 1) == 13:
            dur = 300
        elif (idx + 1) in (21, 26):
            dur = 400
        elif (idx + 1) == 38:
            dur = 800
        elif (idx + 1) == 40:
            dur = 600

        metadata["frames"].append({
            "index": idx + 1,
            "name": f"frame_{idx+1:02d}",
            "rect": {"x": x, "y": y, "w": CANVAS_W, "h": CANVAS_H},
            "duration_ms": dur
        })

    sheet.save(out_png)
    with open(out_json, "w", encoding="utf-8") as fp:
        json.dump(metadata, fp, indent=2, ensure_ascii=False)

def build_animated_gif(frames: list, out_path: str):
    """Build calibrated animated GIF for full 40 frames preview."""
    scaled_frames = [f.resize((CANVAS_W * 2, CANVAS_H * 2), Image.Resampling.NEAREST).convert("RGBA") for f in frames]
    p_frames = []
    for sf in scaled_frames:
        bg = Image.new("RGB", sf.size, (15, 23, 42))
        bg.paste(sf, mask=sf.split()[3])
        p_frames.append(bg.convert("P", palette=Image.Palette.ADAPTIVE))

    durations = []
    for idx in range(1, 41):
        if idx == 1:
            durations.append(500)
        elif idx == 13:
            durations.append(300)
        elif idx in (21, 26):
            durations.append(400)
        elif idx == 38:
            durations.append(800)
        elif idx == 40:
            durations.append(600)
        else:
            durations.append(125)

    p_frames[0].save(
        out_path,
        save_all=True,
        append_images=p_frames[1:],
        duration=durations,
        loop=0,
        optimize=True
    )

# ---------------- Main Execution ----------------

def main():
    print("====================================================================")
    print("  Flork Pixel Pet: Stone Cutting 40-Frame Animation Suite Builder   ")
    print("====================================================================")

    frames = []
    for i in range(1, 41):
        f_im = render_frame_to_image(i)
        f_path = os.path.join(FRAMES_DIR, f"frame_{i:02d}.png")
        f_im.save(f_path)
        frames.append(f_im)
        is_key = i in [1, 5, 8, 11, 13, 18, 21, 26, 33, 38]
        tag = " [KEYFRAME 100% MATCH]" if is_key else " [INTERMEDIATE]"
        print(f"  [OK] Rendered frame_{i:02d}.png (240x140 RGBA){tag}")

    # Generate Storyboards (1X & 4X)
    out_sb_1x = os.path.join(PREVIEWS_DIR, "STORYBOARD_40_FRAMES_1x.png")
    out_sb_4x = os.path.join(PREVIEWS_DIR, "STORYBOARD_40_FRAMES.png")
    build_full_storyboard(frames, out_sb_1x, out_sb_4x)
    print(f"  [OK] Saved Storyboard: {out_sb_4x}")

    # Generate Spritesheet
    out_sheet_png = os.path.join(SHEETS_DIR, "stone_cutting_sheet.png")
    out_sheet_json = os.path.join(SHEETS_DIR, "stone_cutting_sheet.json")
    build_spritesheet(frames, out_sheet_png, out_sheet_json)
    print(f"  [OK] Saved Godot Spritesheet: {out_sheet_png}")

    # Generate Animated GIF
    out_gif = os.path.join(PREVIEWS_DIR, "STONE_CUTTING_FULL_PREVIEW.gif")
    build_animated_gif(frames, out_gif)
    print(f"  [OK] Saved Animated GIF: {out_gif}")

    print("\nFull 40-Frame Animation Suite Generated Successfully!")

if __name__ == "__main__":
    main()
