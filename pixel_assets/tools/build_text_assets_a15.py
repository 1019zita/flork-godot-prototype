# -*- coding: utf-8 -*-
"""
Phase A1.5 Step 4: 使用统一位图字体系统 (pixel_font.py) 彻底重做文字类资产
输出目录：
- pixel_assets/signs/                 (8 个重做及新增摊位主木牌与品类牌)
- pixel_assets/signs/labels/          (10 个价格 / 品级 / 状态小标签)
- pixel_assets/dialogue_bubbles/      (10 个统一排版风格与高可读性的对话气泡)
- pixel_assets/text_previews/         (5 张高清预览与旧版 vs 新版对比展板，含旧版备份 legacy_before/)

严格禁止任何手拼字母，100% 由 FONT_A (display_6x8) 与 FONT_B (ui_5x7) 渲染并做边界防截断校验。
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Callable, List, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont

from pixel_font import FONT_A, FONT_B, BitmapFontSpec, draw_text, render_text_bitmap

PIXEL_ROOT = Path(r"c:\Users\ASUS\Desktop\flork\pixel_assets")
SIGNS_DIR = PIXEL_ROOT / "signs"
LABELS_DIR = SIGNS_DIR / "labels"
BUBBLES_DIR = PIXEL_ROOT / "dialogue_bubbles"
PREV_DIR = PIXEL_ROOT / "text_previews"
LEGACY_DIR = PREV_DIR / "legacy_before"

RGBA = Tuple[int, int, int, int]

C_OUT = (24, 24, 27, 255)
C_WHITE = (255, 255, 255, 255)
C_BUBBLE_SH = (203, 213, 225, 255)
C_CREAM = (254, 243, 199, 255)
C_CREAM_EDGE = (253, 230, 138, 255)

C_WOOD_HI = (180, 118, 68, 255)
C_WOOD_MID = (146, 86, 46, 255)
C_WOOD_DK = (102, 56, 28, 255)

C_GREEN = (21, 128, 61, 255)
C_GREEN_HI = (34, 197, 94, 255)
C_GREEN_SPEC = (240, 253, 244, 255)
C_GREEN_DARK = (6, 78, 59, 255)

C_RED = (220, 38, 38, 255)
C_RED_DK = (153, 27, 27, 255)
C_GOLD = (245, 158, 11, 255)
C_GOLD_HI = (254, 240, 138, 255)
C_SLATE = (71, 85, 105, 255)
C_BLUE = (37, 99, 235, 255)
C_ICY = (186, 230, 253, 255)


def load_ui_font(size: int, bold: bool = False):
    cands = [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"] if bold else [r"C:\Windows\Fonts\msyh.ttc"]
    for fp in cands:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def backup_legacy_text_assets() -> None:
    LEGACY_DIR.mkdir(parents=True, exist_ok=True)
    for fn in [
        "sign_browse_freely.png",
        "sign_goal_imperial_green.png",
        "sign_one_cut_rich_or_broke.png",
        "bubble_cutting.png",
        "bubble_looks_good.png",
        "bubble_oops.png",
        "bubble_opened_green.png",
        "bubble_waiting.png",
    ]:
        src = SIGNS_DIR / fn
        dst = LEGACY_DIR / fn
        if src.exists() and not dst.exists():
            shutil.copy2(src, dst)
        # 将老旧错字泡从 signs/ 移出避免混用（已保留在 legacy_before 供前后对比）
        if fn.startswith("bubble_") and src.exists() and dst.exists():
            src.unlink()


# -------------------- 微型像素图标组件 (9x9 ~ 13x11) --------------------

def icon_gem_green() -> Image.Image:
    im = Image.new("RGBA", (11, 9), (0, 0, 0, 0))
    rows = [
        "..ooooooo..",
        ".oHMMMMMMo.",
        "oSHMMMMMMDo",
        "oHMMMMMMMDo",
        ".oMMMMMMDo.",
        "..oMMMMDo..",
        "...oMDDo...",
        "....ooo....",
    ]
    pal = {"o": C_GREEN_DARK, "S": C_GREEN_SPEC, "H": (134, 239, 172, 255), "M": C_GREEN_HI, "D": C_GREEN}
    px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                px[x, y] = pal[c]
    return im


def icon_hourglass() -> Image.Image:
    im = Image.new("RGBA", (9, 11), (0, 0, 0, 0))
    rows = [
        "ooooooooo",
        ".oGGGGGo.",
        ".o.GGG.o.",
        "..o.G.o..",
        "...o.o...",
        "..o.G.o..",
        ".o..G..o.",
        ".o.GGGo..",
        "oGGGGGGGo",
        "ooooooooo",
    ]
    pal = {"o": C_OUT, "G": C_GOLD}
    px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                px[x, y] = pal[c]
    return im


def icon_saw_blade() -> Image.Image:
    im = Image.new("RGBA", (11, 11), (0, 0, 0, 0))
    rows = [
        "....o.o....",
        "..oSSSSSo..",
        ".oSMMMMSSo.",
        "oSMMMMMMMSo",
        ".SMMoooMMS.",
        "oSMMoMoMMSo",
        ".SMMoooMMS.",
        "oSMMMMMMMSo",
        ".oDDDDDDDo.",
        "..oDDDDDo..",
        "....o.o....",
    ]
    pal = {"o": C_OUT, "S": (226, 232, 240, 255), "M": (148, 163, 184, 255), "D": (100, 116, 139, 255)}
    px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                px[x, y] = pal[c]
    return im


def icon_cracked_stone() -> Image.Image:
    im = Image.new("RGBA", (11, 9), (0, 0, 0, 0))
    rows = [
        "..ooo.ooo..",
        ".oHHo.oMMo.",
        "oHHMo.oMMDo",
        "oMMDo.oDDDo",
        ".oDDo.oDDo.",
        "..oo...oo..",
    ]
    pal = {"o": C_OUT, "H": (161, 161, 170, 255), "M": (113, 113, 122, 255), "D": (63, 63, 70, 255)}
    px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                px[x, y + 1] = pal[c]
    return im


def icon_spark_check() -> Image.Image:
    im = Image.new("RGBA", (11, 11), (0, 0, 0, 0))
    rows = [
        ".....G.....",
        "....GGG....",
        "...GLLLG...",
        ".GGGGSGGGG.",
        "GGLLLLLLLGG",
        ".GGGGSGGGG.",
        "...GLLLG...",
        "....GGG....",
        ".....G.....",
    ]
    pal = {"G": C_GREEN, "L": C_GREEN_HI, "S": C_GREEN_SPEC}
    px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                px[x, y + 1] = pal[c]
    return im


def icon_crown() -> Image.Image:
    im = Image.new("RGBA", (11, 7), (0, 0, 0, 0))
    rows = [
        "o...ooo...o",
        "oH..oHo..Ho",
        "oGo.oGo.oGo",
        "oGGGGGGGGGo",
        "oDDDDDDDDDo",
        ".ooooooooo.",
    ]
    pal = {"o": (92, 45, 8, 255), "H": C_GOLD_HI, "G": C_GOLD, "D": (180, 83, 9, 255)}
    px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                px[x, y + 1] = pal[c]
    return im


def icon_raw_rock() -> Image.Image:
    im = Image.new("RGBA", (11, 9), (0, 0, 0, 0))
    rows = [
        "...ooooo...",
        ".ooHHHHMoo.",
        "oHHoMMMoMDo",
        "oMMoDDDoDDo",
        ".ooDDDDDoo.",
        "...ooooo...",
    ]
    pal = {"o": C_OUT, "H": (168, 168, 178, 255), "M": (115, 118, 128, 255), "D": (78, 80, 90, 255)}
    px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                px[x, y + 1] = pal[c]
    return im


def icon_bangle() -> Image.Image:
    im = Image.new("RGBA", (11, 9), (0, 0, 0, 0))
    rows = [
        "..ooooooo..",
        ".oSHMMMHHo.",
        "oSHo...oDDo",
        "oMMo...oDDo",
        ".oDDDDDDDo.",
        "..ooooooo..",
    ]
    pal = {"o": C_GREEN_DARK, "S": C_GREEN_SPEC, "H": (134, 239, 172, 255), "M": C_GREEN_HI, "D": C_GREEN}
    px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                px[x, y + 1] = pal[c]
    return im


def icon_star() -> Image.Image:
    im = Image.new("RGBA", (9, 9), (0, 0, 0, 0))
    rows = [
        "....o....",
        "...oHo...",
        "oooHGHooo",
        ".oGGGGGGo",
        "..oGGGGGo",
        "..oGG.GG.",
        ".oD....Do",
    ]
    pal = {"o": (120, 53, 15, 255), "H": C_GOLD_HI, "G": C_GOLD, "D": (180, 83, 9, 255)}
    px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                px[x, y + 1] = pal[c]
    return im


# -------------------- 1. 统一木牌 / 招牌生成 (signs/: 8 件) --------------------

def draw_wooden_sign_frame(w: int, board_h: int, total_h: int, frame_hi=C_WOOD_HI, frame_mid=C_WOOD_MID, frame_dk=C_WOOD_DK, inner_bg=C_CREAM) -> Image.Image:
    """绘制带有立柱支撑、上下立面分层和米黄清洁内区的摊位木牌。"""
    im = Image.new("RGBA", (w, total_h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    # 双腿立柱 (比例居中)
    leg_lx = max(12, int(w * 0.22))
    leg_rx = min(w - 16, int(w * 0.78) - 4)
    dr.rectangle([leg_lx, board_h - 1, leg_lx + 4, total_h - 3], fill=frame_mid, outline=C_OUT)
    dr.rectangle([leg_rx, board_h - 1, leg_rx + 4, total_h - 3], fill=frame_mid, outline=C_OUT)
    dr.rectangle([leg_lx - 3, total_h - 4, leg_lx + 7, total_h - 1], fill=frame_dk, outline=C_OUT)
    dr.rectangle([leg_rx - 3, total_h - 4, leg_rx + 7, total_h - 1], fill=frame_dk, outline=C_OUT)

    # 牌框外框 + 斜切像素倒角
    dr.rectangle([2, 3, w - 3, board_h], fill=frame_mid, outline=C_OUT)
    dr.line([(3, 4), (w - 4, 4)], fill=frame_hi, width=1)
    dr.line([(3, board_h - 1), (w - 4, board_h - 1)], fill=frame_dk, width=1)
    # 清除四角 1px 做圆润像素倒角
    for px_c, py_c in [(2, 3), (w - 3, 3), (2, board_h), (w - 3, board_h)]:
        im.putpixel((px_c, py_c), (0, 0, 0, 0))
    for px_c, py_c in [(3, 4), (w - 4, 4), (3, board_h - 1), (w - 4, board_h - 1)]:
        im.putpixel((px_c, py_c), C_OUT)

    # 洁净内版面 (上下安全边距清晰)
    dr.rectangle([6, 7, w - 7, board_h - 4], fill=inner_bg, outline=frame_dk)
    # 轻微红角饰钉 (仅点缀角落 1px 不干扰文字)
    for px_c, py_c in [(8, 9), (w - 9, 9), (8, board_h - 6), (w - 9, board_h - 6)]:
        im.putpixel((px_c, py_c), frame_dk)
    return im


def build_signs() -> List[Tuple[str, str, str]]:
    SIGNS_DIR.mkdir(parents=True, exist_ok=True)
    records = []

    def assert_fits(txt: str, font: BitmapFontSpec, max_w: int) -> int:
        tw, _ = font.measure_line(txt)
        if tw > max_w:
            raise AssertionError(f"牌面文字 {txt!r} 宽 {tw}px 超出内框允许宽度 {max_w}px！")
        return tw

    # 1. sign_browse_freely.png (重写原错字乱牌 -> 84x56, 加高内框避开木框底边)
    w, bh, th = 84, 43, 56
    im = draw_wooden_sign_frame(w, bh, th)
    ic = icon_gem_green()
    im.alpha_composite(ic, ((w - ic.width) // 2, 9))
    t1 = "BROWSE"
    t2 = "FREELY!"
    w1 = assert_fits(t1, FONT_A, w - 18)
    w2 = assert_fits(t2, FONT_B, w - 18)
    assert 30 + FONT_B.height <= bh - 5, "FREELY! 纵坐标越界"
    draw_text(im, (w - w1) // 2, 20, t1, font=FONT_A, color=C_OUT)
    draw_text(im, (w - w2) // 2, 30, t2, font=FONT_B, color=C_GREEN)
    im.save(SIGNS_DIR / "sign_browse_freely.png")
    records.append(("主牌重做", "sign_browse_freely.png", "修复旧版挤框截断，Font A + B 清晰双行"))

    # 2. sign_goal_imperial_green.png (重写原被砍成 "GOAL: GRE" 乱牌 -> 114x54)
    w, bh, th = 114, 40, 54
    im = draw_wooden_sign_frame(w, bh, th, frame_hi=C_GOLD_HI, frame_mid=C_GOLD, frame_dk=(161, 82, 8, 255))
    cr = icon_crown()
    top_str = "GOAL:"
    wt = FONT_B.measure_line(top_str)[0]
    gap_ic = 4
    sx_top = (w - (cr.width + gap_ic + wt)) // 2
    im.alpha_composite(cr, (sx_top, 10))
    draw_text(im, sx_top + cr.width + gap_ic, 10, top_str, font=FONT_B, color=(146, 64, 14, 255))
    bot_str = "IMPERIAL GREEN"
    wb = assert_fits(bot_str, FONT_A, w - 18)
    draw_text(im, (w - wb) // 2, 24, bot_str, font=FONT_A, color=C_GREEN, shadow_color=C_CREAM_EDGE, shadow_offset=(0, 1))
    im.save(SIGNS_DIR / "sign_goal_imperial_green.png")
    records.append(("主牌重做", "sign_goal_imperial_green.png", "修复旧版截断成 GOAL: GRE，完整显示 IMPERIAL GREEN"))

    # 3. sign_one_cut_rich_or_broke.png (重写原被截断成 "1 [] CU RICH!" -> 112x54)
    w, bh, th = 112, 40, 54
    im = draw_wooden_sign_frame(w, bh, th, frame_hi=(248, 113, 113, 255), frame_mid=C_RED, frame_dk=C_RED_DK)
    s_top = "1 CUT:"
    ic_l = icon_cracked_stone()
    ic_r = icon_gem_green()
    wtop = FONT_A.measure_line(s_top)[0]
    tot_t = ic_l.width + 4 + wtop + 4 + ic_r.width
    tx0 = (w - tot_t) // 2
    im.alpha_composite(ic_l, (tx0, 11))
    draw_text(im, tx0 + ic_l.width + 4, 11, s_top, font=FONT_A, color=C_OUT)
    im.alpha_composite(ic_r, (tx0 + ic_l.width + 4 + wtop + 4, 11))
    # 第二行三色拼接: RICH / OR / BROKE!
    p1, p2, p3 = "RICH ", "OR ", "BROKE!"
    tot_b = FONT_B.measure_line(p1 + p2 + p3)[0]
    assert tot_b <= w - 16
    bx = (w - tot_b) // 2
    bx += draw_text(im, bx, 25, p1, font=FONT_B, color=C_GREEN) + FONT_B.tracking
    bx += draw_text(im, bx, 25, p2, font=FONT_B, color=C_OUT) + FONT_B.tracking
    draw_text(im, bx, 25, p3, font=FONT_B, color=C_SLATE)
    im.save(SIGNS_DIR / "sign_one_cut_rich_or_broke.png")
    records.append(("主牌重做", "sign_one_cut_rich_or_broke.png", "完整展现 1 CUT: RICH OR BROKE! 与双色状态对比"))

    # 4. sign_raw_stones.png (新品类牌 -> 84x48)
    w, bh, th = 84, 34, 48
    im = draw_wooden_sign_frame(w, bh, th)
    ic = icon_raw_rock()
    s1 = "RAW STONES"
    w1 = assert_fits(s1, FONT_B, w - 16)
    im.alpha_composite(ic, ((w - ic.width) // 2, 10))
    draw_text(im, (w - w1) // 2, 21, s1, font=FONT_B, color=C_OUT)
    im.save(SIGNS_DIR / "sign_raw_stones.png")
    records.append(("新增牌子", "sign_raw_stones.png", "毛石原石品类分区牌"))

    # 5. sign_fine_jade.png (新品类牌 -> 84x48)
    w, bh, th = 84, 34, 48
    im = draw_wooden_sign_frame(w, bh, th)
    ic = icon_bangle()
    s1 = "FINE JADE"
    w1 = assert_fits(s1, FONT_B, w - 16)
    im.alpha_composite(ic, ((w - ic.width) // 2, 10))
    draw_text(im, (w - w1) // 2, 21, s1, font=FONT_B, color=C_GREEN)
    im.save(SIGNS_DIR / "sign_fine_jade.png")
    records.append(("新增牌子", "sign_fine_jade.png", "精抛手镯玉件品类牌"))

    # 6. sign_open.png (新营业挂牌 -> 68x36)
    w, h = 68, 36
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # 挂绳与吊钉
    dr.line([(w // 2, 1), (16, 11)], fill=C_WOOD_DK, width=1)
    dr.line([(w // 2, 1), (w - 17, 11)], fill=C_WOOD_DK, width=1)
    dr.ellipse([w // 2 - 2, 0, w // 2 + 2, 4], fill=C_GOLD, outline=C_OUT)
    dr.rectangle([6, 10, w - 7, h - 4], fill=C_GREEN, outline=C_OUT)
    dr.rectangle([9, 13, w - 10, h - 7], fill=C_GREEN_DARK, outline=C_GOLD)
    s_open = "OPEN!"
    wo = assert_fits(s_open, FONT_A, w - 24)
    draw_text(im, (w - wo) // 2, 17, s_open, font=FONT_A, color=C_CREAM, shadow_color=C_OUT)
    im.save(SIGNS_DIR / "sign_open.png")
    records.append(("新增牌子", "sign_open.png", "翠绿金边营业挂牌 OPEN!"))

    # 7. sign_grade_imperial.png (奢华玉石品级牌 -> 88x42)
    w, h = 88, 42
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rectangle([2, 3, w - 3, h - 4], fill=(24, 34, 30, 255), outline=C_OUT)
    dr.rectangle([5, 6, w - 6, h - 7], fill=(15, 42, 32, 255), outline=C_GOLD)
    s1 = "GRADE A+"
    s2 = "IMPERIAL"
    w1 = assert_fits(s1, FONT_B, w - 16)
    w2 = assert_fits(s2, FONT_A, w - 16)
    draw_text(im, (w - w1) // 2, 11, s1, font=FONT_B, color=C_GOLD_HI)
    draw_text(im, (w - w2) // 2, 22, s2, font=FONT_A, color=C_GREEN_HI, shadow_color=C_OUT)
    im.save(SIGNS_DIR / "sign_grade_imperial.png")
    records.append(("新增牌子", "sign_grade_imperial.png", "高货鉴定等级铭牌"))

    # 8. sign_sold_out.png (红色打烊/售罄牌 -> 80x40)
    w, h = 80, 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rectangle([3, 8, w - 4, h - 6], fill=C_CREAM, outline=C_OUT)
    dr.rectangle([6, 11, w - 7, h - 9], fill=(254, 226, 226, 255), outline=C_RED)
    s1 = "SOLD OUT"
    w1 = assert_fits(s1, FONT_A, w - 18)
    draw_text(im, (w - w1) // 2, 16, s1, font=FONT_A, color=C_RED, shadow_color=C_OUT)
    im.save(SIGNS_DIR / "sign_sold_out.png")
    records.append(("新增牌子", "sign_sold_out.png", "红框警示售罄木牌"))

    return records


# -------------------- 2. 小型价格 / 品级 / 状态标签 (signs/labels/: 10 件) --------------------

def draw_pill_tag(text: str, bg: RGBA, border: RGBA, fg: RGBA, font: BitmapFontSpec = FONT_B, notched: bool = False) -> Image.Image:
    tw, th = font.measure_line(text)
    pad_x = 6 if not notched else 8
    pad_y = 3
    w = tw + pad_x * 2
    h = th + pad_y * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, w - 1, h - 1], fill=bg, outline=border)
    # 像素圆角裁除并内补封口描边点
    for px_c, py_c in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        im.putpixel((px_c, py_c), (0, 0, 0, 0))
    for px_c, py_c in [(1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)]:
        im.putpixel((px_c, py_c), border)
    if notched:
        # 左侧价签挂孔
        im.putpixel((3, h // 2), border)
        tx = pad_x + 1
    else:
        tx = pad_x
    draw_text(im, tx, pad_y, text, font=font, color=fg)
    return im


def build_labels() -> List[Tuple[str, str, str]]:
    LABELS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("tag_price_100.png", "PRICE: 100", C_CREAM, C_WOOD_DK, C_OUT, True, "价签: 100"),
        ("tag_price_500.png", "PRICE: 500", C_CREAM, C_WOOD_DK, C_OUT, True, "价签: 500"),
        ("tag_price_999.png", "PRICE: 999!", (254, 240, 138, 255), (161, 82, 8, 255), C_RED_DK, True, "高价木质吊牌 999!"),
        ("tag_grade_a_plus.png", "GRADE A+", C_GREEN_DARK, C_OUT, C_GREEN_SPEC, False, "品级标签 A+"),
        ("tag_grade_s.png", "GRADE S!!", (30, 27, 75, 255), C_GOLD, C_GOLD_HI, False, "顶级品相 S!!"),
        ("tag_grade_icy.png", "ICY JADE", (224, 242, 254, 255), (14, 116, 144, 255), (12, 74, 110, 255), False, "冰种分类标签"),
        ("tag_cat_raw.png", "RAW", (82, 84, 94, 255), C_OUT, C_WHITE, False, "未切毛石标签"),
        ("tag_status_new.png", "NEW!", C_GREEN, C_OUT, C_WHITE, False, "上新角标 NEW!"),
        ("tag_status_sold.png", "SOLD", C_RED, C_OUT, C_WHITE, False, "已售角标 SOLD"),
        ("tag_plus_100.png", "+100", C_GOLD, C_OUT, C_OUT, False, "收益加分飘字 +100"),
    ]
    records = []
    for fn, txt, bg, bd, fg, notch, desc in specs:
        im = draw_pill_tag(txt, bg, bd, fg, font=FONT_B, notched=notch)
        im.save(LABELS_DIR / fn)
        records.append(("小标签", fn, desc))
    return records


# -------------------- 3. 对话气泡重做 (dialogue_bubbles/: 10 件) --------------------

def draw_speech_bubble(
    text: str,
    fg_color: RGBA,
    icon: Optional[Image.Image] = None,
    accent_border: RGBA = C_OUT,
    fill_bg: RGBA = C_WHITE,
    tail_dir: str = "bottom_left",
) -> Image.Image:
    """
    自适应尺寸、绝不截断、统一边框厚度的对话框气泡。
    保留底部 5px 气泡尖角指向说话者，文本严格使用 FONT_B 像素居中。
    """
    tw, th = FONT_B.measure_line(text)
    iw, ih = icon.size if icon is not None else (0, 0)
    gap_ic = 4 if icon is not None else 0
    content_w = iw + gap_ic + tw
    pad_x = 8
    pad_y = 7
    box_w = max(48, content_w + pad_x * 2)
    box_h = max(23, max(th, ih) + pad_y * 2)
    tail_h = 6
    total_h = box_h + tail_h

    im = Image.new("RGBA", (box_w, total_h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    # 主体圆角矩形 + 右下微内阴影造立体纸感
    dr.rectangle([0, 0, box_w - 1, box_h - 1], fill=fill_bg, outline=accent_border)
    dr.line([(2, box_h - 2), (box_w - 3, box_h - 2)], fill=C_BUBBLE_SH, width=1)
    dr.line([(box_w - 2, 2), (box_w - 2, box_h - 3)], fill=C_BUBBLE_SH, width=1)

    # 四角 1px 圆角切除并内补描边点
    for px_c, py_c in [(0, 0), (box_w - 1, 0), (0, box_h - 1), (box_w - 1, box_h - 1)]:
        im.putpixel((px_c, py_c), (0, 0, 0, 0))
    for px_c, py_c in [(1, 1), (box_w - 2, 1), (1, box_h - 2), (box_w - 2, box_h - 2)]:
        im.putpixel((px_c, py_c), accent_border)

    # 下方气泡尖角 (干净利落的像素折角)
    tx = 12 if tail_dir == "bottom_left" else box_w - 18
    for row_i, span in enumerate([5, 4, 3, 2, 1]):
        yy = box_h - 1 + row_i
        if row_i == 0:
            for dx in range(span + 1):
                im.putpixel((tx + dx, yy), fill_bg)
        elif row_i < 4:
            im.putpixel((tx + 1, yy), accent_border)
            for dx in range(2, span + 1):
                im.putpixel((tx + dx, yy), fill_bg)
            im.putpixel((tx + span + 1, yy), accent_border)
        else:
            im.putpixel((tx, yy), accent_border)
            im.putpixel((tx + 1, yy), accent_border)

    # 垂直居中放置图标与 FONT_B 文字
    cx0 = (box_w - content_w) // 2
    if icon is not None:
        im.alpha_composite(icon, (cx0, (box_h - ih) // 2))
        text_x = cx0 + iw + gap_ic
    else:
        text_x = cx0
    text_y = (box_h - th) // 2
    draw_text(im, text_x, text_y, text, font=FONT_B, color=fg_color)
    return im


def build_bubbles() -> List[Tuple[str, str, str]]:
    BUBBLES_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("bubble_waiting.png", "WAITING...", C_OUT, icon_hourglass(), C_OUT, "重做旧版 2点省略，标准 3点 WAITING..."),
        ("bubble_cutting.png", "CUTTING!", C_OUT, icon_saw_blade(), C_OUT, "重做锯片+FONT_B 高清晰 CUTTING!"),
        ("bubble_opened_green.png", "GREEN!!", C_GREEN, icon_gem_green(), C_GREEN_DARK, "修复旧版大小写混杂 GREEn!! -> GREEN!!"),
        ("bubble_looks_good.png", "LOOKS GOOD", C_GREEN, icon_spark_check(), C_OUT, "修复旧版只画 GOOD! 丢失 LOOKS 的缺陷"),
        ("bubble_oops.png", "OOPS...", C_RED, icon_cracked_stone(), C_OUT, "修复碎石间距，紧凑干净 OOPS..."),
        ("bubble_checking.png", "CHECKING...", C_BLUE, icon_raw_rock(), C_OUT, "新增审石/照灯观察状态气泡"),
        ("bubble_nice_cut.png", "NICE CUT!", C_GREEN, icon_spark_check(), C_OUT, "新增切面评价正面反馈气泡"),
        ("bubble_no_luck.png", "NO LUCK...", C_SLATE, icon_cracked_stone(), C_OUT, "新增切垮摊手叹气气泡"),
        ("bubble_sold.png", "SOLD!", C_RED, icon_star(), C_OUT, "新增成交喜报气泡"),
        ("bubble_wow.png", "WOW!!", (180, 83, 9, 255), icon_star(), C_GOLD, "新增爆出极品惊喜气泡"),
    ]
    records = []
    for fn, txt, fg, ic, bd, desc in specs:
        im = draw_speech_bubble(txt, fg, ic, accent_border=bd)
        im.save(BUBBLES_DIR / fn)
        records.append(("气泡", fn, desc))
    return records


# -------------------- 4. 预览与前后对比展板 --------------------

def make_checker(w: int, h: int, cell: int = 8) -> Image.Image:
    im = Image.new("RGBA", (w, h), (38, 42, 52, 255))
    dr = ImageDraw.Draw(im)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 1:
                dr.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(46, 51, 63, 255))
    return im


def render_grid_preview(title: str, subtitle: str, items: List[Tuple[str, Path, str]], out_path: Path, cols: int = 4, zoom: int = 3) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fh1 = load_ui_font(20, True)
    fh2 = load_ui_font(13, True)
    fbody = load_ui_font(12, False)

    max_w = max(Image.open(p).width for _, p, _ in items)
    max_h = max(Image.open(p).height for _, p, _ in items)
    # 若木牌较高（如 56px），自动匹配 2x/3x 与充足框高确保立柱完整入画
    box_h = max(118, max_h * 2 + 22)
    cell_w = max(320, max_w * zoom + 44)
    cell_h = box_h + 84
    rows = (len(items) + cols - 1) // cols
    W = cols * cell_w + 48
    H = 92 + rows * cell_h + 20

    board = Image.new("RGBA", (W, H), (22, 24, 30, 255))
    dr = ImageDraw.Draw(board)
    dr.rectangle([0, 0, W, 76], fill=(16, 18, 24, 255))
    dr.line([(0, 76), (W, 76)], fill=(250, 204, 21, 255), width=2)
    dr.text((24, 14), title, fill=(248, 250, 252, 255), font=fh1)
    dr.text((24, 44), subtitle, fill=(148, 163, 184, 255), font=fbody)

    for idx, (cat, fp, desc) in enumerate(items):
        r = idx // cols
        c = idx % cols
        ox = 24 + c * cell_w
        oy = 92 + r * cell_h
        dr.rounded_rectangle([ox, oy, ox + cell_w - 14, oy + cell_h - 14], radius=6, fill=(32, 36, 46, 255), outline=(66, 74, 90, 255))

        im = Image.open(fp).convert("RGBA")
        sc = zoom
        while sc > 1 and (im.width * sc > cell_w - 40 or im.height * sc > box_h - 8):
            sc -= 1
        im_z = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        chk = make_checker(cell_w - 34, box_h, 8)
        chk.alpha_composite(im_z, ((chk.width - im_z.width) // 2, (chk.height - im_z.height) // 2))
        board.alpha_composite(chk, (ox + 10, oy + 12))

        dr.text((ox + 12, oy + box_h + 20), f"{fp.name} ({im.width}x{im.height} · {sc}x)", fill=(250, 204, 21, 255), font=fh2)
        dr.text((ox + 12, oy + box_h + 40), desc, fill=(203, 213, 225, 255), font=fbody)

    board.save(out_path)
    print("TEXT PREVIEW SAVED:", out_path)


def render_old_vs_new_text_board(out_path: Path) -> None:
    fh1 = load_ui_font(20, True)
    fh2 = load_ui_font(14, True)
    fbody = load_ui_font(12, False)

    pairs = [
        ("摊位引导牌", LEGACY_DIR / "sign_browse_freely.png", "旧: 窄牌挤字 W/S 歪斜", SIGNS_DIR / "sign_browse_freely.png", "新: Font A+B 舒展双行 BROWSE FREELY!"),
        ("核心目标牌", LEGACY_DIR / "sign_goal_imperial_green.png", "旧: 严重截断成 'GOAL: GRE'", SIGNS_DIR / "sign_goal_imperial_green.png", "新: 完整清晰 'GOAL: IMPERIAL GREEN'"),
        ("切石警示牌", LEGACY_DIR / "sign_one_cut_rich_or_broke.png", "旧: 截断成 '1 [] CU RICH!'", SIGNS_DIR / "sign_one_cut_rich_or_broke.png", "新: 完整 '1 CUT: RICH OR BROKE!'"),
        ("开窗爆绿泡", LEGACY_DIR / "bubble_opened_green.png", "旧: GREEn!! 末尾错用小写 n", BUBBLES_DIR / "bubble_opened_green.png", "新: 统一 Font B 标准大写 GREEN!!"),
        ("好评反馈泡", LEGACY_DIR / "bubble_looks_good.png", "旧: 丢失 LOOKS 只剩 GOOD!", BUBBLES_DIR / "bubble_looks_good.png", "新: 完整清晰 LOOKS GOOD + 翡翠星标"),
        ("切石状态泡", LEGACY_DIR / "bubble_cutting.png", "旧: 不均匀手点 T/U + 空荡白框", BUBBLES_DIR / "bubble_cutting.png", "新: 紧凑平衡图标+标准字母 CUTTING!"),
        ("待机状态泡", LEGACY_DIR / "bubble_waiting.png", "旧: WAITING.. 只剩2点且N字发软", BUBBLES_DIR / "bubble_waiting.png", "新: 清晰沙漏 + 严格三点 WAITING..."),
        ("切垮叹气泡", LEGACY_DIR / "bubble_oops.png", "旧: 散宽 O O P S 间距失控", BUBBLES_DIR / "bubble_oops.png", "新: 等宽字距 1px 清晰紧凑 OOPS..."),
    ]

    W = 1420
    H = 92 + len(pairs) * 144 + 20
    board = Image.new("RGBA", (W, H), (22, 24, 30, 255))
    dr = ImageDraw.Draw(board)
    dr.rectangle([0, 0, W, 76], fill=(16, 18, 24, 255))
    dr.line([(0, 76), (W, 76)], fill=(244, 63, 94, 255), width=2)
    dr.text((24, 14), "文字资产前后重做全对照 (旧版手拼乱字 8 件 vs Phase A1.5 统一位图字体重制版 · 2.5x/3x 实放大)", fill=(248, 250, 252, 255), font=fh1)
    dr.text((24, 44), "彻底解决旧版文字截断 (GOAL: GRE / CU)、大小写错混 (GREEn)、字距不一、省略号漏点与手拼锯齿问题", fill=(148, 163, 184, 255), font=fbody)

    for idx, (label, old_p, old_d, new_p, new_d) in enumerate(pairs):
        y = 92 + idx * 144
        dr.rounded_rectangle([24, y, W - 24, y + 132], radius=6, fill=(30, 34, 44, 255), outline=(66, 74, 90, 255))
        dr.text((40, y + 52), label, fill=(250, 204, 21, 255), font=fh2)

        o_im = Image.open(old_p).convert("RGBA")
        o_sc = 2
        o_z = o_im.resize((o_im.width * o_sc, o_im.height * o_sc), Image.NEAREST)
        chk1 = make_checker(190, 114, 8)
        chk1.alpha_composite(o_z, ((190 - o_z.width) // 2, (114 - o_z.height) // 2))
        board.alpha_composite(chk1, (170, y + 9))
        dr.text((374, y + 36), f"OLD ({o_im.width}x{o_im.height})", fill=(248, 113, 113, 255), font=fh2)
        dr.text((374, y + 62), old_d, fill=(148, 163, 184, 255), font=fbody)

        dr.text((640, y + 48), "-->", fill=(74, 222, 128, 255), font=fh1)

        n_im = Image.open(new_p).convert("RGBA")
        n_sc = 2 if (n_im.width >= 90 or n_im.height >= 48) else 3
        n_z = n_im.resize((n_im.width * n_sc, n_im.height * n_sc), Image.NEAREST)
        chk2 = make_checker(270, 118, 8)
        chk2.alpha_composite(n_z, ((270 - n_z.width) // 2, (118 - n_z.height) // 2))
        board.alpha_composite(chk2, (720, y + 7))
        dr.text((1008, y + 36), f"NEW ({n_im.width}x{n_im.height} · {n_sc}x)", fill=(74, 222, 128, 255), font=fh2)
        dr.text((1008, y + 62), new_d, fill=(226, 232, 240, 255), font=fbody)

    board.save(out_path)
    print("TEXT COMPARISON SAVED:", out_path)


def main() -> None:
    backup_legacy_text_assets()
    sign_rec = build_signs()
    label_rec = build_labels()
    bubble_rec = build_bubbles()

    print(f"TEXT ASSETS DONE: signs={len(sign_rec)}, labels={len(label_rec)}, bubbles={len(bubble_rec)}")

    # 复制一份清晰的 FONT ATLAS 到 text_previews/ 方便统一查验
    shutil.copy2(PIXEL_ROOT / "fonts" / "PIXEL_FONT_ATLAS.png", PREV_DIR / "01_font_atlas_and_samples.png")

    render_grid_preview(
        f"摊位主木牌与品类牌总览 (pixel_assets/signs/ · 共 {len(sign_rec)} 件)",
        "全部采用 FONT_A (6x8) + FONT_B (5x7) 精确测宽排版，零文字截断",
        [(c, SIGNS_DIR / f, d) for c, f, d in sign_rec],
        PREV_DIR / "02_signs_preview_board.png",
        cols=4,
        zoom=3,
    )
    render_grid_preview(
        f"对话气泡总览 (pixel_assets/dialogue_bubbles/ · 共 {len(bubble_rec)} 件)",
        "统一白底微阴影气泡框 + 1px 标准字距 + 微缩高辨识像素图标",
        [(c, BUBBLES_DIR / f, d) for c, f, d in bubble_rec],
        PREV_DIR / "03_bubbles_preview_board.png",
        cols=4,
        zoom=3,
    )
    render_grid_preview(
        f"价格 / 品级 / 状态小标签总览 (pixel_assets/signs/labels/ · 共 {len(label_rec)} 件)",
        "微缩货架挂签与品相角标，全部基于 FONT_B 精准对齐基线",
        [(c, LABELS_DIR / f, d) for c, f, d in label_rec],
        PREV_DIR / "04_labels_and_ui_tags_board.png",
        cols=5,
        zoom=3,
    )
    render_old_vs_new_text_board(PREV_DIR / "05_old_vs_new_text_comparison.png")


if __name__ == "__main__":
    main()
