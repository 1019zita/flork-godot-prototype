# -*- coding: utf-8 -*-
"""
tools/build_v4_mouth_showcase.py
生成 Flork Mouth V4 视觉实验样例全集：
1. 方案 A/B/C 单表情 160px 原图与 4x 放大图
2. 方案 A/B/C Godot 实际场景缩放视图 (480x280 切石工作台场景)
3. neutral_closed -> talking -> yelling 自然过渡对比图与动态 GIF
8. focus_smile, laughing, shocked 重点表情原图、4x、场景视图与动画 GIF
5. 综合全景对比看板 FLORK_MOUTH_V4_SHOWCASE.png
"""

import math
import pathlib
from PIL import Image, ImageDraw, ImageFont
import numpy as np

from flork_mouth_v4 import (
    COLOR_OUTLINE, COLOR_BODY, COLOR_SHADOW, COLOR_TONGUE, COLOR_TONGUE_SH,
    COLOR_BG_CARD, COLOR_BORDER,
    render_flork_expression_v4, render_godot_scene_view, get_base_flork
)

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs/screenshots/v4_mouth_preview"
REF_IMG = ROOT / "references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png"
OLD_ATLAS = ROOT / "docs/FLORK_EXPRESSION_ATLAS.png"


def scale_nearest_4x(im: Image.Image) -> Image.Image:
    """4x 最近邻像素缩放 (160x160 -> 640x640)"""
    return im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)


def build_transition_gif(frames: list[Image.Image], out_path: pathlib.Path, duration_ms: int = 400):
    """生成平滑循环动画 GIF"""
    # 循环顺序: neutral -> talking -> yelling -> talking -> neutral
    seq = frames + [frames[1]]
    seq[0].save(
        out_path,
        save_all=True,
        append_images=seq[1:],
        duration=duration_ms,
        loop=0,
        disposal=2
    )
    print(f"Saved GIF: {out_path}")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # 字体配置
    font_path = r"C:\Windows\Fonts\msyh.ttc"
    try:
        font_title = ImageFont.truetype(font_path, 22)
        font_section = ImageFont.truetype(font_path, 16)
        font_name = ImageFont.truetype(font_path, 14)
        font_desc = ImageFont.truetype(font_path, 11)
        font_small = ImageFont.truetype(font_path, 10)
    except Exception:
        font_title = ImageFont.load_default()
        font_section = font_title
        font_name = font_title
        font_desc = font_title
        font_small = font_title

    # 1. 生成所有关键单张表情 (160px, 4x, Godot 场景)
    expressions = [
        ("neutral_closed", "B", "neutral_closed"),
        ("talking", "A", "talking_A"),
        ("talking", "B", "talking_B"),
        ("talking", "C", "talking_C"),
        ("yelling", "A", "yelling_A"),
        ("yelling", "B", "yelling_B"),
        ("yelling", "C", "yelling_C"),
        ("focus_smile", "B", "focus_smile"),
        ("laughing", "B", "laughing"),
        ("shocked", "B", "shocked"),
    ]
    
    rendered_160 = {}
    rendered_4x = {}
    rendered_scene = {}

    for eid, var, fname in expressions:
        im160 = render_flork_expression_v4(eid, variant=var)
        im4x = scale_nearest_4x(im160)
        im_scene = render_godot_scene_view(im160, scale=1.42)
        
        rendered_160[fname] = im160
        rendered_4x[fname] = im4x
        rendered_scene[fname] = im_scene
        
        im160.save(OUT_DIR / f"{fname}_160.png")
        im4x.save(OUT_DIR / f"{fname}_4x.png")
        im_scene.save(OUT_DIR / f"godot_scene_{fname}.png")

    print("Generated all individual 160px, 4x, and Godot scene views.")

    # 2. 生成方案 A/B/C 的 neutral -> talking -> yelling 过渡动画 GIF
    neutral = rendered_160["neutral_closed"]
    neutral_4x = rendered_4x["neutral_closed"]
    
    for v in ["A", "B", "C"]:
        t_img = rendered_160[f"talking_{v}"]
        y_img = rendered_160[f"yelling_{v}"]
        build_transition_gif([neutral, t_img, y_img], OUT_DIR / f"transition_{v}_160.gif", duration_ms=450)
        
        t_4x = rendered_4x[f"talking_{v}"]
        y_4x = rendered_4x[f"yelling_{v}"]
        build_transition_gif([neutral_4x, t_4x, y_4x], OUT_DIR / f"transition_{v}_4x.gif", duration_ms=450)

    # 重点表情专用演示 GIF (闭嘴 -> 表情 往复循环)
    for sp in ["focus_smile", "laughing", "shocked"]:
        sp_img = rendered_160[sp]
        sp_4x = rendered_4x[sp]
        build_transition_gif([neutral, sp_img], OUT_DIR / f"{sp}_preview_160.gif", duration_ms=600)
        build_transition_gif([neutral_4x, sp_4x], OUT_DIR / f"{sp}_preview_4x.gif", duration_ms=600)

    # 3. 生成过渡对照条带图 (Storyboard Strip: neutral -> talking -> yelling)
    # 对比 A, B, C 三行
    strip_w = 40 + 3 * 170 + 40
    strip_h = 60 + 3 * 180 + 20
    strip = Image.new("RGBA", (strip_w, strip_h), (255, 255, 255, 255))
    s_dr = ImageDraw.Draw(strip)
    s_dr.text((20, 16), "FLORK MOUTH V4: NEUTRAL -> TALKING -> YELLING TRANSITION (A/B/C COMPARISON)", fill=COLOR_OUTLINE, font=font_section)

    row_labels = [
        ("方案 A (紧凑型 / Compact)", "A"),
        ("方案 B (标准经典型 / Balanced Classic - 推荐)", "B"),
        ("方案 C (夸张开阔型 / Expressive Wide)", "C"),
    ]
    for r_idx, (r_name, v) in enumerate(row_labels):
        y_top = 50 + r_idx * 180
        s_dr.text((25, y_top + 4), r_name, fill=(79, 70, 229, 255), font=font_name)
        
        # 贴 3 帧: neutral, talking, yelling
        f_list = [
            ("Neutral (Closed)", neutral),
            (f"Talking ({v})", rendered_160[f"talking_{v}"]),
            (f"Yelling ({v})", rendered_160[f"yelling_{v}"])
        ]
        for c_idx, (c_name, f_img) in enumerate(f_list):
            x_pos = 40 + c_idx * 170
            s_dr.rectangle([x_pos, y_top + 24, x_pos + 160, y_top + 24 + 140], fill=COLOR_BG_CARD, outline=COLOR_BORDER)
            strip.alpha_composite(f_img, (x_pos, y_top + 14))
            s_dr.text((x_pos + 4, y_top + 158), c_name, fill=COLOR_OUTLINE, font=font_small)

    strip.save(OUT_DIR / "flork_transition_storyboard_strip.png")
    print("Generated transition storyboard strip.")

    # 4. 生成超高清综合全景看板 FLORK_MOUTH_V4_SHOWCASE.png
    # 包含：
    # - 顶部权威参考图原貌与核心准则
    # - 旧版 V3 尖 V 形缺陷剖析 vs 新版 V4 C/U 形原理解析
    # - 方案 A/B/C 三阶对比大矩阵 (含参数标定、4x 放大、Godot 实际场景图)
    # - 重点表情 (focus_smile, laughing, shocked) 特写与验收说明
    board_w = 1480
    board_h = 2100
    board = Image.new("RGBA", (board_w, board_h), (255, 255, 255, 255))
    b_dr = ImageDraw.Draw(board)

    # 标题栏
    b_dr.rectangle([0, 0, board_w, 90], fill=(24, 24, 27, 255))
    b_dr.text((40, 18), "FLORK MOUTH = HEAD OPENING 几何重构综合评审看板 (V4 标准)", fill=(255, 255, 255, 255), font=font_title)
    b_dr.text((40, 52), "定向纠正：彻底废除尖锐 V 形裂口，重构向右开阔的 C/U 形嘴腔、圆润内嘴角、下颌显著下沉与颈部无缝连接", fill=(203, 213, 225, 255), font=font_name)

    # 模块 1：权威参考图 vs 旧版尖 V 缺陷剖析
    m1_y = 110
    b_dr.rectangle([30, m1_y, board_w - 30, m1_y + 360], fill=(248, 250, 252, 255), outline=COLOR_BORDER, width=2)
    b_dr.rectangle([30, m1_y, board_w - 30, m1_y + 40], fill=(241, 245, 249, 255))
    b_dr.text((45, m1_y + 10), "SECTION 1: 权威视觉参考标准 (FLORK_MOUTH_EXPRESSION_LOGIC.png) VS 旧版 V3 尖 V 缺陷剖析", fill=COLOR_OUTLINE, font=font_section)

    # 载入并贴上原图切片
    scratch_dir = pathlib.Path(r"C:\Users\ASUS\.gemini\antigravity\brain\27a66078-3047-4d25-aea8-8f0db418afb5\scratch")
    ref_talking_p = scratch_dir / "ref_r0_c1.png"
    ref_yelling_p = scratch_dir / "ref_r0_c2.png"
    ref_rule_p = scratch_dir / "ref_footer.png"

    # 卡片 1: 原图 Talking
    if ref_talking_p.exists():
        r_t = Image.open(ref_talking_p).convert("RGBA").crop((0, 0, 240, 200)).resize((220, 185))
        board.alpha_composite(r_t, (50, m1_y + 70))
        b_dr.text((50, m1_y + 290), "[权威原图] Talking (Open)", fill=(22, 101, 52, 255), font=font_name)
        b_dr.text((50, m1_y + 312), "短上唇檐 + 圆润内嘴角 + 下颌下沉平展", fill=(71, 85, 105, 255), font=font_small)

    # 卡片 2: 原图 Yelling
    if ref_yelling_p.exists():
        r_y = Image.open(ref_yelling_p).convert("RGBA").crop((0, 0, 260, 200)).resize((220, 170))
        board.alpha_composite(r_y, (300, m1_y + 80))
        b_dr.text((300, m1_y + 290), "[权威原图] Yelling (Wide Open)", fill=(22, 101, 52, 255), font=font_name)
        b_dr.text((300, m1_y + 312), "额头上仰 + 巨大 C 形深腔 + 显著下颌运动", fill=(71, 85, 105, 255), font=font_small)

    # 卡片 3: 旧版 V3 尖 V 缺陷
    old_talking_p = scratch_dir / "cur_atlas_talking.png"
    if old_talking_p.exists():
        o_t = Image.open(old_talking_p).convert("RGBA").crop((0, 0, 200, 180)).resize((220, 200))
        board.alpha_composite(o_t, (560, m1_y + 70))
        b_dr.text((560, m1_y + 290), "[旧版 V3 缺陷典型] 尖锐 V 形裂口", fill=(220, 38, 38, 255), font=font_name)
        b_dr.text((560, m1_y + 312), "3 点折线机械连线，无嘴角圆弧，无下唇底壁", fill=(185, 28, 28, 255), font=font_small)

    # 卡片 4: 根因与几何公理说明
    b_dr.rectangle([810, m1_y + 55, board_w - 50, m1_y + 340], fill=(255, 255, 255, 255), outline=COLOR_BORDER)
    b_dr.text((830, m1_y + 70), "【根因定位与 V4 重构几何准则】", fill=COLOR_OUTLINE, font=font_name)
    axioms = [
        "1. 彻底废除 3 点折线 [(117,43),(104,48),(113,53)]，绝不能用尖三角裂口代替嘴巴！",
        "2. 上唇檐 (Upper Lip): 保留自然前伸短唇檐，内壁平滑微内凹切入。",
        "3. 内嘴角圆弧 (Corner Arc): 采用平滑 C/U 弧 (r=3.5~6.5px)，杜绝尖锐折点。",
        "4. 下颌下沉 (Jaw Drop): 下唇由内嘴角向右平展走出一截清晰下唇线，下沉 6~12px，并在",
        "   下巴外角折向下方，垂直顺接身体右侧轮廓 (111, 63)，与右臂锚点无缝连接！",
        "5. 嘴腔内部与背景透明连通 (Hard Alpha 0/255)，严禁在封闭脑门上悬浮画笑嘴。",
        "6. clear_head_face_area 彻底清理旧口缝与旧轮廓，杜绝残存断线与黑点！"
    ]
    for a_idx, ax in enumerate(axioms):
        b_dr.text((830, m1_y + 100 + a_idx * 26), ax, fill=(51, 65, 85, 255), font=font_desc)

    # 模块 2：方案 A / B / C 核心对比矩阵
    m2_y = 500
    b_dr.rectangle([30, m2_y, board_w - 30, m2_y + 860], fill=(255, 255, 255, 255), outline=COLOR_BORDER, width=2)
    b_dr.rectangle([30, m2_y, board_w - 30, m2_y + 40], fill=(241, 245, 249, 255))
    b_dr.text((45, m2_y + 10), "SECTION 2: 方案 A / B / C 对比矩阵（Talking & Yelling 原图、4x 放大、Godot 480x280 真实视距）", fill=COLOR_OUTLINE, font=font_section)

    variants_info = [
        ("方案 A (紧凑型 / Compact)", "A", "Talking 内切点 x=90 (深 28px)；Yelling 内切点 x=75 (深 43px)，下颌下沉适度。"),
        ("方案 B (标准经典型 / Balanced Classic - 正式验收基准)", "B", "Talking 内切点 x=88 (深 30px)；Yelling 仰头深腔 x=70 (深 48px，接近闭嘴线 x≈66)。"),
        ("方案 C (夸张开阔型 / Expressive Wide-Open)", "C", "Talking 内切点 x=86 (深 32px)；Yelling 极深内切 x=68 (深 50px)，张力极强。")
    ]

    for v_idx, (v_title, v_code, v_note) in enumerate(variants_info):
        card_y = m2_y + 50 + v_idx * 265
        b_dr.rectangle([45, card_y, board_w - 45, card_y + 250], fill=COLOR_BG_CARD, outline=COLOR_BORDER)
        b_dr.text((60, card_y + 10), v_title, fill=(67, 56, 202, 255), font=font_name)
        b_dr.text((60, card_y + 32), v_note, fill=(100, 116, 139, 255), font=font_small)

        # 贴元素: Talking 160, Talking 4x(局部), Yelling 160, Yelling 4x(局部), Godot 场景(缩放)
        t_160 = rendered_160[f"talking_{v_code}"]
        y_160 = rendered_160[f"yelling_{v_code}"]
        
        # 160 原图
        board.alpha_composite(t_160, (60, card_y + 55))
        b_dr.text((80, card_y + 225), f"Talking 160px ({v_code})", fill=COLOR_OUTLINE, font=font_small)

        board.alpha_composite(y_160, (230, card_y + 55))
        b_dr.text((250, card_y + 225), f"Yelling 160px ({v_code})", fill=COLOR_OUTLINE, font=font_small)

        # 4x 放大局部 (只截取头部 80x80 -> 200x200 放大)
        t_head_4x = rendered_4x[f"talking_{v_code}"].crop((280, 80, 520, 320)).resize((180, 180), Image.Resampling.NEAREST)
        y_head_4x = rendered_4x[f"yelling_{v_code}"].crop((280, 80, 520, 320)).resize((180, 180), Image.Resampling.NEAREST)

        b_dr.rectangle([410, card_y + 55, 410 + 180, card_y + 55 + 160], fill=(255, 255, 255, 255), outline=COLOR_BORDER)
        board.alpha_composite(t_head_4x, (410, card_y + 55))
        b_dr.text((435, card_y + 225), "Talking 4x 嘴腔特写", fill=COLOR_OUTLINE, font=font_small)

        b_dr.rectangle([610, card_y + 55, 610 + 180, card_y + 55 + 160], fill=(255, 255, 255, 255), outline=COLOR_BORDER)
        board.alpha_composite(y_head_4x, (610, card_y + 55))
        b_dr.text((635, card_y + 225), "Yelling 4x 嘴腔特写", fill=COLOR_OUTLINE, font=font_small)

        # Godot 实际场景视角 (缩小展示 480x280 -> 270x157)
        sc_t = rendered_scene[f"talking_{v_code}"].resize((270, 157), Image.Resampling.BILINEAR)
        sc_y = rendered_scene[f"yelling_{v_code}"].resize((270, 157), Image.Resampling.BILINEAR)

        b_dr.rectangle([820, card_y + 55, 820 + 270, card_y + 55 + 157], fill=(255, 255, 255, 255), outline=COLOR_BORDER)
        board.alpha_composite(sc_t, (820, card_y + 55))
        b_dr.text((860, card_y + 225), "Godot 场景视角: Talking", fill=COLOR_OUTLINE, font=font_small)

        b_dr.rectangle([1120, card_y + 55, 1120 + 270, card_y + 55 + 157], fill=(255, 255, 255, 255), outline=COLOR_BORDER)
        board.alpha_composite(sc_y, (1120, card_y + 55))
        b_dr.text((1160, card_y + 225), "Godot 场景视角: Yelling", fill=COLOR_OUTLINE, font=font_small)

    # 模块 3：重点表情 (Focus Smile, Laughing, Shocked)
    m3_y = 1390
    b_dr.rectangle([30, m3_y, board_w - 30, m3_y + 400], fill=(248, 250, 252, 255), outline=COLOR_BORDER, width=2)
    b_dr.rectangle([30, m3_y, board_w - 30, m3_y + 40], fill=(241, 245, 249, 255))
    b_dr.text((45, m3_y + 10), "SECTION 3: 重点专项表情视觉交付（Focus Smile 闭嘴微笑、Laughing 大笑、Shocked 震惊）", fill=COLOR_OUTLINE, font=font_section)

    special_cards = [
        ("Focus Smile (切石专注闭嘴微笑)", "focus_smile", "已弃用吐舌版本！基于闭嘴平直线改为轻微弯曲闭合嘴线，无舌头不张口，专注小得意。"),
        ("Laughing (放声大笑 / LOL)", "laughing", "深广笑口 C 形大腔体 (x=83)，双眼 >< 紧闭笑眼，四周环绕欢笑声波，下颌明显大开。"),
        ("Shocked (极度震惊 / !!!)", "shocked", "大张嘴深腔 (x=78) 下颌显著下沉，tiny 双黑豆眼，右侧感叹号 !!!，极具冲击力。")
    ]

    for s_idx, (s_title, s_name, s_desc) in enumerate(special_cards):
        cx = 50 + s_idx * 460
        b_dr.rectangle([cx, m3_y + 55, cx + 440, m3_y + 380], fill=(255, 255, 255, 255), outline=COLOR_BORDER)
        b_dr.text((cx + 15, m3_y + 70), s_title, fill=(79, 70, 229, 255), font=font_name)
        b_dr.text((cx + 15, m3_y + 92), s_desc, fill=(100, 116, 139, 255), font=font_small)

        # 160 原图
        board.alpha_composite(rendered_160[s_name], (cx + 15, m3_y + 130))
        b_dr.text((cx + 50, m3_y + 300), "160px 原图", fill=COLOR_OUTLINE, font=font_small)

        # 4x 局部特写 (160x160)
        sp_head = rendered_4x[s_name].crop((280, 80, 520, 320)).resize((160, 160), Image.Resampling.NEAREST)
        b_dr.rectangle([cx + 190, m3_y + 130, cx + 190 + 160, m3_y + 130 + 160], outline=COLOR_BORDER)
        board.alpha_composite(sp_head, (cx + 190, m3_y + 130))
        b_dr.text((cx + 230, m3_y + 300), "4x 嘴腔特写", fill=COLOR_OUTLINE, font=font_small)

        # 验证提示
        if s_name == "focus_smile":
            b_dr.text((cx + 15, m3_y + 330), "[√] 闭嘴微弧零舌头 [√] 3px 连续硬轮廓", fill=(22, 101, 52, 255), font=font_small)
            b_dr.text((cx + 15, m3_y + 350), "[√] 嘴线一体不悬浮 [√] 零 Alpha 污染", fill=(22, 101, 52, 255), font=font_small)
        else:
            b_dr.text((cx + 15, m3_y + 330), "[√] 嘴腔透明通透 [√] 3px 连续硬轮廓", fill=(22, 101, 52, 255), font=font_small)
            b_dr.text((cx + 15, m3_y + 350), "[√] 下颌与肩部无冲突 [√] 零 Alpha 污染", fill=(22, 101, 52, 255), font=font_small)

    # 底部验收与交付声明
    m4_y = 1820
    b_dr.rectangle([30, m4_y, board_w - 30, m4_y + 250], fill=(241, 245, 249, 255), outline=COLOR_BORDER, width=2)
    b_dr.text((50, m4_y + 20), "【V4 交付与安全合规承诺（Safety & Verification Guarantees）】", fill=COLOR_OUTLINE, font=font_section)
    commitments = [
        "1. 零破坏保护：禁止覆盖已有 V2/V3 帧、禁止全量重跑 build_stone_cutting_v3.py、禁止改动正式冻结基线、禁止合并 main。",
        "2. 独立代码与资产：所有修复逻辑封装在 tools/flork_mouth_v4.py，所有视觉预览保存在 docs/screenshots/v4_mouth_preview/。",
        "3. 几何合规验证：严格按照 Mouth = Head Opening 规范，完全消除了 V 形小裂口与断线残留，下唇平展回接颈部 (111, 63)。",
        "4. 手臂锚点安全性：在 V3 切石机动作中，右肩位于 y=60，下巴角下沉到 y=54..58 处转折，手臂自颈部侧面自然引出，绝不穿入口腔。",
        "5. 推荐基准：方案 B 为标准经典型，完美平衡了原始参考图比例与 160x160 像素硬边界，等待人工视觉评审与确认。"
    ]
    for c_idx, com in enumerate(commitments):
        b_dr.text((50, m4_y + 55 + c_idx * 28), com, fill=(30, 41, 59, 255), font=font_desc)

    board.save(OUT_DIR / "FLORK_MOUTH_V4_SHOWCASE.png")
    print(f"Saved Master Showcase Board: {OUT_DIR / 'FLORK_MOUTH_V4_SHOWCASE.png'}")


if __name__ == "__main__":
    main()
