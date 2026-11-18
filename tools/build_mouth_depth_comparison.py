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

提供 160x160 原尺寸视图 + 2x 头部特写视图 + inner_tip_x 数值标注 + 底部深度标尺，
方便目测与数值双重验收。
"""

import pathlib
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_flork_expression_atlas import (
    render_flork_expression, COLOR_OUTLINE, COLOR_BG_CARD, COLOR_BORDER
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
            "desc": "闭嘴待机基准口缝 (长 52px)\n长横口缝 x∈[66, 118], y=47",
            "tag": "BASELINE 基准"
        },
        {
            "id": "talking",
            "name": "Talking (Open)",
            "tip_label": "inner_tip_x = 88",
            "depth_val": 88,
            "desc": "说话适度开口 (内切深 30px)\n开口高 11px (y=43..54)",
            "tag": "适中张嘴"
        },
        {
            "id": "laughing",
            "name": "Laughing (LOL)",
            "tip_label": "inner_tip_x = 83",
            "depth_val": 83,
            "desc": "大笑开阔开口 (内切深 35px)\n开口高 17px (y=40..57)",
            "tag": "开怀张大"
        },
        {
            "id": "shocked",
            "name": "Shocked (!!!)",
            "tip_label": "inner_tip_x = 78",
            "depth_val": 78,
            "desc": "震惊深口缺口 (内切深 40px)\n开口高 19px (y=39..58)",
            "tag": "极度震惊"
        },
        {
            "id": "yelling",
            "name": "Yelling (Wide Open)",
            "tip_label": "inner_tip_x = 70",
            "depth_val": 70,
            "desc": "大喊极深嘴腔 (内切深 48px)\n开口高 22px，接近闭嘴线 x≈66",
            "tag": "★ 最深咆哮 ★"
        },
    ]

    cols = len(items)
    card_w = 224
    card_h = 436
    pad_x = 16
    margin = 32
    header_h = 108
    footer_h = 168
    total_w = margin * 2 + cols * card_w + (cols - 1) * pad_x
    total_h = header_h + margin + card_h + margin + footer_h + margin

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
    dr.text((margin, 48), "核心几何约束：yelling (大喊) 深度大幅超越 talking，视觉上接近平常闭嘴口缝 (x≈66) 的整体深度感", fill=(203, 213, 225, 255), font=font_sub)
    dr.text((margin, 72), "统一深嘴腔系统：Mouth = Head Opening | C/U 型圆润深腔 | 3px 纯黑硬描边 | 硬 Alpha (0, 255)", fill=(148, 163, 184, 255), font=font_body)

    # 2. 中部并排卡片
    for i, it in enumerate(items):
        cx0 = margin + i * (card_w + pad_x)
        cy0 = header_h + margin

        is_yelling = (it["id"] == "yelling")
        bg_color = (254, 242, 242, 255) if is_yelling else COLOR_BG_CARD
        border_color = (239, 68, 68, 255) if is_yelling else COLOR_BORDER
        border_w = 2 if is_yelling else 1

        dr.rectangle([cx0, cy0, cx0 + card_w, cy0 + card_h], fill=bg_color, outline=border_color, width=border_w)

        # 卡片顶部 Tag 横条（独立区域，绝不遮挡下方标题）
        tag_bar_h = 26
        tag_bg = (220, 38, 38, 255) if is_yelling else ((71, 85, 105, 255) if it["id"] == "neutral_closed" else (37, 99, 235, 255))
        dr.rectangle([cx0, cy0, cx0 + card_w, cy0 + tag_bar_h], fill=tag_bg)
        dr.text((cx0 + 10, cy0 + 5), it["tag"], fill=(255, 255, 255, 255), font=font_tag)

        # 渲染 160x160 角色
        char_img = render_flork_expression(it["id"])
        char_with_guide = char_img.copy()
        gdr = ImageDraw.Draw(char_with_guide)

        depth_x = it["depth_val"]
        line_col = (220, 38, 38, 255) if is_yelling else (37, 99, 235, 255)
        # 标出当前表情最深点垂线 (y=26..66)
        for vy in range(28, 66, 3):
            gdr.point((depth_x, vy), fill=line_col)
            gdr.point((depth_x, vy + 1), fill=line_col)
        gdr.polygon([(depth_x - 3, 25), (depth_x + 3, 25), (depth_x, 29)], fill=line_col)

        # 闭嘴基准线参考 (x=66 浅灰虚线)
        if it["id"] != "neutral_closed":
            for vy in range(28, 66, 4):
                gdr.point((66, vy), fill=(156, 163, 175, 255))

        # 贴入 160x160 原尺寸图
        im.alpha_composite(char_with_guide, (cx0 + (card_w - 160) // 2, cy0 + tag_bar_h + 4))

        # 2x 头部局部特写（裁切 x=45..135, y=18..73 -> 90x55 放大 2 倍为 180x110）
        crop_box = (45, 18, 135, 73)
        zoom_img = char_with_guide.crop(crop_box).resize((180, 110), Image.Resampling.NEAREST)
        zoom_x = cx0 + (card_w - 180) // 2
        zoom_y = cy0 + tag_bar_h + 168
        dr.rectangle([zoom_x - 1, zoom_y - 1, zoom_x + 180, zoom_y + 110], fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=1)
        im.alpha_composite(zoom_img, (zoom_x, zoom_y))
        dr.text((zoom_x + 4, zoom_y + 2), "2x", fill=(148, 163, 184, 255), font=font_desc)

        # 卡片下部信息栏
        info_y = zoom_y + 118
        dr.rectangle([cx0 + border_w, info_y, cx0 + card_w - border_w, cy0 + card_h - border_w], fill=(241, 245, 249, 255) if not is_yelling else (254, 226, 226, 255))

        # 表情名（独占一行）
        dr.text((cx0 + 12, info_y + 8), it["name"], fill=COLOR_OUTLINE, font=font_name)

        # 核心验收指标：inner_tip_x = ?
        tip_col = (220, 38, 38, 255) if is_yelling else (37, 99, 235, 255)
        dr.text((cx0 + 12, info_y + 32), it["tip_label"], fill=tip_col, font=font_tip)

        # 细节说明
        dr.text((cx0 + 12, info_y + 58), it["desc"], fill=(71, 85, 105, 255), font=font_desc)

    # 3. 底部深度梯度条（上下错行排布标签，彻底杜绝文字重叠）
    bot_y = header_h + margin + card_h + margin
    dr.rectangle([margin, bot_y, total_w - margin, bot_y + footer_h], fill=(248, 250, 252, 255), outline=COLOR_BORDER, width=2)
    dr.rectangle([margin, bot_y, total_w - margin, bot_y + 34], fill=(241, 245, 249, 255))
    dr.text((margin + 16, bot_y + 8), "DEPTH PROGRESSION 深度梯度标尺 (160×160 基准坐标：x 越小 = 切入头部越深)", fill=COLOR_OUTLINE, font=font_name)

    bar_x0 = margin + 48
    bar_w = total_w - margin * 2 - 96
    bar_y = bot_y + 84
    dr.rectangle([bar_x0, bar_y, bar_x0 + bar_w, bar_y + 14], fill=(226, 232, 240, 255))

    def x_to_bar(px_val: float) -> int:
        t = (px_val - 62.0) / (110.0 - 62.0)
        return int(bar_x0 + t * bar_w)

    # (值, 标签, 颜色, 放在上方还是下方: -1 上 / 1 下)
    points_on_bar = [
        (66,  "闭嘴基准 slit (x=66)",  (71, 85, 105, 255),   -1),
        (70,  "yelling 新版 (x=70)",   (220, 38, 38, 255),    1),
        (78,  "shocked (x=78)",        (234, 88, 12, 255),   -1),
        (83,  "laughing (x=83)",       (16, 185, 129, 255),   1),
        (88,  "talking (x=88)",        (37, 99, 235, 255),   -1),
        (94,  "旧版 yelling (x=94)",   (148, 163, 184, 255),  1),
        (104, "旧版 talking (x=104)",  (148, 163, 184, 255), -1),
    ]

    for val, label, col, pos in points_on_bar:
        bx = x_to_bar(val)
        if pos == -1:
            # 上方刻度线与标签
            dr.line([(bx, bar_y - 16), (bx, bar_y + 14)], fill=col, width=2)
            dr.text((bx - 36, bar_y - 34), label, fill=col, font=font_desc)
        else:
            # 下方刻度线与标签
            dr.line([(bx, bar_y), (bx, bar_y + 30)], fill=col, width=2)
            dr.text((bx - 36, bar_y + 34), label, fill=col, font=font_desc)

    dr.text((bar_x0, bot_y + 142), "← 更深（接近闭嘴横线左端）", fill=(71, 85, 105, 255), font=font_desc)
    dr.text((bar_x0 + bar_w - 150, bot_y + 142), "更浅（嘴前沿小缺口）→", fill=(71, 85, 105, 255), font=font_desc)

    OUTPUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUTPUT_PNG)
    print(f"Saved Mouth Depth Comparison to {OUTPUT_PNG} ({im.size})")


if __name__ == "__main__":
    generate_comparison_image()
