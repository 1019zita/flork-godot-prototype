"""Generate the Phase J2-A static jade-crafting pilot assets.

The drawings deliberately use integer polygons and rectangles instead of resampling
existing files.  Existing PNGs are loaded only for the audit sheets.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
MATERIAL_DIR = ROOT / "assets" / "crafting" / "materials"
TOOL_DIR = ROOT / "assets" / "crafting" / "tools"
PREVIEW_DIR = ROOT / "docs" / "jade_crafting" / "previews"

TRANSPARENT = (0, 0, 0, 0)
INK = (24, 24, 27, 255)
STONE_DARK = (39, 39, 42, 255)
STONE_MID = (82, 84, 94, 255)
STONE_LIGHT = (168, 168, 178, 255)
GREEN_DARK = (14, 92, 46, 255)
GREEN_DEEP = (21, 128, 61, 255)
GREEN = (34, 197, 94, 255)
GREEN_LIGHT = (134, 239, 172, 255)
GREEN_PALE = (187, 247, 208, 255)
GREEN_GLINT = (240, 253, 244, 255)
DEEP_SHADOW = (4, 47, 30, 255)
DEEP_DARK = (6, 74, 42, 255)
DEEP_MID = (10, 108, 62, 255)
DEEP_GREEN = (16, 152, 92, 255)
DEEP_LIGHT = (110, 231, 183, 255)
YELLOW_SHADOW = (161, 82, 8, 255)
YELLOW_DARK = (217, 119, 6, 255)
YELLOW = (245, 158, 11, 255)
YELLOW_LIGHT = (254, 240, 138, 255)
OLIVE_DARK = (75, 96, 30, 255)
OLIVE = (112, 132, 36, 255)
YELLOW_GREEN = (183, 176, 55, 255)
VIOLET_SHADOW = (68, 22, 110, 255)
VIOLET_DARK = (107, 33, 168, 255)
VIOLET = (147, 51, 234, 255)
VIOLET_LIGHT = (192, 132, 252, 255)
METAL_DARK = (30, 41, 59, 255)
METAL = (51, 65, 85, 255)
METAL_LIGHT = (100, 116, 139, 255)
WOOD_DARK = (92, 54, 32, 255)
WOOD = (150, 92, 48, 255)
WOOD_LIGHT = (207, 137, 70, 255)
TEAL_DARK = (15, 118, 110, 255)
TEAL = (13, 148, 136, 255)
TEAL_LIGHT = (45, 212, 191, 255)


def canvas(size: tuple[int, int]) -> Image.Image:
    return Image.new("RGBA", size, TRANSPARENT)


def polygon(draw: ImageDraw.ImageDraw, points: Iterable[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
    draw.polygon(list(points), fill=color)


def rect(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], color: tuple[int, int, int, int]) -> None:
    draw.rectangle(box, fill=color)


def save_asset(image: Image.Image, path: Path) -> None:
    image = image.convert("RGBA")
    alpha_values = set(image.getchannel("A").getdata())
    if not alpha_values.issubset({0, 255}):
        raise ValueError(f"soft alpha in {path}: {sorted(alpha_values)}")
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def draw_imperial_decrust_half() -> Image.Image:
    image = canvas((34, 32))
    draw = ImageDraw.Draw(image)
    polygon(draw, [(4, 5), (26, 4), (32, 10), (31, 24), (24, 30), (8, 29), (2, 21), (2, 10)], STONE_DARK)
    polygon(draw, [(6, 5), (25, 6), (29, 10), (27, 24), (22, 27), (8, 25), (5, 19), (5, 10)], STONE_MID)
    polygon(draw, [(9, 7), (24, 7), (28, 12), (25, 23), (18, 27), (9, 23), (7, 16)], GREEN_DEEP)
    polygon(draw, [(12, 8), (23, 8), (26, 13), (20, 17), (11, 16), (8, 13)], GREEN)
    polygon(draw, [(9, 16), (17, 16), (20, 22), (17, 26), (10, 23)], GREEN_LIGHT)
    polygon(draw, [(20, 17), (26, 13), (25, 23), (20, 26), (18, 22)], GREEN_DARK)
    rect(draw, (4, 11, 6, 17), STONE_LIGHT)
    rect(draw, (6, 25, 12, 27), STONE_LIGHT)
    rect(draw, (15, 7, 20, 8), GREEN_PALE)
    rect(draw, (20, 10, 22, 11), GREEN_GLINT)
    return image


def draw_cabochon_rough() -> Image.Image:
    image = canvas((32, 28))
    draw = ImageDraw.Draw(image)
    polygon(draw, [(6, 3), (24, 3), (29, 8), (30, 17), (25, 23), (17, 26), (8, 23), (3, 17), (3, 9)], INK)
    polygon(draw, [(7, 5), (23, 5), (27, 9), (28, 16), (23, 20), (16, 23), (9, 21), (6, 16), (5, 10)], GREEN_DEEP)
    polygon(draw, [(8, 6), (21, 6), (25, 10), (20, 15), (10, 14), (7, 11)], GREEN)
    polygon(draw, [(7, 14), (12, 14), (17, 20), (15, 22), (9, 20)], GREEN_LIGHT)
    polygon(draw, [(20, 15), (26, 10), (27, 16), (22, 20), (17, 20)], GREEN_DARK)
    rect(draw, (11, 6, 16, 7), GREEN_PALE)
    rect(draw, (9, 9, 11, 10), GREEN_GLINT)
    rect(draw, (5, 15, 6, 18), STONE_MID)
    rect(draw, (24, 20, 25, 22), STONE_MID)
    return image


def draw_bangle_slab_deep() -> Image.Image:
    image = canvas((42, 26))
    draw = ImageDraw.Draw(image)
    polygon(draw, [(4, 4), (34, 3), (39, 7), (37, 21), (31, 24), (7, 23), (2, 18), (2, 8)], INK)
    polygon(draw, [(5, 6), (33, 5), (37, 8), (35, 19), (30, 22), (8, 21), (4, 17), (4, 9)], DEEP_DARK)
    polygon(draw, [(7, 7), (30, 6), (35, 9), (31, 14), (10, 14), (5, 11)], DEEP_GREEN)
    polygon(draw, [(6, 14), (31, 14), (35, 10), (34, 18), (29, 21), (9, 20)], DEEP_MID)
    polygon(draw, [(10, 8), (26, 7), (29, 10), (18, 12), (8, 11)], DEEP_LIGHT)
    rect(draw, (4, 18, 11, 20), DEEP_SHADOW)
    rect(draw, (27, 19, 33, 21), DEEP_SHADOW)
    rect(draw, (14, 6, 20, 7), (52, 211, 153, 255))
    rect(draw, (8, 12, 10, 14), (209, 250, 229, 255))
    return image


def draw_bangle_ring_rough_deep() -> Image.Image:
    image = canvas((38, 28))
    draw = ImageDraw.Draw(image)
    outer = [(5, 6), (12, 2), (27, 2), (34, 7), (36, 15), (33, 23), (26, 26), (11, 25), (4, 20), (2, 13)]
    polygon(draw, outer, INK)
    polygon(draw, [(7, 7), (13, 4), (26, 4), (32, 8), (34, 15), (31, 21), (25, 23), (12, 23), (6, 19), (4, 13)], DEEP_MID)
    polygon(draw, [(8, 7), (14, 5), (25, 5), (30, 8), (27, 11), (12, 11), (6, 14), (5, 11)], DEEP_LIGHT)
    polygon(draw, [(5, 14), (12, 11), (27, 11), (32, 8), (34, 15), (31, 21), (25, 23), (12, 23), (6, 19)], DEEP_DARK)
    inner = [(12, 10), (26, 10), (31, 14), (29, 19), (24, 21), (13, 21), (8, 18), (8, 14)]
    polygon(draw, inner, INK)
    hole = [(13, 12), (24, 12), (28, 15), (26, 18), (23, 19), (14, 19), (10, 17), (10, 15)]
    polygon(draw, hole, TRANSPARENT)
    rect(draw, (8, 11, 10, 14), DEEP_GREEN)
    rect(draw, (29, 17, 31, 20), DEEP_GREEN)
    rect(draw, (15, 5, 20, 6), (52, 211, 153, 255))
    return image


def draw_bangle_core_deep() -> Image.Image:
    image = canvas((18, 12))
    draw = ImageDraw.Draw(image)
    polygon(draw, [(4, 1), (13, 1), (16, 4), (15, 9), (12, 10), (5, 9), (1, 7), (1, 4)], INK)
    polygon(draw, [(5, 3), (12, 3), (14, 5), (13, 8), (11, 9), (6, 8), (3, 6), (3, 5)], DEEP_MID)
    polygon(draw, [(5, 3), (11, 3), (13, 5), (10, 6), (4, 6)], DEEP_LIGHT)
    polygon(draw, [(4, 6), (10, 6), (13, 5), (13, 8), (11, 9), (6, 8)], DEEP_DARK)
    rect(draw, (7, 3, 10, 4), (52, 211, 153, 255))
    return image


def draw_polishing_wheel() -> Image.Image:
    image = canvas((42, 28))
    draw = ImageDraw.Draw(image)
    rect(draw, (3, 20, 38, 25), INK)
    rect(draw, (6, 18, 35, 22), METAL)
    rect(draw, (10, 14, 30, 19), METAL_DARK)
    rect(draw, (14, 10, 28, 16), INK)
    rect(draw, (15, 9, 26, 15), TEAL_DARK)
    rect(draw, (17, 8, 24, 14), TEAL)
    rect(draw, (19, 8, 23, 9), TEAL_LIGHT)
    rect(draw, (26, 12, 30, 14), METAL_LIGHT)
    rect(draw, (31, 16, 35, 19), WOOD_DARK)
    rect(draw, (5, 23, 35, 24), METAL_LIGHT)
    rect(draw, (8, 20, 11, 21), (148, 163, 184, 255))
    return image


def draw_polishing_pad() -> Image.Image:
    image = canvas((26, 20))
    draw = ImageDraw.Draw(image)
    polygon(draw, [(5, 4), (20, 3), (24, 7), (21, 16), (16, 18), (5, 16), (2, 11)], INK)
    polygon(draw, [(6, 5), (19, 5), (22, 8), (19, 14), (15, 16), (6, 14), (4, 10)], TEAL_DARK)
    polygon(draw, [(7, 6), (18, 6), (20, 8), (16, 10), (6, 9)], TEAL_LIGHT)
    polygon(draw, [(6, 10), (16, 10), (19, 14), (15, 16), (7, 14)], (187, 247, 208, 255))
    rect(draw, (8, 5, 12, 6), (240, 253, 244, 255))
    rect(draw, (4, 10, 5, 13), TEAL)
    rect(draw, (16, 15, 18, 16), TEAL)
    return image


def draw_decrust_tool_legacy() -> Image.Image:
    image = canvas((28, 20))
    draw = ImageDraw.Draw(image)
    polygon(draw, [(3, 13), (7, 9), (16, 3), (20, 5), (12, 12), (8, 16)], INK)
    polygon(draw, [(5, 13), (8, 10), (16, 5), (19, 6), (11, 13), (8, 15)], WOOD)
    rect(draw, (9, 9, 14, 11), WOOD_LIGHT)
    polygon(draw, [(16, 3), (22, 2), (25, 4), (20, 8), (18, 7)], METAL_LIGHT)
    polygon(draw, [(22, 2), (26, 3), (24, 6), (20, 8), (20, 5)], METAL)
    rect(draw, (24, 4, 26, 5), (226, 232, 240, 255))
    rect(draw, (2, 15, 6, 16), STONE_MID)
    rect(draw, (1, 16, 3, 17), STONE_LIGHT)
    return image


def draw_decrust_tool_vA() -> Image.Image:
    """Conservative pen-shaped rotary decrusting tool with a cylindrical bit."""
    image = canvas((34, 20))
    draw = ImageDraw.Draw(image)
    polygon(draw, [(3, 14), (6, 9), (17, 4), (24, 4), (29, 7), (31, 11), (26, 14), (18, 16), (8, 18)], INK)
    polygon(draw, [(6, 13), (9, 10), (18, 6), (23, 6), (26, 8), (23, 11), (16, 13), (9, 16)], TEAL_DARK)
    polygon(draw, [(8, 10), (18, 6), (23, 6), (24, 8), (18, 10), (11, 14)], TEAL_LIGHT)
    polygon(draw, [(8, 14), (16, 12), (23, 10), (26, 8), (26, 11), (22, 13), (16, 15), (10, 17)], TEAL)
    rect(draw, (14, 9, 16, 10), (239, 68, 68, 255))
    rect(draw, (17, 8, 19, 9), (226, 232, 240, 255))
    polygon(draw, [(23, 6), (27, 6), (29, 8), (27, 12), (24, 12), (25, 9)], METAL_LIGHT)
    rect(draw, (27, 7, 30, 10), METAL)
    rect(draw, (29, 8, 31, 9), (226, 232, 240, 255))
    rect(draw, (31, 8, 32, 9), STONE_LIGHT)
    return image


def draw_decrust_tool_vB() -> Image.Image:
    """Compact tapered rotary pen with a visibly rounded abrasive head."""
    image = canvas((32, 20))
    draw = ImageDraw.Draw(image)
    polygon(draw, [(3, 14), (6, 9), (15, 5), (21, 5), (26, 8), (27, 12), (21, 15), (12, 17), (6, 17)], INK)
    polygon(draw, [(6, 13), (8, 10), (16, 7), (20, 7), (23, 9), (21, 12), (14, 14), (8, 16)], METAL_DARK)
    polygon(draw, [(8, 10), (16, 7), (20, 7), (21, 9), (16, 11), (10, 14)], METAL_LIGHT)
    polygon(draw, [(8, 14), (14, 12), (21, 10), (23, 9), (24, 11), (20, 13), (13, 16), (8, 16)], TEAL_DARK)
    rect(draw, (13, 10, 15, 11), TEAL_LIGHT)
    rect(draw, (16, 9, 18, 10), (239, 68, 68, 255))
    polygon(draw, [(21, 7), (25, 7), (28, 9), (27, 12), (23, 12), (22, 10)], METAL)
    polygon(draw, [(26, 8), (28, 8), (30, 10), (28, 13), (26, 12)], METAL_LIGHT)
    rect(draw, (28, 10, 30, 11), (226, 232, 240, 255))
    return image


def draw_decrust_tool() -> Image.Image:
    """Formal tool selection, promoted from the vA concept."""
    return draw_decrust_tool_vA()


def draw_two_tone_green_yellow_original() -> Image.Image:
    """The pre-repair concept, retained only for the comparison preview."""
    image = canvas((34, 28))
    draw = ImageDraw.Draw(image)
    polygon(draw, [(5, 4), (25, 3), (32, 8), (30, 22), (24, 26), (8, 24), (2, 17), (2, 9)], INK)
    polygon(draw, [(6, 5), (24, 5), (30, 9), (28, 20), (23, 23), (9, 22), (4, 16), (4, 10)], GREEN_DEEP)
    polygon(draw, [(7, 6), (22, 6), (27, 9), (23, 14), (10, 14), (5, 11)], GREEN_LIGHT)
    polygon(draw, [(5, 14), (11, 14), (23, 14), (28, 9), (28, 20), (22, 23), (9, 22)], GREEN_DARK)
    polygon(draw, [(21, 5), (26, 6), (30, 9), (28, 14), (25, 14), (23, 10), (20, 8)], YELLOW_SHADOW)
    polygon(draw, [(23, 5), (27, 7), (30, 9), (28, 12), (26, 12), (24, 9), (21, 7)], YELLOW)
    rect(draw, (25, 6, 27, 7), YELLOW_LIGHT)
    rect(draw, (9, 7, 13, 8), GREEN_PALE)
    rect(draw, (6, 15, 8, 18), GREEN)
    return image


def draw_two_tone_green_yellow() -> Image.Image:
    image = canvas((34, 28))
    draw = ImageDraw.Draw(image)
    polygon(draw, [(5, 4), (25, 3), (32, 8), (30, 22), (24, 26), (8, 24), (2, 17), (2, 9)], INK)
    polygon(draw, [(6, 5), (24, 5), (30, 9), (28, 20), (23, 23), (9, 22), (4, 16), (4, 10)], GREEN_DEEP)
    polygon(draw, [(7, 6), (22, 6), (27, 9), (23, 14), (10, 14), (5, 11)], GREEN_LIGHT)
    polygon(draw, [(5, 14), (11, 14), (23, 14), (28, 9), (28, 20), (22, 23), (9, 22)], GREEN_DARK)
    polygon(draw, [(30, 7), (30, 14), (28, 15), (26, 16), (24, 15), (23, 16), (21, 15), (20, 14), (18, 14), (17, 12), (19, 10), (21, 10), (23, 8), (25, 7), (28, 7)], OLIVE_DARK)
    polygon(draw, [(30, 8), (29, 12), (27, 14), (25, 14), (24, 15), (22, 13), (20, 13), (19, 12), (21, 11), (23, 10), (25, 8), (28, 8)], OLIVE)
    polygon(draw, [(29, 9), (28, 11), (26, 13), (24, 13), (23, 12), (21, 12), (22, 11), (24, 10), (26, 9)], YELLOW_GREEN)
    polygon(draw, [(30, 9), (29, 11), (27, 12), (25, 12), (25, 10), (27, 9)], YELLOW_SHADOW)
    rect(draw, (27, 9, 28, 10), YELLOW)
    rect(draw, (26, 9, 26, 9), YELLOW_LIGHT)
    rect(draw, (23, 12, 24, 13), YELLOW_DARK)
    rect(draw, (20, 11, 21, 12), (201, 183, 47, 255))
    rect(draw, (18, 9, 19, 10), GREEN_PALE)
    # Small floating inclusions echo the main vein without forming pasted-on blobs.
    rect(draw, (11, 10, 12, 11), OLIVE)
    rect(draw, (12, 10, 13, 10), YELLOW_GREEN)
    rect(draw, (12, 11, 12, 11), YELLOW_LIGHT)
    rect(draw, (8, 17, 9, 18), OLIVE_DARK)
    rect(draw, (9, 18, 10, 19), YELLOW_GREEN)
    rect(draw, (10, 18, 10, 18), YELLOW_DARK)
    rect(draw, (15, 16, 16, 17), OLIVE)
    rect(draw, (16, 16, 17, 16), YELLOW_GREEN)
    rect(draw, (25, 17, 26, 18), OLIVE)
    rect(draw, (26, 18, 27, 18), YELLOW_DARK)
    rect(draw, (9, 7, 13, 8), GREEN_PALE)
    rect(draw, (6, 15, 8, 18), GREEN)
    rect(draw, (17, 7, 19, 8), GREEN_PALE)
    return image


def draw_violet_jade_block() -> Image.Image:
    image = canvas((32, 28))
    draw = ImageDraw.Draw(image)
    polygon(draw, [(5, 4), (23, 3), (29, 8), (28, 21), (22, 25), (8, 24), (3, 18), (3, 9)], INK)
    polygon(draw, [(6, 5), (22, 5), (27, 9), (26, 19), (21, 22), (9, 22), (5, 17), (5, 10)], VIOLET_DARK)
    polygon(draw, [(7, 6), (20, 5), (25, 9), (20, 13), (9, 12), (5, 10)], VIOLET)
    polygon(draw, [(5, 13), (11, 12), (18, 16), (16, 22), (9, 21), (5, 17)], VIOLET_LIGHT)
    polygon(draw, [(20, 13), (26, 9), (26, 19), (21, 22), (17, 20), (18, 16)], VIOLET_SHADOW)
    rect(draw, (9, 6, 13, 7), (224, 184, 255, 255))
    rect(draw, (6, 10, 8, 12), (240, 216, 255, 255))
    rect(draw, (21, 15, 23, 17), (107, 33, 168, 255))
    rect(draw, (25, 19, 26, 20), (68, 22, 110, 255))
    return image


ASSET_DRAWERS = {
    "proc_imperial_decrust_half.png": (MATERIAL_DIR, draw_imperial_decrust_half),
    "proc_cabochon_rough.png": (MATERIAL_DIR, draw_cabochon_rough),
    "proc_bangle_slab_deep.png": (MATERIAL_DIR, draw_bangle_slab_deep),
    "proc_bangle_ring_rough_deep.png": (MATERIAL_DIR, draw_bangle_ring_rough_deep),
    "byprod_bangle_core_deep.png": (MATERIAL_DIR, draw_bangle_core_deep),
    "prop_polishing_wheel.png": (TOOL_DIR, draw_polishing_wheel),
    "prop_polishing_pad.png": (TOOL_DIR, draw_polishing_pad),
    "prop_decrust_tool.png": (TOOL_DIR, draw_decrust_tool),
    "proc_two_tone_green_yellow.png": (MATERIAL_DIR, draw_two_tone_green_yellow),
    "proc_violet_jade_block.png": (MATERIAL_DIR, draw_violet_jade_block),
}

OPTION_DRAWERS = {
    "prop_decrust_tool_vA.png": (TOOL_DIR, draw_decrust_tool_vA),
    "prop_decrust_tool_vB.png": (TOOL_DIR, draw_decrust_tool_vB),
}


def existing(rel: str) -> Image.Image:
    return Image.open(ROOT / rel).convert("RGBA")


def scale(image: Image.Image, factor: int) -> Image.Image:
    return image.resize((image.width * factor, image.height * factor), Image.Resampling.NEAREST)


def font() -> ImageFont.ImageFont:
    return ImageFont.load_default()


def draw_arrow(draw: ImageDraw.ImageDraw, x: int, y: int, length: int) -> None:
    draw.line((x, y, x + length, y), fill=YELLOW_LIGHT, width=2)
    draw.line((x + length - 5, y - 4, x + length, y), fill=YELLOW_LIGHT, width=2)
    draw.line((x + length - 5, y + 4, x + length, y), fill=YELLOW_LIGHT, width=2)


def tile(image: Image.Image, box: tuple[int, int], factor: int, surface: Image.Image) -> None:
    surface.alpha_composite(scale(image, factor), box)


def make_material_progression() -> None:
    surface = Image.new("RGBA", (1420, 720), (31, 35, 43, 255))
    draw = ImageDraw.Draw(surface)
    f = font()
    draw.text((24, 18), "J2A MATERIAL PROGRESSION", fill=(245, 248, 250, 255), font=f)
    draw.text((24, 38), "process-state comparison · nearest-neighbour preview", fill=(180, 190, 202, 255), font=f)

    imperial = [
        ("split_face_showpiece", existing("assets/gems/rough_stones/split_face_showpiece.png")),
        ("proc_imperial_decrust_half", existing("assets/crafting/materials/proc_imperial_decrust_half.png")),
        ("proc_vivid_emerald_ingot", existing("assets/gems/processed_stones/proc_vivid_emerald_ingot.png")),
        ("proc_cabochon_rough", existing("assets/crafting/materials/proc_cabochon_rough.png")),
        ("proc_polished_oval_preform", existing("assets/gems/processed_stones/proc_polished_oval_preform.png")),
        ("prod_cabochon_imperial", existing("assets/gems/finished_products/prod_cabochon_imperial.png")),
    ]
    bangle = [
        ("proc_deep_oldmine_block", existing("assets/gems/processed_stones/proc_deep_oldmine_block.png")),
        ("proc_bangle_slab_deep", existing("assets/crafting/materials/proc_bangle_slab_deep.png")),
        ("proc_bangle_ring_rough_deep", existing("assets/crafting/materials/proc_bangle_ring_rough_deep.png")),
        ("byprod_bangle_core_deep", existing("assets/crafting/materials/byprod_bangle_core_deep.png")),
        ("prod_bangle_deep_round", existing("assets/gems/finished_products/prod_bangle_deep_round.png")),
    ]

    def row(y: int, title: str, items: list[tuple[str, Image.Image]]) -> None:
        draw.text((24, y), title, fill=(255, 255, 255, 255), font=f)
        start_x = 38
        step = 220
        for i, (name, image) in enumerate(items):
            x = start_x + i * step
            draw.rectangle((x - 8, y + 30, x + 170, y + 170), outline=(77, 88, 105, 255), width=1)
            tile(image, (x + 60 - image.width * 4 // 2, y + 82 - image.height * 4 // 2), 4, surface)
            draw.text((x, y + 182), name, fill=(215, 221, 230, 255), font=f)
            draw.text((x, y + 195), f"{image.width}×{image.height}", fill=(142, 155, 174, 255), font=f)
            if i < len(items) - 1:
                draw_arrow(draw, x + 175, y + 100, 30)

    row(72, "Cabochon chain · exposed green increases, silhouette tightens", imperial)
    row(396, "Deep oldmine bangle chain · slab → rough ring + conserved core", bangle)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    surface.save(PREVIEW_DIR / "J2A_MATERIAL_PROGRESSION.png")


def make_tool_sheet() -> None:
    surface = Image.new("RGBA", (1240, 420), (31, 35, 43, 255))
    draw = ImageDraw.Draw(surface)
    f = font()
    draw.text((24, 18), "J2A TOOL SHEET", fill=(245, 248, 250, 255), font=f)
    draw.text((24, 38), "native pixel size shown beside locked Flork and the 128 px table span", fill=(180, 190, 202, 255), font=f)
    flork = existing("assets/characters/locked/flork_locked_idle.png")
    tools = [
        ("prop_polishing_wheel", existing("assets/crafting/tools/prop_polishing_wheel.png"), "42×28"),
        ("prop_polishing_pad", existing("assets/crafting/tools/prop_polishing_pad.png"), "26×20"),
        ("prop_decrust_tool", existing("assets/crafting/tools/prop_decrust_tool.png"), "34×20"),
    ]
    for i, (name, tool, dims) in enumerate(tools):
        x = 25 + i * 405
        draw.rectangle((x, 70, x + 380, 395), outline=(77, 88, 105, 255), width=1)
        draw.text((x + 12, 84), name, fill=(255, 255, 255, 255), font=f)
        draw.text((x + 12, 100), dims, fill=(142, 155, 174, 255), font=f)
        mini_flork = scale(flork, 1)
        surface.alpha_composite(mini_flork, (x + 15, 140))
        draw.rectangle((x + 10, 296, x + 360, 332), fill=(111, 88, 75, 255))
        draw.rectangle((x + 10, 296, x + 360, 302), fill=(186, 154, 114, 255))
        surface.alpha_composite(scale(tool, 4), (x + 220, 242 - tool.height * 2))
        draw.text((x + 15, 348), "Flork 160×160 master · table strip 128 px", fill=(215, 221, 230, 255), font=f)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    surface.save(PREVIEW_DIR / "J2A_TOOL_SHEET.png")


def make_new_material_colors() -> None:
    surface = Image.new("RGBA", (900, 470), (31, 35, 43, 255))
    draw = ImageDraw.Draw(surface)
    f = font()
    draw.text((24, 18), "J2A NEW MATERIAL COLORS", fill=(245, 248, 250, 255), font=f)
    draw.text((24, 38), "static samples only · no V3 or recipe-weight changes", fill=(180, 190, 202, 255), font=f)
    items = [
        ("proc_two_tone_green_yellow", existing("assets/crafting/materials/proc_two_tone_green_yellow.png"), "source sample"),
        ("prod_bangle_two_tone", existing("assets/gems/finished_products/prod_bangle_two_tone.png"), "related finished"),
        ("proc_violet_jade_block", existing("assets/crafting/materials/proc_violet_jade_block.png"), "source sample"),
        ("prod_round_beads_set", existing("assets/gems/finished_products/prod_round_beads_set.png"), "related finished"),
    ]
    for i, (name, image, note) in enumerate(items):
        x = 50 + (i % 2) * 420
        y = 90 + (i // 2) * 180
        draw.rectangle((x, y, x + 360, y + 142), outline=(77, 88, 105, 255), width=1)
        tile(image, (x + 180 - image.width * 5 // 2, y + 66 - image.height * 5 // 2), 5, surface)
        draw.text((x + 10, y + 112), name, fill=(230, 235, 242, 255), font=f)
        draw.text((x + 10, y + 126), note, fill=(142, 155, 174, 255), font=f)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    surface.save(PREVIEW_DIR / "J2A_NEW_MATERIAL_COLORS.png")


def make_two_tone_revision_compare() -> None:
    surface = Image.new("RGBA", (1450, 440), (31, 35, 43, 255))
    draw = ImageDraw.Draw(surface)
    f = font()
    draw.text((24, 18), "J2A TWO-TONE REVISION", fill=(245, 248, 250, 255), font=f)
    draw.text((24, 38), "old patch-like concept → blended material band + dispersed floating inclusions", fill=(180, 190, 202, 255), font=f)
    target_guide = existing("assets/gems/finished_products/prod_bangle_two_tone.png")
    guide_draw = ImageDraw.Draw(target_guide)
    guide_draw.rectangle((9, 7, 10, 7), fill=OLIVE)
    guide_draw.rectangle((10, 7, 10, 7), fill=YELLOW_GREEN)
    guide_draw.rectangle((8, 12, 9, 12), fill=OLIVE_DARK)
    guide_draw.rectangle((9, 12, 9, 13), fill=YELLOW_GREEN)
    guide_draw.rectangle((9, 18, 10, 18), fill=OLIVE)
    guide_draw.rectangle((10, 18, 10, 19), fill=YELLOW_DARK)
    guide_draw.rectangle((22, 16, 23, 16), fill=OLIVE)
    guide_draw.rectangle((23, 16, 23, 17), fill=YELLOW_GREEN)
    items = [
        ("OLD", draw_two_tone_green_yellow_original(), "isolated yellow patch"),
        ("NEW", draw_two_tone_green_yellow(), "band + floating inclusions"),
        ("TARGET REF", existing("assets/gems/finished_products/prod_bangle_two_tone.png"), "frozen finished bangle"),
        ("TARGET GUIDE", target_guide, "more dispersed yellow inclusions"),
    ]
    for i, (label, image, note) in enumerate(items):
        x = 42 + i * 350
        draw.rectangle((x, 82, x + 300, 350), outline=(77, 88, 105, 255), width=1)
        draw.text((x + 12, 96), label, fill=(255, 255, 255, 255), font=f)
        tile(image, (x + 150 - image.width * 8 // 2, 205 - image.height * 8 // 2), 8, surface)
        draw.text((x + 12, 306), note, fill=(230, 235, 242, 255), font=f)
        if i == 1:
            draw.text((x + 12, 322), "3 transition layers", fill=(142, 220, 172, 255), font=f)
            draw.text((x + 12, 338), "shared highlight + shadow", fill=(142, 220, 172, 255), font=f)
        if i == 3:
            draw.text((x + 12, 322), "preview guidance only", fill=(244, 210, 120, 255), font=f)
            draw.text((x + 12, 338), "existing product stays frozen", fill=(244, 210, 120, 255), font=f)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    surface.save(PREVIEW_DIR / "J2A_two_tone_revision_compare.png")


def make_decrust_tool_options() -> None:
    surface = Image.new("RGBA", (1240, 520), (31, 35, 43, 255))
    draw = ImageDraw.Draw(surface)
    f = font()
    draw.text((24, 18), "J2A DECRUST TOOL OPTIONS", fill=(245, 248, 250, 255), font=f)
    draw.text((24, 38), "handheld rotary pen concepts · vA has a cylindrical bit, vB a rounded abrasive head", fill=(180, 190, 202, 255), font=f)
    items = [
        ("vA", draw_decrust_tool_vA(), "steady pen grip + cylindrical bit"),
        ("vB", draw_decrust_tool_vB(), "tapered grip + rounded bit"),
        ("STONE CUTTER", existing("assets/props/prop_stone_cutter.png"), "large table machine"),
        ("POLISHING WHEEL", existing("assets/crafting/tools/prop_polishing_wheel.png"), "bench wheel"),
    ]
    for i, (label, image, note) in enumerate(items):
        x = 30 + i * 300
        draw.rectangle((x, 82, x + 270, 390), outline=(77, 88, 105, 255), width=1)
        draw.text((x + 12, 96), label, fill=(255, 255, 255, 255), font=f)
        factor = 8 if i < 2 else 5
        tile(image, (x + 135 - image.width * factor // 2, 218 - image.height * factor // 2), factor, surface)
        draw.text((x + 12, 322), note, fill=(230, 235, 242, 255), font=f)
        if i < 2:
            draw.text((x + 12, 340), "single-hand scale", fill=(142, 220, 172, 255), font=f)
            draw.text((x + 12, 356), "metal functional end", fill=(142, 220, 172, 255), font=f)
    draw.text((30, 428), "Both concepts read as small rotary dressing pens, separate from the large cutter and bench wheel.", fill=(215, 221, 230, 255), font=f)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    surface.save(PREVIEW_DIR / "J2A_decrust_tool_options.png")


def make_all_new_assets() -> None:
    surface = Image.new("RGBA", (1200, 620), (31, 35, 43, 255))
    draw = ImageDraw.Draw(surface)
    f = font()
    draw.text((24, 18), "J2A ALL NEW ASSETS", fill=(245, 248, 250, 255), font=f)
    draw.text((24, 38), "10 new transparent PNGs · native dimensions are printed below each item", fill=(180, 190, 202, 255), font=f)
    assets: list[tuple[str, Image.Image]] = []
    for filename, (directory, drawer) in ASSET_DRAWERS.items():
        assets.append((filename.removesuffix(".png"), drawer()))
    for i, (name, image) in enumerate(assets):
        x = 26 + (i % 5) * 235
        y = 78 + (i // 5) * 252
        draw.rectangle((x, y, x + 210, y + 220), outline=(77, 88, 105, 255), width=1)
        factor = 5 if max(image.size) <= 28 else 4
        tile(image, (x + 105 - image.width * factor // 2, y + 66 - image.height * factor // 2), factor, surface)
        draw.text((x + 8, y + 132), str(i + 1).zfill(2) + "  " + name, fill=(230, 235, 242, 255), font=f)
        draw.text((x + 8, y + 148), f"{image.width}×{image.height} · RGBA hard alpha", fill=(142, 155, 174, 255), font=f)
        draw.text((x + 8, y + 164), "materials" if i < 5 or i >= 8 else "tools", fill=(142, 155, 174, 255), font=f)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    surface.save(PREVIEW_DIR / "J2A_ALL_NEW_ASSETS.png")


def main() -> None:
    for filename, (directory, drawer) in ASSET_DRAWERS.items():
        save_asset(drawer(), directory / filename)
    for filename, (directory, drawer) in OPTION_DRAWERS.items():
        save_asset(drawer(), directory / filename)
    make_material_progression()
    make_tool_sheet()
    make_new_material_colors()
    make_all_new_assets()
    make_two_tone_revision_compare()
    make_decrust_tool_options()
    print(f"generated {len(ASSET_DRAWERS)} formal assets, {len(OPTION_DRAWERS)} option assets and 6 previews")


if __name__ == "__main__":
    main()
