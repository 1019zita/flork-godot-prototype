"""
tools/build_jade_catalog.py
建立 10 种切石结果分支资产映射图谱 JADE_RESULT_ASSET_CATALOG.png
并生成 docs/JADE_RESULT_MAPPING.md
"""

import json
import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")
GEM_DIR = ROOT / "assets/gems"
BUBBLE_DIR = ROOT / "assets/dialogue_bubbles"

JADE_BRANCHES = [
    {
        "id": "imperial_round",
        "name": "帝王绿精品明料",
        "tier": "rare",
        "tier_cn": "稀有·精品",
        "cut_type": "single_round_face",
        "material": "imperial_jade",
        "raw_stone": "rough_stones/raw_round_egg.png",
        "mid_cut": "rough_stones/cut_half_hinged_green.png",
        "showcase_gem": "rough_stones/split_face_showpiece.png",
        "bubble": "bubble_wow.png",
        "expression": "happy",
        "weight": 10.0,
        "desc": "高饱和艳阳帝王绿，圆润规整大切面，肉质纯净起莹光",
    },
    {
        "id": "icy_slice",
        "name": "高冰飘花薄切片",
        "tier": "great",
        "tier_cn": "优秀·高冰",
        "cut_type": "thin_translucent_slice",
        "material": "icy_floating_flower",
        "raw_stone": "rough_stones/raw_flat_elongated.png",
        "mid_cut": "rough_stones/cut_half_icy_white.png",
        "showcase_gem": "processed_stones/proc_cut_single_slab.png",
        "bubble": "bubble_nice_cut.png",
        "expression": "smug",
        "weight": 14.0,
        "desc": "通透如冰，清亮底色伴随天然翠绿飘花，薄片晶莹",
    },
    {
        "id": "split_pair",
        "name": "对半满绿双切块",
        "tier": "great",
        "tier_cn": "优秀·对半",
        "cut_type": "dual_split_pair",
        "material": "vivid_green_core",
        "raw_stone": "rough_stones/raw_medium_block.png",
        "mid_cut": "rough_stones/cut_half_hinged_green.png",
        "showcase_gem": "rough_stones/split_pair_imperial_green.png",
        "bubble": "bubble_opened_green.png",
        "expression": "laughing",
        "weight": 14.0,
        "desc": "一刀正中剖开，左右双瓣皆见饱满绿肉，分量十足",
    },
    {
        "id": "windowed_good",
        "name": "开窗见绿俏色石",
        "tier": "good",
        "tier_cn": "良好·开窗",
        "cut_type": "bevel_window_cut",
        "material": "windowed_green",
        "raw_stone": "rough_stones/raw_angular_crest.png",
        "mid_cut": "rough_stones/win_small_peek.png",
        "showcase_gem": "rough_stones/win_big_imperial.png",
        "bubble": "bubble_looks_good.png",
        "expression": "talking",
        "weight": 16.0,
        "desc": "厚实砂皮局部开窗，探出鲜艳阳绿玉肉，赌石大涨",
    },
    {
        "id": "dud_plain",
        "name": "白灰普通废石料",
        "tier": "common",
        "tier_cn": "普通·切废",
        "cut_type": "dry_split_dud",
        "material": "plain_gray_rock",
        "raw_stone": "rough_stones/raw_angular_crest.png",
        "mid_cut": "rough_stones/raw_small_pebble.png",
        "showcase_gem": "rough_stones/split_pair_dud_gray.png",
        "bubble": "bubble_no_luck.png",
        "expression": "disappointed",
        "weight": 12.0,
        "desc": "灰白干瘪，裂隙无肉，赌垮切废石，典型垫底料",
    },
    {
        "id": "white_mist_jade",
        "name": "白雾半透温润玉",
        "tier": "good",
        "tier_cn": "良好·白雾",
        "cut_type": "soft_cushion_cut",
        "material": "white_mist_jade",
        "raw_stone": "rough_stones/raw_round_egg.png",
        "mid_cut": "rough_stones/cut_half_icy_white.png",
        "showcase_gem": "processed_stones/proc_white_mist_jade.png",
        "bubble": "bubble_checking.png",
        "expression": "neutral_closed",
        "weight": 12.0,
        "desc": "白雾层浓郁纯净，玉质细腻温润如羊脂，淡雅含蓄",
    },
    {
        "id": "spring_floating_flower",
        "name": "春彩飘花方料",
        "tier": "great",
        "tier_cn": "优秀·春彩",
        "cut_type": "cubic_block_cut",
        "material": "pastel_spring_flower",
        "raw_stone": "rough_stones/raw_flat_elongated.png",
        "mid_cut": "rough_stones/split_pair_light_spring.png",
        "showcase_gem": "processed_stones/proc_pastel_spring_cube.png",
        "bubble": "bubble_wow.png",
        "expression": "happy",
        "weight": 10.0,
        "desc": "浅紫春底与翠绿相间，自然融晕，方正牌料胚",
    },
    {
        "id": "deep_oldmine",
        "name": "深色老坑浓绿料",
        "tier": "rare",
        "tier_cn": "稀有·老坑",
        "cut_type": "solid_ingot_block",
        "material": "deep_oldmine_jade",
        "raw_stone": "rough_stones/cut_half_wedge_dark.png",
        "mid_cut": "rough_stones/cut_half_wedge_dark.png",
        "showcase_gem": "processed_stones/proc_deep_oldmine_block.png",
        "bubble": "bubble_opened_green.png",
        "expression": "smug",
        "weight": 8.0,
        "desc": "老坑种水深邃厚重，墨翠青绿胶感沉淀，油脂光泽足",
    },
    {
        "id": "multifacet_prism",
        "name": "多面几何棱晶料",
        "tier": "rare",
        "tier_cn": "稀有·棱晶",
        "cut_type": "multifacet_gem_cut",
        "material": "crystal_multifacet",
        "raw_stone": "rough_stones/raw_medium_block.png",
        "mid_cut": "rough_stones/split_face_showpiece.png",
        "showcase_gem": "processed_stones/proc_cut_multifacet_block.png",
        "bubble": "bubble_wow.png",
        "expression": "shocked",
        "weight": 8.0,
        "desc": "多棱面精密研磨，折射强烈高光，现代宝石切工典范",
    },
    {
        "id": "cracked_mixed",
        "name": "裂纹杂色瑕疵料",
        "tier": "common",
        "tier_cn": "普通·带裂",
        "cut_type": "moss_broke_split",
        "material": "cracked_moss_rock",
        "raw_stone": "rough_stones/cut_half_wedge_dark.png",
        "mid_cut": "rough_stones/scrap_crust_chips.png",
        "showcase_gem": "rough_stones/cut_half_moss_broke.png",
        "bubble": "bubble_oops.png",
        "expression": "worried",
        "weight": 16.0,
        "desc": "局部有微翠但深裂横贯，黑癣杂质混生，惋惜之作",
    },
]

def generate_catalog_image():
    font_path = r"C:\Windows\Fonts\msyh.ttc"
    font_title = ImageFont.truetype(font_path, 20)
    font_sub = ImageFont.truetype(font_path, 13)
    font_h = ImageFont.truetype(font_path, 13)
    font_t = ImageFont.truetype(font_path, 12)
    font_s = ImageFont.truetype(font_path, 11)

    card_w = 980
    row_h = 76
    header_h = 90
    margin = 24
    total_h = header_h + margin + len(JADE_BRANCHES) * row_h + margin + 40

    img = Image.new("RGBA", (card_w, total_h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    # 标题栏
    draw.rectangle([0, 0, card_w, header_h], fill=(24, 24, 27, 255))
    draw.text((margin, 16), "FLORK STONE CUTTING V3 — 10 大展示结果分支资产总览", fill=(255, 255, 255, 255), font=font_title)
    draw.text((margin, 46), "形态演化：原石 (Raw) -> 切割中态 (Mid-Cut) -> 最终成品 (Showcase Gem) | 结合气泡与专属表情", fill=(203, 213, 225, 255), font=font_sub)
    draw.text((margin, 66), "规范：每种结果视觉显著不同，严格基于 Phase A1.5 正式玉石资产，Godot 侧统一抽样", fill=(148, 163, 184, 255), font=font_s)

    # 表头
    head_y = header_h + 12
    draw.rectangle([margin, head_y, card_w - margin, head_y + 30], fill=(241, 245, 249, 255), outline=(226, 232, 240, 255))
    draw.text((margin + 12, head_y + 6), "#", fill=(71, 85, 105, 255), font=font_h)
    draw.text((margin + 44, head_y + 6), "分支 ID / 品级", fill=(71, 85, 105, 255), font=font_h)
    draw.text((margin + 220, head_y + 6), "演化阶段 (原石 -> 切割中 -> 成品)", fill=(71, 85, 105, 255), font=font_h)
    draw.text((margin + 480, head_y + 6), "配对气泡", fill=(71, 85, 105, 255), font=font_h)
    draw.text((margin + 580, head_y + 6), "表情状态", fill=(71, 85, 105, 255), font=font_h)
    draw.text((margin + 670, head_y + 6), "默认权重", fill=(71, 85, 105, 255), font=font_h)
    draw.text((margin + 740, head_y + 6), "视觉特征与切口描述", fill=(71, 85, 105, 255), font=font_h)

    curr_y = head_y + 34
    for idx, b in enumerate(JADE_BRANCHES):
        bg_col = (255, 255, 255, 255) if idx % 2 == 0 else (248, 250, 252, 255)
        draw.rectangle([margin, curr_y, card_w - margin, curr_y + row_h], fill=bg_col, outline=(226, 232, 240, 255))

        # 序号
        draw.text((margin + 12, curr_y + 26), f"{idx+1:02d}", fill=(100, 116, 139, 255), font=font_t)

        # 名称 & ID
        draw.text((margin + 44, curr_y + 16), b["name"], fill=(24, 24, 27, 255), font=font_t)
        tier_color = {
            "rare": (180, 83, 9, 255),
            "great": (21, 128, 61, 255),
            "good": (30, 64, 175, 255),
            "common": (100, 116, 139, 255),
        }.get(b["tier"], (24, 24, 27, 255))
        draw.text((margin + 44, curr_y + 38), f"{b['id']} · {b['tier_cn']}", fill=tier_color, font=font_s)

        # 演进图贴入：原石 -> 箭头 -> 切割中 -> 箭头 -> 成品
        raw_p = GEM_DIR / b["raw_stone"]
        mid_p = GEM_DIR / b["mid_cut"]
        gem_p = GEM_DIR / b["showcase_gem"]

        def paste_scaled(p: pathlib.Path, center_x: int, center_y: int, max_s=42):
            if p.exists():
                im = Image.open(p).convert("RGBA")
                # 保持像素整数倍或保持比例缩放
                scale = min(max_s / im.width, max_s / im.height)
                nw = max(1, int(im.width * scale))
                nh = max(1, int(im.height * scale))
                resized = im.resize((nw, nh), Image.Resampling.NEAREST)
                img.alpha_composite(resized, (center_x - nw // 2, center_y - nh // 2))

        evolve_base_x = margin + 250
        paste_scaled(raw_p, evolve_base_x, curr_y + 38)
        draw.text((evolve_base_x + 30, curr_y + 28), "->", fill=(148, 163, 184, 255), font=font_s)
        paste_scaled(mid_p, evolve_base_x + 70, curr_y + 38)
        draw.text((evolve_base_x + 100, curr_y + 28), "->", fill=(148, 163, 184, 255), font=font_s)
        paste_scaled(gem_p, evolve_base_x + 150, curr_y + 38, max_s=46)

        # 气泡
        bub_p = BUBBLE_DIR / b["bubble"]
        paste_scaled(bub_p, margin + 510, curr_y + 38, max_s=48)

        # 表情
        draw.text((margin + 580, curr_y + 28), b["expression"], fill=(30, 41, 59, 255), font=font_s)

        # 权重
        draw.text((margin + 680, curr_y + 28), f"{b['weight']:.1f}%", fill=(71, 85, 105, 255), font=font_t)

        # 描述
        draw.text((margin + 740, curr_y + 28), b["desc"], fill=(71, 85, 105, 255), font=font_s)

        curr_y += row_h

    # 底部说明
    draw.text((margin, curr_y + 12), "说明：权重由 Godot 控制器统一管理（总权重 120.0），支持运行时动态调节与固定指定分支调试。", fill=(100, 116, 139, 255), font=font_s)

    out_paths = [
        ROOT / "docs/screenshots/v3/JADE_RESULT_ASSET_CATALOG.png",
        ROOT / "docs/JADE_RESULT_ASSET_CATALOG.png"
    ]
    for op in out_paths:
        op.parent.mkdir(parents=True, exist_ok=True)
        img.save(op)
        print(f"Saved Jade Result Catalog to {op} ({img.size})")

def generate_mapping_markdown():
    lines = [
        "# Stone Cutting V3 — 10 大展示结果分支资产映射说明文档",
        "",
        "> **总览图**：[`docs/screenshots/v3/JADE_RESULT_ASSET_CATALOG.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/v3/JADE_RESULT_ASSET_CATALOG.png)",
        "",
        "## 一、10 大展示分支规范定义表",
        "",
        "| # | 分支 ID (`result_id`) | 中文名称 | 品级 (`tier`) | 切口类型 (`cut_type`) | 材质代码 (`material_type`) | 默认权重 | 对应原石 | 展示成品 | 专属气泡 | 专属表情 |",
        "|---|---|---|---|---|---|---:|---|---|---|---|",
    ]
    for idx, b in enumerate(JADE_BRANCHES):
        raw_name = pathlib.Path(b["raw_stone"]).name
        gem_name = pathlib.Path(b["showcase_gem"]).name
        lines.append(f"| {idx+1} | `{b['id']}` | **{b['name']}** | `{b['tier']}` | `{b['cut_type']}` | `{b['material']}` | {b['weight']:.1f} | `{raw_name}` | `{gem_name}` | `{b['bubble']}` | `{b['expression']}` |")

    lines.extend([
        "",
        "## 二、视觉差异化保障机制",
        "",
        "1. **绝非改色凑数**：每一种结果均对应专门制作的几何网格与切口形态，如单切面、高冰透薄切片、双对半双块、开窗厚皮、干裂废石、圆润白雾、春彩方块、老坑油性厚块、多面折射棱晶与裂纹杂色残料。",
        "2. **形态演变连续**：原石外形与切开后的石头具备严格的几何关联，如圆润原石切出圆润明料/白雾，扁平原石切出薄片/春彩，厚块原石对半剖开为双切块等。",
        "3. **概率与资产解耦**：以上权重仅为 Godot 默认建议值（Suggested Weight），由 Godot 控制器统一进行动态随机抽样，素材图与 manifest 不写死任何抽样概率。",
        "",
        "## 三、目录与命名规范",
        "",
        "V3 的 10 个独立展示动画目录一律命名为：",
        "- `assets/animations/stone_cutting_v3_showcase_<result_id>/`",
        "每个分支包含 12 帧独立绘制的序列帧 (`F001.png` ~ `F012.png`)、`manifest.json` 与 `preview.gif`，结尾完全收敛至统一归位姿势，平滑衔接 `stone_cutting_v3_return`。",
    ])

    out_md = ROOT / "docs/JADE_RESULT_MAPPING.md"
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved Jade Result Mapping Doc to {out_md}")

if __name__ == "__main__":
    generate_catalog_image()
    generate_mapping_markdown()
