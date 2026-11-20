"""Build the stone-inspection key-pose prototypes and audit sheets.

This is a preview-only generator. It imports the existing V3 layer renderer for
the locked Flork proportions and scene coordinates, then composes new pose
layers without touching any frozen animation directory or source asset.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools"
PREVIEW_DIR = ROOT / "assets" / "animations" / "stone_inspection_preview"
LAYER_DIR = PREVIEW_DIR / "layers"
DOC_PREVIEW_DIR = ROOT / "docs" / "animations" / "previews"

sys.path.insert(0, str(TOOLS_DIR))
import build_stone_cutting_v3 as v3  # noqa: E402


CANVAS = (480, 280)
TRANSPARENT = (0, 0, 0, 0)
INK = (24, 24, 27, 255)
BEAM = (214, 251, 232, 255)
BEAM_SHADE = (130, 220, 185, 255)
WINDOW_GREEN = (34, 197, 94, 255)
WINDOW_LIGHT = (187, 247, 208, 255)
WARM = (245, 158, 11, 255)


def blank() -> Image.Image:
    return Image.new("RGBA", CANVAS, TRANSPARENT)


def hard_alpha(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = pixels[x, y]
            if a < 128:
                pixels[x, y] = (0, 0, 0, 0)
            else:
                pixels[x, y] = (r, g, b, 255)
    return image


def scaled_asset(relative: str, factor: int = 2) -> Image.Image:
    image = Image.open(ROOT / relative).convert("RGBA")
    return image.resize((image.width * factor, image.height * factor), Image.Resampling.NEAREST)


def scaled_stone(relative: str = "assets/gems/rough_stones/win_small_peek.png") -> Image.Image:
    image = Image.open(ROOT / relative).convert("RGBA")
    return image.resize((int(round(image.width * 1.35)), int(round(image.height * 1.35))), Image.Resampling.NEAREST)


def inspection_stone_variant() -> Image.Image:
    """A pose-only orientation variant with the window moving to the upper-left."""
    image = scaled_stone()
    draw = ImageDraw.Draw(image)
    draw.rectangle((19, 13, 28, 19), fill=(21, 128, 61, 255))
    draw.rectangle((21, 12, 27, 15), fill=WINDOW_GREEN)
    draw.rectangle((23, 12, 26, 13), fill=WINDOW_LIGHT)
    draw.rectangle((18, 20, 25, 22), fill=(58, 60, 68, 255))
    return image


def scaled_fx(relative: str, factor: int = 2) -> Image.Image:
    return scaled_asset(relative, factor)


def draw_beam(fx: Image.Image, origin: tuple[int, int], target: tuple[int, int], spread: int = 12) -> None:
    draw = ImageDraw.Draw(fx)
    ox, oy = origin
    tx, ty = target
    dx = tx - ox
    dy = ty - oy
    length = max(1, math.hypot(dx, dy))
    nx = -dy / length
    ny = dx / length
    p1 = (int(tx + nx * spread), int(ty + ny * spread))
    p2 = (int(tx - nx * spread), int(ty - ny * spread))
    draw.polygon([(ox, oy), p1, p2], fill=(BEAM_SHADE[0], BEAM_SHADE[1], BEAM_SHADE[2], 80))
    draw.line((ox, oy, tx, ty), fill=BEAM, width=2)
    draw.line((ox + int(nx * 4), oy + int(ny * 4), tx + int(nx * 4), ty + int(ny * 4)), fill=BEAM_SHADE, width=1)


def draw_contact_marker(fx: Image.Image, position: tuple[int, int]) -> None:
    draw = ImageDraw.Draw(fx)
    x, y = position
    draw.rectangle((x - 2, y, x + 2, y + 1), fill=WINDOW_LIGHT)
    draw.rectangle((x - 1, y - 2, x + 1, y + 3), fill=WINDOW_GREEN)


def compose_scene(
    layers: dict[str, Image.Image],
    stone: Image.Image | None,
    stone_pos: tuple[int, int] | None,
    table_props: Image.Image,
    rear_props: Image.Image,
    fx: Image.Image,
) -> Image.Image:
    frame = blank()
    frame.alpha_composite(v3.img_stool_2x, v3.STOOL_POS)
    frame.alpha_composite(layers["legs"])
    frame.alpha_composite(layers["body"])
    frame.alpha_composite(rear_props)

    scene = blank()
    scene.alpha_composite(v3.img_table_wood_2x, v3.TABLE_POS)
    scene.alpha_composite(v3.img_table_runner_2x, v3.TABLE_POS)
    scene.alpha_composite(v3.img_sign, v3.SIGN_POS)
    frame.alpha_composite(scene)
    frame.alpha_composite(table_props)
    if stone is not None and stone_pos is not None:
        frame.alpha_composite(stone, stone_pos)
    frame.alpha_composite(layers["arms_fg"])
    frame.alpha_composite(fx)
    return hard_alpha(frame)


def pose_layers(
    expression: str,
    arm_l_target: tuple[int, int] | None = None,
    arm_r_target: tuple[int, int] | None = None,
    crouch: int = 0,
) -> dict[str, Image.Image]:
    rendered = v3.render_character_layers(
        expr_id=expression,
        crouch_y=crouch,
        arm_l_pose="custom" if arm_l_target else "down",
        arm_r_pose="custom" if arm_r_target else "down",
        arm_l_target=arm_l_target,
        arm_r_target=arm_r_target,
    )
    return {key: hard_alpha(value) for key, value in rendered.items()}


def pose_prop_layer(
    stone: Image.Image | None = None,
    stone_pos: tuple[int, int] | None = None,
    flashlight_pos: tuple[int, int] | None = None,
    magnifier_pos: tuple[int, int] | None = None,
    flashlight_rear: bool = False,
    magnifier_rear: bool = False,
) -> tuple[Image.Image, Image.Image]:
    table_props = blank()
    rear_props = blank()
    if stone is not None and stone_pos is not None:
        table_props.alpha_composite(stone, stone_pos)
    if flashlight_pos is not None:
        target = rear_props if flashlight_rear else table_props
        target.alpha_composite(scaled_asset("assets/props/prop_flashlight.png"), flashlight_pos)
    if magnifier_pos is not None:
        target = rear_props if magnifier_rear else table_props
        target.alpha_composite(scaled_asset("assets/props/prop_magnifier.png"), magnifier_pos)
    return hard_alpha(table_props), hard_alpha(rear_props)


def pose_fx(
    beam: tuple[tuple[int, int], tuple[int, int]] | None = None,
    sparkle: tuple[int, int] | None = None,
    bubble: str | None = None,
    bubble_pos: tuple[int, int] = v3.BUBBLE_POS,
    contact: tuple[int, int] | None = None,
) -> Image.Image:
    fx = blank()
    if beam is not None:
        draw_beam(fx, beam[0], beam[1])
    if sparkle is not None:
        fx.alpha_composite(scaled_fx("assets/effects/fx_green_sparkle.png"), sparkle)
    if bubble is not None:
        bubble_image = Image.open(ROOT / bubble).convert("RGBA")
        fx.alpha_composite(bubble_image, bubble_pos)
    if contact is not None:
        draw_contact_marker(fx, contact)
    return hard_alpha(fx)


def make_pose(pose: dict[str, Any]) -> tuple[Image.Image, dict[str, Image.Image]]:
    layers = pose_layers(
        pose["expression"],
        arm_l_target=pose.get("arm_l_target"),
        arm_r_target=pose.get("arm_r_target"),
        crouch=pose.get("crouch", 0),
    )
    stone = pose.get("stone")
    if stone == "variant":
        stone_image = inspection_stone_variant()
    elif stone:
        stone_image = scaled_stone()
    else:
        stone_image = None

    table_props, rear_props = pose_prop_layer(
        stone=stone_image if pose.get("stone_on_table") else None,
        stone_pos=pose.get("stone_pos"),
        flashlight_pos=pose.get("flashlight_pos"),
        magnifier_pos=pose.get("magnifier_pos"),
        flashlight_rear=pose.get("flashlight_rear", False),
        magnifier_rear=pose.get("magnifier_rear", False),
    )
    fx = pose_fx(
        beam=pose.get("beam"),
        sparkle=pose.get("sparkle"),
        bubble=pose.get("bubble"),
        bubble_pos=pose.get("bubble_pos", v3.BUBBLE_POS),
        contact=pose.get("contact"),
    )
    frame = compose_scene(layers, None if pose.get("stone_on_table") else stone_image, pose.get("stone_held_pos"), table_props, rear_props, fx)
    layer_sources = {
        "legs": layers["legs"],
        "body": layers["body"],
        "rear_props": rear_props,
        "scene_table": _scene_layer(),
        "table_props": table_props,
        "stone_held": _single_layer(stone_image, pose.get("stone_held_pos")),
        "arms_fg": layers["arms_fg"],
        "fx": fx,
    }
    return frame, layer_sources


def _scene_layer() -> Image.Image:
    scene = blank()
    scene.alpha_composite(v3.img_table_wood_2x, v3.TABLE_POS)
    scene.alpha_composite(v3.img_table_runner_2x, v3.TABLE_POS)
    scene.alpha_composite(v3.img_sign, v3.SIGN_POS)
    return hard_alpha(scene)


def _single_layer(image: Image.Image | None, position: tuple[int, int] | None) -> Image.Image:
    layer = blank()
    if image is not None and position is not None:
        layer.alpha_composite(image, position)
    return hard_alpha(layer)


POSES: list[dict[str, Any]] = [
    {"id": "P01", "label": "Idle start", "title": "Idle 起始", "expression": "neutral_closed", "stone": "base", "stone_on_table": True, "stone_pos": (218, 110)},
    {"id": "P02", "label": "Reach flashlight", "title": "伸手取手电筒", "expression": "neutral_closed", "arm_r_target": (300, 128), "flashlight_pos": (294, 101), "flashlight_rear": True, "stone": "base", "stone_on_table": True, "stone_pos": (218, 110), "contact": (300, 128)},
    {"id": "P03", "label": "Hold flashlight", "title": "手持手电筒", "expression": "focus_smile", "arm_r_target": (304, 117), "flashlight_pos": (282, 94), "stone": "base", "stone_on_table": True, "stone_pos": (218, 110), "beam": ((286, 108), (236, 126)), "contact": (304, 117)},
    {"id": "P04", "label": "Lift stone", "title": "拿起原石", "expression": "focus_smile", "arm_l_target": (229, 126), "arm_r_target": (272, 126), "stone": "base", "stone_held_pos": (215, 91), "flashlight_pos": (300, 124)},
    {"id": "P05", "label": "Beam on stone", "title": "手电照射原石", "expression": "focus_smile", "arm_l_target": (228, 125), "arm_r_target": (303, 120), "stone": "base", "stone_held_pos": (214, 92), "flashlight_pos": (282, 101), "beam": ((286, 114), (238, 115)), "sparkle": (226, 103), "contact": (303, 120)},
    {"id": "P06", "label": "Turn stone", "title": "转动原石观察", "expression": "skeptical", "arm_l_target": (229, 127), "arm_r_target": (272, 124), "stone": "variant", "stone_held_pos": (215, 94), "flashlight_pos": (301, 124), "beam": ((312, 137), (242, 116)), "sparkle": (222, 103)},
    {"id": "P07", "label": "Swap to loupe", "title": "放下手电、拿起放大镜", "expression": "neutral_closed", "arm_r_target": (286, 126), "magnifier_pos": (284, 102), "magnifier_rear": True, "flashlight_pos": (300, 124), "stone": "base", "stone_on_table": True, "stone_pos": (218, 110), "contact": (286, 126)},
    {"id": "P08", "label": "Inspect window", "title": "放大镜检查开窗", "expression": "confused", "arm_l_target": (230, 129), "arm_r_target": (263, 124), "magnifier_pos": (240, 89), "stone": "base", "stone_on_table": True, "stone_pos": (218, 110), "contact": (263, 124)},
    {"id": "P09", "label": "Happy result", "title": "满意表情候选", "expression": "happy", "stone": "base", "stone_on_table": True, "stone_pos": (218, 110), "magnifier_pos": (286, 124), "flashlight_pos": (304, 124), "bubble": "assets/dialogue_bubbles/bubble_looks_good.png", "sparkle": (226, 103)},
    {"id": "P10", "label": "Return to idle", "title": "工具归位并恢复 Idle", "expression": "neutral_closed", "stone": "base", "stone_on_table": True, "stone_pos": (218, 110), "flashlight_pos": (294, 104), "flashlight_rear": True, "magnifier_pos": (326, 104), "magnifier_rear": True},
]


def default_font() -> ImageFont.ImageFont:
    return ImageFont.load_default()


def save_hard(image: Image.Image, path: Path) -> None:
    image = hard_alpha(image)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def make_contact_sheet(items: list[tuple[str, Image.Image]], path: Path, columns: int, cell_size: tuple[int, int], title: str) -> None:
    cell_w, cell_h = cell_size
    rows = math.ceil(len(items) / columns)
    sheet = Image.new("RGBA", (columns * cell_w, 42 + rows * cell_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), title, fill=(245, 248, 250, 255), font=default_font())
    for index, (label, image) in enumerate(items):
        x = (index % columns) * cell_w
        y = 42 + (index // columns) * cell_h
        draw.rectangle((x + 8, y + 8, x + cell_w - 8, y + cell_h - 8), outline=(78, 90, 108, 255), width=1)
        thumb = image.resize((240, 140), Image.Resampling.NEAREST)
        sheet.alpha_composite(thumb, (x + (cell_w - 240) // 2, y + 20))
        draw.text((x + 16, y + 124), label, fill=(235, 239, 245, 255), font=default_font())
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)


def make_hand_detail(pose_images: dict[str, Image.Image]) -> None:
    regions = [
        ("P03 flashlight grip", pose_images["P03"], (260, 80, 350, 145)),
        ("P05 stone + beam contact", pose_images["P05"], (195, 78, 330, 150)),
        ("P08 magnifier + window", pose_images["P08"], (205, 72, 315, 155)),
    ]
    sheet = Image.new("RGBA", (1050, 360), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 14), "STONE INSPECTION HAND / PROP CONTACT", fill=(245, 248, 250, 255), font=default_font())
    for i, (label, image, box) in enumerate(regions):
        crop = image.crop(box).resize((320, 240), Image.Resampling.NEAREST)
        x = 20 + i * 345
        sheet.alpha_composite(crop, (x, 54))
        draw.text((x, 316), label, fill=(230, 235, 242, 255), font=default_font())
    sheet.save(DOC_PREVIEW_DIR / "stone_inspection_hand_detail.png")


def make_occlusion_sheet(pose_images: dict[str, Image.Image]) -> None:
    sheet = Image.new("RGBA", (960, 420), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 14), "STONE INSPECTION OCCLUSION CHECK", fill=(245, 248, 250, 255), font=default_font())
    for i, pid in enumerate(("P02", "P04", "P07")):
        x = 20 + i * 315
        thumb = pose_images[pid].resize((240, 140), Image.Resampling.NEAREST)
        sheet.alpha_composite(thumb, (x, 58))
        draw.text((x, 212), f"{pid} · {next(p['title'] for p in POSES if p['id'] == pid)}", fill=(235, 239, 245, 255), font=default_font())
        lines = ["Layer 1 rear props", "Layer 5 table / cloth", "Layer 7 stone / tool", "Layer 8 hand in front"]
        for j, text in enumerate(lines):
            draw.text((x, 238 + j * 16), text, fill=(160, 215, 190, 255), font=default_font())
    sheet.save(DOC_PREVIEW_DIR / "stone_inspection_occlusion.png")


def make_storyboard_sheet(pose_images: dict[str, Image.Image]) -> None:
    cell_w, cell_h = 300, 195
    sheet = Image.new("RGBA", (5 * cell_w, 42 + 2 * cell_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "STONE INSPECTION STORYBOARD · 10 KEY POSES", fill=(245, 248, 250, 255), font=default_font())
    for index, pose in enumerate(POSES):
        row, col = divmod(index, 5)
        x = col * cell_w
        y = 42 + row * cell_h
        draw.rectangle((x + 8, y + 8, x + cell_w - 8, y + cell_h - 8), outline=(78, 90, 108, 255), width=1)
        thumb = pose_images[pose["id"]].resize((240, 140), Image.Resampling.NEAREST)
        sheet.alpha_composite(thumb, (x + 30, y + 20))
        draw.text((x + 16, y + 164), f"{pose['id']} {pose.get('label', pose['title'])}", fill=(235, 239, 245, 255), font=default_font())

    arrow_color = (246, 213, 123, 255)
    for index in range(9):
        row, col = divmod(index, 5)
        x = col * cell_w + cell_w - 30
        y = 42 + row * cell_h + 96
        if index == 4:
            draw.line((2 * cell_w + 150, y, 2 * cell_w + 150, y + 26), fill=arrow_color, width=2)
            draw.line((2 * cell_w + 145, y + 20, 2 * cell_w + 150, y + 26), fill=arrow_color, width=2)
            draw.line((2 * cell_w + 155, y + 20, 2 * cell_w + 150, y + 26), fill=arrow_color, width=2)
        else:
            draw.line((x, y, x + 20, y), fill=arrow_color, width=2)
            draw.line((x + 14, y - 5, x + 20, y), fill=arrow_color, width=2)
            draw.line((x + 14, y + 5, x + 20, y), fill=arrow_color, width=2)
    sheet.save(DOC_PREVIEW_DIR / "stone_inspection_storyboard.png")


def make_expression_options(pose_images: dict[str, Image.Image]) -> None:
    alternate_pose = next(p for p in POSES if p["id"] == "P09").copy()
    alternate_pose["expression"] = "confused"
    alternate_pose["bubble"] = None
    alternate_pose["sparkle"] = None
    alternate_image, _ = make_pose(alternate_pose)
    sheet = Image.new("RGBA", (660, 230), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "P09 EXPRESSION CANDIDATES", fill=(245, 248, 250, 255), font=default_font())
    for i, (label, image) in enumerate((("happy · primary", pose_images["P09"]), ("confused · alternate", alternate_image))):
        thumb = image.resize((300, 175), Image.Resampling.NEAREST)
        x = 18 + i * 320
        sheet.alpha_composite(thumb, (x, 40))
        draw.text((x, 214), label, fill=(230, 235, 242, 255), font=default_font())
    sheet.save(DOC_PREVIEW_DIR / "stone_inspection_expression_options.png")


def main() -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    LAYER_DIR.mkdir(parents=True, exist_ok=True)
    DOC_PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    pose_images: dict[str, Image.Image] = {}
    pose_meta: list[dict[str, Any]] = []
    for pose in POSES:
        image, layers = make_pose(pose)
        pid = pose["id"]
        pose_images[pid] = image
        save_hard(image, PREVIEW_DIR / f"{pid}.png")
        pose_layer_dir = LAYER_DIR / pid
        for layer_name, layer_image in layers.items():
            save_hard(layer_image, pose_layer_dir / f"{layer_name}.png")
        pose_meta.append({
            "id": pid,
            "title": pose["title"],
            "expression": pose["expression"],
            "stone_state": "held" if pose.get("stone_held_pos") else "table" if pose.get("stone_on_table") else "hidden",
            "stone_pos": pose.get("stone_pos") or pose.get("stone_held_pos"),
            "flashlight_pos": pose.get("flashlight_pos"),
            "magnifier_pos": pose.get("magnifier_pos"),
            "arm_l_target": pose.get("arm_l_target"),
            "arm_r_target": pose.get("arm_r_target"),
            "contact": pose.get("contact"),
            "layer_order": ["legs", "body", "rear_props", "scene_table", "table_props", "stone_held", "arms_fg", "fx"],
        })

    make_contact_sheet(
        [(f"{p['id']} {p.get('label', p['title'])}", pose_images[p["id"]]) for p in POSES],
        DOC_PREVIEW_DIR / "stone_inspection_overview.png",
        5,
        (300, 195),
        "STONE INSPECTION · 10 KEY POSE OVERVIEW",
    )
    make_hand_detail(pose_images)
    make_occlusion_sheet(pose_images)
    make_storyboard_sheet(pose_images)
    make_expression_options(pose_images)
    (PREVIEW_DIR / "pose_layers.json").write_text(json.dumps({"canvas_size": list(CANVAS), "poses": pose_meta}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"generated {len(POSES)} key poses, {len(POSES) * 8} layer sources and 5 audit sheets")


if __name__ == "__main__":
    main()
