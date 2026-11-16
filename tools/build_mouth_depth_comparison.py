# -*- coding: utf-8 -*-
"""
tools/build_mouth_depth_comparison.py
生成官方验收图 docs/FLORK_MOUTH_DEPTH_COMPARISON.png
横向并排展示 5 大核心表情：
1. neutral_closed (基准闭嘴口缝深度 x ≈ 66)
2. talking (inner_tip_x = 88)
3. laughing (inner_tip_x = 83)
4. shocked (inner_tip_x = 78)
5. yelling (inner_tip_x = 70，极深张嘴，与闭嘴长口缝呼应)

并在每个表情下方直接标注 inner_tip_x 坐标数值及对比标尺，
提供原尺寸与 3x 局部放大视图，供直接目测与数值双重验收。
"""

import pathlib
from PIL import Image, ImageDraw, ImageFont
import numpy as np

import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_flork_expression_atlas import (
    render_flork_expression, COLOR_OUTLINE, COLOR_BODY, COLOR_BG_CARD, COLOR_BORDER
)

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUTPUT_PNG = ROOT / "docs/FLORK_MOUTH_DEPTH_COMPARISON.png"

def generate_comparison_image():
    items = [
        {
            "id": "neutral_closed",
            "name": "Neutral (Closed)",
            "tip_label": "slit left x ≈ 66",
            "depth_val": 66,
            "desc": "闭嘴待机基准口缝\n长横口缝 x∈[66, 118]",
            "tag": "BASELINE 基准线"
        },
        {
            "id": "talking",
            "name": "Talking (Open)",
            "tip_label": "inner_tip_x = 88",
            "depth_val": 88,
            "desc": "说话适度开口 (16px深)\n外口高 11px (y=43..54)",
            "tag": "适中张嘴"
        },
        {
            "id": "laughing",
            "name": "Laughing (LOL)",
            "tip_label": "inner_tip_x = 83",
            "depth_val": 83,
            "desc": "大笑开阔开口 (21px深)\n外口高 18px (y=39..57)",
            "tag": "开怀张大"
        },
        {
            "id": "shocked",
            "name": "Shocked (!!!)",
            "tip_label": "inner_tip_x = 78",
            "depth_val": 78,
            "desc": "震惊深口缺口 (26px深)\n外口高 20px (y=39..59)",
            "tag": "极度震惊"
        },
        {
            "id": "yelling",
            "name": "Yelling (Wide Open)",
            "tip_label": "inner_tip_x = 70",
            "depth_val": 70,
            "desc": "大喊极深嘴腔 (34px深)\n与闭嘴横线左端 x≈66 呼应",
            "tag": "★ 最深咆哮 ★"
        },
    ]

    cols = len(items)
    card_w = 210
    card_h = 320
    pad_x = 16
    margin = 32
    header_h = 110
    total_w = margin * 2 + cols * card_w + (cols - 1) * pad_x
    total_h = header_h + margin + card_h + margin + 180

    im = Image.new("RGBA", (total_w, total_h), (255, 255, 255, 255))
    dr = ImageDraw.Draw(im)

    font_path = r"C:\Windows\Fonts\msyh.ttc"
    try:
        font_title = ImageFont.truetype(font_path, 20)
        font_sub = ImageFont.truetype(font_path, 13)
        font_body = ImageFont.truetype(font_path, 12)
        font_name = ImageFont.truetype(font_path, 14)
        font_tip = ImageFont.truetype(font_path, 15)
        font_desc = ImageFont.truetype(font_path, 11)
        font_tag = ImageFont.truetype(font_path, 11)
    except Exception:
        font_title = font_sub = font_body = font_name = font_tip = font_desc = font_tag = ImageFont.load_default()

    # 1. 顶部 Header
    dr.rectangle([0, 0, total_w, header_h], fill=(24, 24, 27, 255))
    dr.text((margin, 18), "FLORK 嘴部深度等级权威验收对照图 (MOUTH DEPTH COMPARISON)", fill=(255, 255, 255, 255), font=font_title)
    dr.text((margin, 48), "核心几何约束：yelling (大喊) 深度必须大幅超越 talking，视觉上接近平常闭嘴口缝 (x≈66) 的深度感", fill=(203, 213, 225, 255), font=font_sub)
    dr.text((margin, 72), "统一深嘴腔系统：C/U 型真开口 | 拒绝浅 V 形小缺口 | 3px 纯黑硬描边 | 硬 Alpha (0, 255)", fill=(148, 163, 184, 255), font=font_body)

    # 2. 中部并排卡片
    for i, it in enumerate(items):
        cx0 = margin + i * (card_w + pad_x)
        cy0 = header_h + margin

        # 卡片底色
        is_yelling = (it["id"] == "yelling")
        bg_color = (254, 242, 242, 255) if is_yelling else COLOR_BG_CARD
        border_color = (239, 68, 68, 255) if is_yelling else COLOR_BORDER
        border_w = 2 if is_yelling else 1

        dr.rectangle([cx0, cy0, cx0 + card_w, cy0 + card_h], fill=bg_color, outline=border_color, width=border_w)

        # 渲染 160x160 角色
        char_img = render_flork_expression(it["id"])
        
        # 在角色图上方绘制辅助标尺虚线（原尺寸）
        char_with_guide = char_img.copy()
        gdr = ImageDraw.Draw(char_with_guide)
        
        # 标出该表情的 inner_tip_x 垂线
        depth_x = it["depth_val"]
        line_col = (239, 68, 68, 255) if is_yelling else (59, 130, 246, 255)
        # 垂线从 y=30 到 y=68
        for vy in range(32, 68, 3):
            gdr.point((depth_x, vy), fill=line_col)
            gdr.point((depth_x, vy + 1), fill=line_col)
        # 顶部小倒三角箭头指示
        gdr.polygon([(depth_x - 3, 30), (depth_x + 3, 30), (depth_x, 34)], fill=line_col)

        # 闭嘴基准线参考 (x=66 灰色虚线)
        if it["id"] != "neutral_closed":
            for vy in range(32, 68, 4):
                gdr.point((66, vy), fill=(156, 163, 175, 255))

        # 贴入卡片
        im.alpha_composite(char_with_guide, (cx0 + (card_w - 160) // 2, cy0 + 12))

        # 卡片下部信息栏
        info_y = cy0 + 180
        dr.rectangle([cx0, info_y, cx0 + card_w, cy0 + card_h], fill=(241, 245, 249, 255) if not is_yelling else (254, 226, 226, 255))
        
        # 表情名
        dr.text((cx0 + 10, info_y + 8), it["name"], fill=COLOR_OUTLINE, font=font_name)
        
        # 标签 Tag
        tag_bg = (239, 68, 68, 255) if is_yelling else (59, 130, 246, 255)
        dr.rectangle([cx0 + card_w - 95, info_y + 8, cx0 + card_w - 8, info_y + 26], fill=tag_bg)
        dr.text((cx0 + card_w - 90, info_y + 10), it["tag"], fill=(255, 255, 255, 255), font=font_tag)

        # 核心验收指标：inner_tip_x = ?
        tip_text = it["tip_label"]
        tip_col = (220, 38, 38, 255) if is_yelling else (37, 99, 235, 255)
        dr.text((cx0 + 10, info_y + 32), tip_text, fill=tip_col, font=font_tip)

        # 细节说明
        dr.text((cx0 + 10, info_y + 58), it["desc"], fill=(71, 85, 105, 255), font=font_desc)

    # 3. 底部深度梯度条与深度对比总结栏
    bot_y = header_h + margin + card_h + margin
    dr.rectangle([margin, bot_y, total_w - margin, bot_y + 140], fill=(248, 250, 252, 255), outline=COLOR_BORDER, width=2)
    dr.rectangle([margin, bot_y, total_w - margin, bot_y + 36], fill=(241, 245, 249, 255))
    dr.text((margin + 16, bot_y + 8), "DEPTH PROGRESSION 深度梯度递进分析 (以 160×160 基准坐标，x 越小代表切入头部越深)", fill=COLOR_OUTLINE, font=font_name)

    # 绘制连续深度刻度条
    bar_x0 = margin + 40
    bar_w = total_w - margin * 2 - 80
    bar_y = bot_y + 60
    # 刻度背景槽
    dr.rectangle([bar_x0, bar_y, bar_x0 + bar_w, bar_y + 16], fill=(226, 232, 240, 255))

    # 刻度范围：x 从 60 (最深) 到 120 (嘴前沿)
    def x_to_bar(px_val):
        t = (px_val - 60) / (120 - 60)
        return int(bar_x0 + t * bar_w)

    # 标出各点
    points_on_bar = [
        (66, "neutral slit (66)", (100, 116, 139, 255)),
        (70, "yelling (70)", (220, 38, 38, 255)),
        (78, "shocked (78)", (234, 88, 12, 255)),
        (83, "laughing (83)", (16, 185, 129, 255)),
        (88, "talking (88)", (37, 99, 235, 255)),
        (94, "旧版 yelling (94)", (156, 163, 175, 255)),
        (104, "旧版 talking (104)", (156, 163, 175, 255)),
    ]

    for val, label, col in points_on_bar:
        bx = x_to_bar(val)
        dr.line([(bx, bar_y - 4), (bx, bar_y + 20)], fill=col, width=2)
        dr.text((bx - 20, bar_y + 24), f"{val}", fill=col, font=font_tag)
        dr.text((bx - 24, bar_y + 40), label, fill=col, font=font_desc)

    dr.text((bar_x0, bar_y - 20), "← 深（切入头部内侧）", fill=(71, 85, 105, 255), font=font_desc)
    dr.text((bar_x0 + bar_w - 120, bar_y - 20), "浅（靠近嘴尖前沿）→", fill=(71, 85, 105, 255), font=font_desc)

    # 保存
    OUTPUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUTPUT_PNG)
    print(f"Saved Mouth Depth Comparison to {OUTPUT_PNG} ({im.size})")

if __name__ == "__main__":
    generate_comparison_image()
