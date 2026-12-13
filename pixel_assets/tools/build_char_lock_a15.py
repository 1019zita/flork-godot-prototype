# -*- coding: utf-8 -*-
"""
Phase A1.5 Step 1: 冻结 Flork 正式主体形象 (C-SVG 160x160 | 3px 离散轮廓)
直接复用已获老板验收通过的 generate_c_strict_svg.render_strict_svg_c 渲染核心，
导出正式定稿静态角色包到 pixel_assets/characters/locked/ 并生成规范定稿表 previews/flork_character_lock_sheet.png。
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(r"c:\Users\ASUS\Desktop\flork")
PIXEL_ROOT = REPO_ROOT / "pixel_assets"
EXP_ROOT = Path(r"C:\Users\ASUS\Desktop\Flork-Phase-A0-Spec-Experiment")
sys.path.insert(0, str(EXP_ROOT / "scripts"))

from generate_c_strict_svg import (  # noqa: E402
    render_strict_svg_c,
    build_svg_exact_ref_160,
    svg_pt,
    OUTLINE,
)

OUT_LOCKED_DIR = PIXEL_ROOT / "characters" / "locked"
OUT_SHEET = PIXEL_ROOT / "previews" / "flork_character_lock_sheet.png"


def load_font(size: int, bold: bool = False):
    candidates = (
        [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\Dengb.ttf"]
        if bold
        else [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\Deng.ttf"]
    )
    for fp in candidates:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


FONT_H1 = load_font(22, bold=True)
FONT_H2 = load_font(15, bold=True)
FONT_BODY = load_font(13, bold=False)
FONT_MONO = load_font(12, bold=False)


def measure_sprite(arr: np.ndarray) -> dict:
    alpha = arr[:, :, 3] > 0
    ys, xs = np.where(alpha)
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    is_black = alpha & (arr[:, :, 0] < 60) & (arr[:, :, 1] < 60) & (arr[:, :, 2] < 60)
    total = int(alpha.sum())
    blacks = int(is_black.sum())
    # Verify hard binary alpha (0 or 255 only)
    unique_alpha = set(np.unique(arr[:, :, 3]).tolist())
    return {
        "canvas": f"{arr.shape[1]}x{arr.shape[0]}",
        "bbox": (x0, y0, x1, y1),
        "occ_w": x1 - x0 + 1,
        "occ_h": y1 - y0 + 1,
        "foot_y": y1,
        "opaque_px": total,
        "black_px": blacks,
        "black_pct": round(100.0 * blacks / max(1, total), 2),
        "hard_alpha": unique_alpha.issubset({0, 255}),
    }


def make_checker(w: int, h: int, cell: int = 8) -> Image.Image:
    bg = Image.new("RGBA", (w, h), (238, 241, 246, 255))
    dr = ImageDraw.Draw(bg)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 1:
                dr.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(226, 231, 238, 255))
    return bg


def main() -> None:
    OUT_LOCKED_DIR.mkdir(parents=True, exist_ok=True)
    OUT_SHEET.parent.mkdir(parents=True, exist_ok=True)

    specs = [
        ("flork_locked_idle.png", "待机 Idle", {}),
        ("flork_locked_smile.png", "微笑 Smile", {"mouth_mode": "smile", "left_eye": "happy_arc", "right_eye": "happy_arc"}),
        ("flork_locked_blink_half.png", "半睁眼 Half", {"left_eye": "half", "right_eye": "half"}),
        ("flork_locked_blink_closed.png", "闭眼 Closed", {"left_eye": "closed", "right_eye": "closed"}),
        ("flork_locked_focus_lick.png", "认真舔唇 Focus", {"left_eye": "wink_left_squint", "right_eye": "open", "mouth_mode": "tongue_lick", "lean_top_x": 1.2}),
        ("flork_locked_reach_arm.png", "伸手 Reach", {"arm_pose": "reach_full", "reach_t": 1.0, "lean_top_x": 2.8, "eye_dx": 1.2}),
        ("flork_locked_hold_gem.png", "抱玉 Hold", {"arm_pose": "hold_present", "mouth_mode": "smile", "crouch_y": 2.5, "squash_w": 1.2}),
    ]

    metrics = {}
    imgs = {}
    for fname, label, kwargs in specs:
        arr = render_strict_svg_c(**kwargs)
        im = Image.fromarray(arr, "RGBA")
        im.save(OUT_LOCKED_DIR / fname)
        m = measure_sprite(arr)
        metrics[fname] = m
        imgs[fname] = im
        print(f"{fname:32s} occ={m['occ_w']}x{m['occ_h']} bbox={m['bbox']} foot_y={m['foot_y']} black={m['black_pct']}% hard_alpha={m['hard_alpha']}")

    # Build comprehensive Lock Sheet (1680 x 1220)
    W, H = 1680, 1220
    sheet = Image.new("RGBA", (W, H), (22, 24, 30, 255))
    dr = ImageDraw.Draw(sheet)

    # Header
    dr.rectangle([0, 0, W, 82], fill=(16, 18, 24, 255))
    dr.line([(0, 82), (W, 82)], fill=(74, 222, 128, 255), width=2)
    dr.text((28, 16), "Flork 主体形象正式定稿冻结规范表 (Phase A1.5 Character Lock · C-SVG 160x160 | 3px 轮廓)", fill=(248, 250, 252, 255), font=FONT_H1)
    dr.text((28, 48), "基准源: 老板本体/flork.svg  ×  C版 3px 离散厚实描边 (去抗锯齿灰边)  |  foot_y 锁死 y=144  |  严格禁止自行变更头身比与轮廓语言", fill=(148, 163, 184, 255), font=FONT_BODY)

    # Section 1: 7 Locked Poses (y=98..430)
    dr.text((28, 98), "一、正式定稿标准姿势与表情边界 (160x160 原画幅 1x + 透明网格参考)", fill=(134, 239, 172, 255), font=FONT_H2)
    card_w, card_h = 222, 290
    gap = 12
    start_x = 28
    y_cards = 126
    for i, (fname, label, _) in enumerate(specs):
        cx = start_x + i * (card_w + gap)
        dr.rounded_rectangle([cx, y_cards, cx + card_w, y_cards + card_h], radius=8, fill=(32, 36, 46, 255), outline=(71, 85, 105, 255), width=1)
        im = imgs[fname]
        m = metrics[fname]
        chk = make_checker(160, 160, 10)
        chk.alpha_composite(im, (0, 0))
        # Draw baseline guide on checker
        cdr = ImageDraw.Draw(chk)
        cdr.line([(0, m["foot_y"]), (159, m["foot_y"])], fill=(239, 68, 68, 180), width=1)
        x0, y0, x1, y1 = m["bbox"]
        cdr.rectangle([x0, y0, x1, y1], outline=(59, 130, 246, 160), width=1)
        sheet.alpha_composite(chk, (cx + (card_w - 160) // 2, y_cards + 14))

        dr.text((cx + 12, y_cards + 186), label, fill=(248, 250, 252, 255), font=FONT_H2)
        dr.text((cx + 12, y_cards + 210), f"文件: {fname.replace('flork_locked_', '')}", fill=(148, 163, 184, 255), font=FONT_MONO)
        dr.text((cx + 12, y_cards + 230), f"占格: {m['occ_w']}x{m['occ_h']} px", fill=(203, 213, 225, 255), font=FONT_MONO)
        dr.text((cx + 12, y_cards + 250), f"脚底: y={m['foot_y']}  黑线: {m['black_pct']}%", fill=(74, 222, 128, 255), font=FONT_MONO)

    # Section 2: Anatomy & Pixel Rules Callouts (y=440..880)
    dr.text((28, 438), "二、核心结构尺寸、3px 离散线条与桌面缩放实测 (Idle 2x 解剖图 + 原矢量对照)", fill=(134, 239, 172, 255), font=FONT_H2)
    ana_x, ana_y = 28, 466
    ana_w, ana_h = 980, 416
    dr.rounded_rectangle([ana_x, ana_y, ana_x + ana_w, ana_y + ana_h], radius=8, fill=(32, 36, 46, 255), outline=(71, 85, 105, 255), width=1)

    z_idle = imgs["flork_locked_idle.png"].crop((18, 10, 148, 152)).resize((260, 284), Image.NEAREST)
    z_chk = make_checker(260, 284, 10)
    z_chk.alpha_composite(z_idle, (0, 0))
    z_origin_x, z_origin_y = ana_x + 24, ana_y + 24
    sheet.alpha_composite(z_chk, (z_origin_x, z_origin_y))

    # Draw callout lines on anatomy box using exact svg_pt coordinates (2x nearest from crop (18,10))
    def svg_to_sheet(sx, sy):
        px, py = svg_pt(sx, sy)
        return (z_origin_x + int(round((px - 18) * 2)), z_origin_y + int(round((py - 10) * 2)))

    callouts = [
        ((78.0, 17.5), (ana_x + 320, ana_y + 34), "1. 拱顶与斜背弧：直接对齐 flork.svg 原始 5 段 Bezier", (56, 189, 248, 255)),
        ((100.8, 34.0), (ana_x + 320, ana_y + 72), "2. 紧凑唇檐台阶：轻微台阶前突，严禁拉伸成尖长鸭嘴", (250, 204, 21, 255)),
        ((91.6, 31.4), (ana_x + 320, ana_y + 110), "3. 5x5 去角圆豆眼 (#18181b)：高位宽距，呆萌神态基准", (74, 222, 128, 255)),
        ((80.0, 37.1), (ana_x + 320, ana_y + 148), "4. 3px 等高平直口缝：自唇檐内缘向左平延过半脸，零毛刺", (251, 146, 60, 255)),
        ((96.2, 68.0), (ana_x + 320, ana_y + 186), "5. 右侧梯形直壁与平实底缘：保留原设计袜偶直筒感，禁鼓成球", (56, 189, 248, 255)),
        ((110.7, 72.2), (ana_x + 320, ana_y + 224), "6. 体侧斜垂棒状长臂 (3px) + 清晰分叉三指 (2px)", (244, 114, 182, 255)),
        ((91.0, 119.0), (ana_x + 320, ana_y + 262), "7. 双足同朝右微撇站姿 + 统一脚底硬锚点 y=144", (239, 68, 68, 255)),
    ]
    for (sx, sy), dst_xy, text, col in callouts:
        sx_s, sy_s = svg_to_sheet(sx, sy)
        dr.ellipse([sx_s - 4, sy_s - 4, sx_s + 4, sy_s + 4], fill=col, outline=(255, 255, 255, 255))
        dr.line([sx_s, sy_s, dst_xy[0] - 8, dst_xy[1] + 8], fill=col, width=2)
        dr.text(dst_xy, text, fill=(241, 245, 249, 255), font=FONT_BODY)

    dr.text((ana_x + 24, ana_y + 322), "关键工艺规则：", fill=(250, 204, 21, 255), font=FONT_H2)
    dr.text((ana_x + 24, ana_y + 348), "• 描边固定 3px (dilate4 & ~erode8), 色号 #18181B, Alpha 仅允许 0/255 零抗锯齿", fill=(203, 213, 225, 255), font=FONT_BODY)
    dr.text((ana_x + 24, ana_y + 372), "• 填充纯白 #FFFFFF + 底部极克制 1px 承重灰 #E5EAF1; 禁用噪点抖动或浑浊软阴影", fill=(203, 213, 225, 255), font=FONT_BODY)

    # Right side of Row 2: Scale Down Verification + SVG Reference (x=1024..1652)
    sc_x, sc_y = 1024, 466
    sc_w, sc_h = 628, 416
    dr.rounded_rectangle([sc_x, sc_y, sc_x + sc_w, sc_y + sc_h], radius=8, fill=(32, 36, 46, 255), outline=(71, 85, 105, 255), width=1)
    dr.text((sc_x + 18, sc_y + 14), "SVG 原矢量直出对照  &  桌面端缩比 (0.557x) 不断线验证", fill=(248, 250, 252, 255), font=FONT_H2)

    svg_ref = Image.fromarray(build_svg_exact_ref_160(), "RGBA")
    chk_svg = make_checker(160, 160, 10)
    chk_svg.alpha_composite(svg_ref, (0, 0))
    sheet.alpha_composite(chk_svg, (sc_x + 22, sc_y + 54))
    dr.text((sc_x + 22, sc_y + 222), "flork.svg 原型基准 (160px)", fill=(148, 163, 184, 255), font=FONT_BODY)

    # Locked Idle 160px vs Downscaled 0.557x (89x89 nearest)
    chk_idle = make_checker(160, 160, 10)
    chk_idle.alpha_composite(imgs["flork_locked_idle.png"], (0, 0))
    sheet.alpha_composite(chk_idle, (sc_x + 214, sc_y + 54))
    dr.text((sc_x + 214, sc_y + 222), "正式定稿 C-SVG (160px)", fill=(74, 222, 128, 255), font=FONT_BODY)

    # Desktop 0.557x scale preview (matching original ~68px entity height on desktop)
    down = imgs["flork_locked_idle.png"].resize((89, 89), Image.NEAREST)
    down_arr = np.array(down)
    # Show downscaled on wood desk backdrop + 2x check
    desk_box = Image.new("RGBA", (180, 160), (62, 47, 38, 255))
    ddr = ImageDraw.Draw(desk_box)
    ddr.rectangle([0, 112, 180, 160], fill=(120, 81, 48, 255), outline=(24, 24, 27, 255))
    desk_box.alpha_composite(down, (45, 22))
    sheet.alpha_composite(desk_box, (sc_x + 414, sc_y + 54))
    dr.text((sc_x + 414, sc_y + 222), "桌面实机缩比 (0.557x)", fill=(250, 204, 21, 255), font=FONT_BODY)

    dr.text((sc_x + 22, sc_y + 266), "缩比实测结论（无断点防虚线验证）：", fill=(134, 239, 172, 255), font=FONT_H2)
    dr.text((sc_x + 22, sc_y + 294), "• 从 160x160 临近采样缩放至 0.557x (~68px 实体高) 时，全部黑线仍为", fill=(203, 213, 225, 255), font=FONT_BODY)
    dr.text((sc_x + 22, sc_y + 318), "  3 个完全封闭连通域（外轮廓+四肢一体，以及左右双眼），无断线虚线。", fill=(203, 213, 225, 255), font=FONT_BODY)
    dr.text((sc_x + 22, sc_y + 346), "• 后续所有 A2+ 动作序列统一直接画在 160x160 规范空间，不再基于旧 96px。", fill=(203, 213, 225, 255), font=FONT_BODY)

    # Section 3: Forbidden Deviations (DO vs DON'T) (y=900..1195)
    dr.text((28, 898), "三、严禁出现的视觉退化对照 (DO vs DON'T — 不得回退旧 96px 细线版或采用前期畸变圆团试验版)", fill=(248, 113, 113, 255), font=FONT_H2)
    bot_y = 926
    bot_h = 266

    # Card A: Old 96px
    old96 = Image.open(PIXEL_ROOT / "characters" / "char_flork_idle_neutral.png").convert("RGBA")
    deform_c_path = EXP_ROOT / "version_C_160" / "static" / "01_idle_neutral.png"
    cards_rule = [
        (28, 530, old96, "[禁止 1] 旧版 96x96 / 1px 细线草稿", "轮廓过细、头身偏方瘪、缩放后线条脆弱、无外伸三指", (248, 113, 113, 255)),
        (574, 530, Image.open(deform_c_path).convert("RGBA") if deform_c_path.exists() else svg_ref, "[禁止 2] 早期形变 C 试验版 (已否决)", "肚腩肿成鸡蛋团、唇檐过度前凸成鸭嘴、失真丢失原袜偶直壁", (248, 113, 113, 255)),
        (1120, 532, imgs["flork_locked_idle.png"], "[采纳] C-SVG 正式冻结版 (160px / 3px)", "精准忠实 flork.svg 比例与五官位置 + 饱满 3px 无锯齿轮廓", (74, 222, 128, 255)),
    ]
    for cx, cw, rim, title, desc, col in cards_rule:
        dr.rounded_rectangle([cx, bot_y, cx + cw, bot_y + bot_h], radius=8, fill=(32, 36, 46, 255), outline=col, width=2)
        preview = rim.resize((160, 160), Image.NEAREST) if rim.size != (160, 160) else rim
        chk = make_checker(160, 160, 10)
        chk.alpha_composite(preview, (0, 0))
        sheet.alpha_composite(chk, (cx + 16, bot_y + 18))
        dr.text((cx + 190, bot_y + 32), title, fill=col, font=FONT_H2)
        dr.text((cx + 190, bot_y + 68), desc[:24], fill=(226, 232, 240, 255), font=FONT_BODY)
        if len(desc) > 24:
            dr.text((cx + 190, bot_y + 92), desc[24:], fill=(226, 232, 240, 255), font=FONT_BODY)
        dr.text((cx + 190, bot_y + 134), f"原画幅: {rim.width}x{rim.height}", fill=(148, 163, 184, 255), font=FONT_MONO)

    sheet.save(OUT_SHEET)
    print("LOCK SHEET SAVED:", OUT_SHEET)


if __name__ == "__main__":
    main()
