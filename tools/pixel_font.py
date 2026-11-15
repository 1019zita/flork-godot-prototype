# -*- coding: utf-8 -*-
"""
Flork 统一像素位图字体渲染库 (Phase A1.5 Unified Bitmap Pixel Font System)

提供两套零抗锯齿、固定字符集与精确间距的点阵字体：
- FONT_A ("display_6x8"): 粗体招牌标题字体（基高 8px，主竖笔宽 2px），用于摊位立牌、横幅大标题、价格主数字
- FONT_B ("ui_5x7"):      清晰紧凑正文字体（基高 7px，单像素硬笔划），用于对话气泡、状态标签、副标题、等级标牌

覆盖完整标准字符集：
- 大写英文：A - Z
- 数字：0 - 9
- 标点符号：! ? . , : ; - + / 及空格

严禁在代码或资产中手拼散装字母，全部文字精灵必须调用 render_text() / draw_text() 统一合成。
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont

RGBA = Tuple[int, int, int, int]


@dataclass(frozen=True)
class BitmapFontSpec:
    name: str
    height: int
    tracking: int
    space_advance: int
    line_spacing: int
    glyphs: Dict[str, List[str]]

    def glyph_width(self, ch: str) -> int:
        if ch == " ":
            return self.space_advance
        rows = self.glyphs[ch]
        return len(rows[0]) if rows else self.space_advance

    def measure_line(self, text: str) -> Tuple[int, int]:
        if not text:
            return (0, self.height)
        total_w = 0
        for idx, ch in enumerate(text):
            if ch == " ":
                total_w += self.space_advance
            else:
                if ch not in self.glyphs:
                    raise ValueError(f"字符 {ch!r} 不在字体 {self.name} 标准字符集中（仅支持大写 A-Z, 0-9, !?.,:;-+/ 及空格）")
                total_w += self.glyph_width(ch)
            if idx < len(text) - 1:
                total_w += self.tracking
        return (total_w, self.height)

    def measure_multiline(self, lines: List[str], line_gap: Optional[int] = None) -> Tuple[int, int]:
        if not lines:
            return (0, 0)
        gap = self.line_spacing if line_gap is None else line_gap
        max_w = max(self.measure_line(line)[0] for line in lines)
        total_h = len(lines) * self.height + (len(lines) - 1) * gap
        return (max_w, total_h)


# ==============================================================================
# FONT_B: 5x7 清晰标准正文字体（高 7px，等比例收窄 I 与标点，消除多余空隙）
# ==============================================================================
_GLYPHS_B: Dict[str, List[str]] = {
    "A": [
        ".###.",
        "#...#",
        "#...#",
        "#####",
        "#...#",
        "#...#",
        "#...#",
    ],
    "B": [
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#...#",
        "#...#",
        "####.",
    ],
    "C": [
        ".###.",
        "#...#",
        "#....",
        "#....",
        "#....",
        "#...#",
        ".###.",
    ],
    "D": [
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "####.",
    ],
    "E": [
        "#####",
        "#....",
        "#....",
        "####.",
        "#....",
        "#....",
        "#####",
    ],
    "F": [
        "#####",
        "#....",
        "#....",
        "####.",
        "#....",
        "#....",
        "#....",
    ],
    "G": [
        ".###.",
        "#...#",
        "#....",
        "#.###",
        "#...#",
        "#...#",
        ".###.",
    ],
    "H": [
        "#...#",
        "#...#",
        "#...#",
        "#####",
        "#...#",
        "#...#",
        "#...#",
    ],
    "I": [
        "###",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        "###",
    ],
    "J": [
        "..###",
        "...#.",
        "...#.",
        "...#.",
        "#..#.",
        "#..#.",
        ".##..",
    ],
    "K": [
        "#...#",
        "#..#.",
        "#.#..",
        "##...",
        "#.#..",
        "#..#.",
        "#...#",
    ],
    "L": [
        "#...",
        "#...",
        "#...",
        "#...",
        "#...",
        "#...",
        "####",
    ],
    "M": [
        "#...#",
        "##.##",
        "#.#.#",
        "#.#.#",
        "#...#",
        "#...#",
        "#...#",
    ],
    "N": [
        "#...#",
        "##..#",
        "#.#.#",
        "#..##",
        "#...#",
        "#...#",
        "#...#",
    ],
    "O": [
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ],
    "P": [
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#....",
        "#....",
        "#....",
    ],
    "Q": [
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#.#.#",
        "#..#.",
        ".##.#",
    ],
    "R": [
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#.#..",
        "#..#.",
        "#...#",
    ],
    "S": [
        ".###.",
        "#...#",
        "#....",
        ".###.",
        "....#",
        "#...#",
        ".###.",
    ],
    "T": [
        "#####",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ],
    "U": [
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ],
    "V": [
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
    ],
    "W": [
        "#...#",
        "#...#",
        "#...#",
        "#.#.#",
        "#.#.#",
        "##.##",
        "#...#",
    ],
    "X": [
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
        ".#.#.",
        "#...#",
        "#...#",
    ],
    "Y": [
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ],
    "Z": [
        "#####",
        "....#",
        "...#.",
        "..#..",
        ".#...",
        "#....",
        "#####",
    ],
    "0": [
        ".###.",
        "#..##",
        "#.#.#",
        "#.#.#",
        "##..#",
        "#...#",
        ".###.",
    ],
    "1": [
        ".#.",
        "##.",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        "###",
    ],
    "2": [
        ".###.",
        "#...#",
        "....#",
        "..##.",
        ".#...",
        "#....",
        "#####",
    ],
    "3": [
        ".###.",
        "#...#",
        "....#",
        "..##.",
        "....#",
        "#...#",
        ".###.",
    ],
    "4": [
        "...#.",
        "..##.",
        ".#.#.",
        "#..#.",
        "#####",
        "...#.",
        "...#.",
    ],
    "5": [
        "#####",
        "#....",
        "####.",
        "....#",
        "....#",
        "#...#",
        ".###.",
    ],
    "6": [
        "..##.",
        ".#...",
        "#....",
        "####.",
        "#...#",
        "#...#",
        ".###.",
    ],
    "7": [
        "#####",
        "....#",
        "...#.",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ],
    "8": [
        ".###.",
        "#...#",
        "#...#",
        ".###.",
        "#...#",
        "#...#",
        ".###.",
    ],
    "9": [
        ".###.",
        "#...#",
        "#...#",
        ".####",
        "....#",
        "...#.",
        ".##..",
    ],
    "!": [
        "##",
        "##",
        "##",
        "##",
        "..",
        "##",
        "##",
    ],
    "?": [
        ".###.",
        "#...#",
        "....#",
        "..##.",
        "..#..",
        ".....",
        "..#..",
    ],
    ".": [
        "..",
        "..",
        "..",
        "..",
        "..",
        "##",
        "##",
    ],
    ",": [
        "..",
        "..",
        "..",
        "..",
        ".#",
        "##",
        "#.",
    ],
    ":": [
        "..",
        "##",
        "##",
        "..",
        "##",
        "##",
        "..",
    ],
    ";": [
        "..",
        "##",
        "##",
        "..",
        "##",
        ".#",
        "#.",
    ],
    "-": [
        "....",
        "....",
        "....",
        "####",
        "....",
        "....",
        "....",
    ],
    "+": [
        ".....",
        "..#..",
        "..#..",
        "#####",
        "..#..",
        "..#..",
        ".....",
    ],
    "/": [
        "...#",
        "...#",
        "..#.",
        "..#.",
        ".#..",
        "#...",
        "#...",
    ],
}

# ==============================================================================
# FONT_A: 6x8 粗体标题字体（高 8px，双像素垂直主干，强视觉识别力）
# ==============================================================================
_GLYPHS_A: Dict[str, List[str]] = {
    "A": [
        ".####.",
        "##..##",
        "##..##",
        "######",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
    ],
    "B": [
        "#####.",
        "##..##",
        "##..##",
        "#####.",
        "##..##",
        "##..##",
        "##..##",
        "#####.",
    ],
    "C": [
        ".#####",
        "##....",
        "##....",
        "##....",
        "##....",
        "##....",
        "##....",
        ".#####",
    ],
    "D": [
        "#####.",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "#####.",
    ],
    "E": [
        "######",
        "##....",
        "##....",
        "#####.",
        "##....",
        "##....",
        "##....",
        "######",
    ],
    "F": [
        "######",
        "##....",
        "##....",
        "#####.",
        "##....",
        "##....",
        "##....",
        "##....",
    ],
    "G": [
        ".#####",
        "##....",
        "##....",
        "##.###",
        "##..##",
        "##..##",
        "##..##",
        ".#####",
    ],
    "H": [
        "##..##",
        "##..##",
        "##..##",
        "######",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
    ],
    "I": [
        "####",
        ".##.",
        ".##.",
        ".##.",
        ".##.",
        ".##.",
        ".##.",
        "####",
    ],
    "J": [
        "...###",
        "....##",
        "....##",
        "....##",
        "....##",
        "##..##",
        "##..##",
        ".####.",
    ],
    "K": [
        "##..##",
        "##..##",
        "##.##.",
        "####..",
        "##.##.",
        "##..##",
        "##..##",
        "##..##",
    ],
    "L": [
        "##....",
        "##....",
        "##....",
        "##....",
        "##....",
        "##....",
        "##....",
        "######",
    ],
    "M": [
        "##...##",
        "###.###",
        "#######",
        "##.#.##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
    ],
    "N": [
        "##..##",
        "###.##",
        "######",
        "##.###",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
    ],
    "O": [
        ".####.",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        ".####.",
    ],
    "P": [
        "#####.",
        "##..##",
        "##..##",
        "#####.",
        "##....",
        "##....",
        "##....",
        "##....",
    ],
    "Q": [
        ".####.",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##.###",
        ".####.",
        "....##",
    ],
    "R": [
        "#####.",
        "##..##",
        "##..##",
        "#####.",
        "####..",
        "##.##.",
        "##..##",
        "##..##",
    ],
    "S": [
        ".#####",
        "##....",
        "##....",
        ".####.",
        "....##",
        "....##",
        "....##",
        "#####.",
    ],
    "T": [
        "######",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
    ],
    "U": [
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        ".####.",
    ],
    "V": [
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        ".####.",
        ".####.",
        "..##..",
    ],
    "W": [
        "##...##",
        "##...##",
        "##...##",
        "##.#.##",
        "#######",
        "###.###",
        "##...##",
        "##...##",
    ],
    "X": [
        "##..##",
        "##..##",
        ".####.",
        "..##..",
        "..##..",
        ".####.",
        "##..##",
        "##..##",
    ],
    "Y": [
        "##..##",
        "##..##",
        ".####.",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
    ],
    "Z": [
        "######",
        "....##",
        "...##.",
        "..##..",
        ".##...",
        "##....",
        "##....",
        "######",
    ],
    "0": [
        ".####.",
        "##.###",
        "##.###",
        "##.#.#",
        "###.##",
        "###.##",
        "##..##",
        ".####.",
    ],
    "1": [
        ".##.",
        "###.",
        ".##.",
        ".##.",
        ".##.",
        ".##.",
        ".##.",
        "####",
    ],
    "2": [
        ".####.",
        "##..##",
        "....##",
        "...##.",
        "..##..",
        ".##...",
        "##....",
        "######",
    ],
    "3": [
        ".####.",
        "##..##",
        "....##",
        "..###.",
        "....##",
        "....##",
        "##..##",
        ".####.",
    ],
    "4": [
        "...##.",
        "..###.",
        ".####.",
        "##.##.",
        "######",
        "...##.",
        "...##.",
        "...##.",
    ],
    "5": [
        "######",
        "##....",
        "##....",
        "#####.",
        "....##",
        "....##",
        "##..##",
        ".####.",
    ],
    "6": [
        ".####.",
        "##....",
        "##....",
        "#####.",
        "##..##",
        "##..##",
        "##..##",
        ".####.",
    ],
    "7": [
        "######",
        "....##",
        "...##.",
        "...##.",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
    ],
    "8": [
        ".####.",
        "##..##",
        "##..##",
        ".####.",
        "##..##",
        "##..##",
        "##..##",
        ".####.",
    ],
    "9": [
        ".####.",
        "##..##",
        "##..##",
        ".#####",
        "....##",
        "....##",
        "...##.",
        ".###..",
    ],
    "!": [
        "##",
        "##",
        "##",
        "##",
        "##",
        "..",
        "##",
        "##",
    ],
    "?": [
        ".####.",
        "##..##",
        "....##",
        "..###.",
        "..##..",
        "......",
        "..##..",
        "..##..",
    ],
    ".": [
        "..",
        "..",
        "..",
        "..",
        "..",
        "..",
        "##",
        "##",
    ],
    ",": [
        "..",
        "..",
        "..",
        "..",
        "..",
        ".#",
        "##",
        "#.",
    ],
    ":": [
        "..",
        "##",
        "##",
        "..",
        "##",
        "##",
        "..",
        "..",
    ],
    ";": [
        "..",
        "##",
        "##",
        "..",
        "##",
        "##",
        ".#",
        "#.",
    ],
    "-": [
        "....",
        "....",
        "....",
        "####",
        "####",
        "....",
        "....",
        "....",
    ],
    "+": [
        "......",
        "..##..",
        "..##..",
        "######",
        "######",
        "..##..",
        "..##..",
        "......",
    ],
    "/": [
        "....##",
        "...##.",
        "...##.",
        "..##..",
        ".##...",
        ".##...",
        "##....",
        "##....",
    ],
}

FONT_A = BitmapFontSpec(
    name="display_6x8",
    height=8,
    tracking=1,
    space_advance=3,
    line_spacing=3,
    glyphs=_GLYPHS_A,
)

FONT_B = BitmapFontSpec(
    name="ui_5x7",
    height=7,
    tracking=1,
    space_advance=3,
    line_spacing=2,
    glyphs=_GLYPHS_B,
)

REQUIRED_CHARSET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?.,:;-+/"


def validate_fonts() -> None:
    for font in (FONT_A, FONT_B):
        missing = [c for c in REQUIRED_CHARSET if c not in font.glyphs]
        if missing:
            raise ValueError(f"{font.name} 缺少必需字符: {missing}")
        for ch, rows in font.glyphs.items():
            if len(rows) != font.height:
                raise ValueError(f"{font.name} 字符 {ch!r} 行高 {len(rows)} != {font.height}")
            widths = {len(r) for r in rows}
            if len(widths) != 1:
                raise ValueError(f"{font.name} 字符 {ch!r} 行宽不一致: {widths}")


def draw_text(
    img: Image.Image,
    x: int,
    y: int,
    text: str,
    font: BitmapFontSpec = FONT_B,
    color: RGBA = (24, 24, 27, 255),
    shadow_color: Optional[RGBA] = None,
    shadow_offset: Tuple[int, int] = (0, 1),
    outline_color: Optional[RGBA] = None,
) -> int:
    """在 RGBA 图像上严格按整数像素绘制位图文字（零抗锯齿），返回实际占据总宽度。"""
    text = text.upper()
    px_map = img.load()
    w_lim, h_lim = img.size

    def plot_glyph_pass(col: RGBA, dx_off: int, dy_off: int) -> None:
        cur_x = x
        for ch in text:
            if ch == " ":
                cur_x += font.space_advance + font.tracking
                continue
            rows = font.glyphs[ch]
            gw = len(rows[0])
            for ry, row in enumerate(rows):
                for rx, bit in enumerate(row):
                    if bit == "#":
                        tx = cur_x + rx + dx_off
                        ty = y + ry + dy_off
                        if 0 <= tx < w_lim and 0 <= ty < h_lim:
                            px_map[tx, ty] = col
            cur_x += gw + font.tracking

    if outline_color is not None:
        for ody in (-1, 0, 1):
            for odx in (-1, 0, 1):
                if odx == 0 and ody == 0:
                    continue
                plot_glyph_pass(outline_color, odx, ody)

    if shadow_color is not None:
        plot_glyph_pass(shadow_color, shadow_offset[0], shadow_offset[1])

    plot_glyph_pass(color, 0, 0)
    return font.measure_line(text)[0]


def render_text_bitmap(
    text: str,
    font: BitmapFontSpec = FONT_B,
    color: RGBA = (24, 24, 27, 255),
    shadow_color: Optional[RGBA] = None,
    outline_color: Optional[RGBA] = None,
) -> Image.Image:
    text = text.upper()
    w, h = font.measure_line(text)
    pad_l = 1 if outline_color else 0
    pad_t = 1 if outline_color else 0
    pad_r = 1 if outline_color else (1 if shadow_color else 0)
    pad_b = 1 if outline_color else (1 if shadow_color else 0)
    im = Image.new("RGBA", (max(1, w + pad_l + pad_r), max(1, h + pad_t + pad_b)), (0, 0, 0, 0))
    draw_text(im, pad_l, pad_t, text, font=font, color=color, shadow_color=shadow_color, outline_color=outline_color)
    return im


def build_font_atlas_sheet(out_path: Path) -> None:
    validate_fonts()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    def load_ui_font(sz: int, bold: bool = False):
        candidates = (
            [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"]
            if bold
            else [r"C:\Windows\Fonts\msyh.ttc"]
        )
        for p in candidates:
            if Path(p).exists():
                try:
                    return ImageFont.truetype(p, size=sz)
                except Exception:
                    pass
        return ImageFont.load_default()

    fh1 = load_ui_font(20, True)
    fh2 = load_ui_font(14, True)
    fmono = load_ui_font(12, False)

    W, H = 1480, 1080
    sheet = Image.new("RGBA", (W, H), (22, 24, 30, 255))
    dr = ImageDraw.Draw(sheet)

    dr.rectangle([0, 0, W, 72], fill=(16, 18, 24, 255))
    dr.line([(0, 72), (W, 72)], fill=(56, 189, 248, 255), width=2)
    dr.text((24, 14), "Flork 统一像素位图字体图集 (PIXEL_FONT_ATLAS · 零抗锯齿 / 双字号规范)", fill=(248, 250, 252, 255), font=fh1)
    dr.text((24, 44), "支持全套标准字符: A-Z / 0-9 / ! ? . , : ; - + /   |   Font A = 6x8 招牌标题粗体   |   Font B = 5x7 气泡/标签正文字体", fill=(148, 163, 184, 255), font=fmono)

    def draw_glyph_grid(origin_x: int, origin_y: int, font: BitmapFontSpec, title: str, accent: RGBA) -> int:
        dr.text((origin_x, origin_y), title, fill=accent, font=fh2)
        gy_start = origin_y + 28
        cols = 15
        cell_w, cell_h = 92, 68
        scale = 4
        for idx, ch in enumerate(REQUIRED_CHARSET):
            r = idx // cols
            c = idx % cols
            cx = origin_x + c * cell_w
            cy = gy_start + r * cell_h
            dr.rounded_rectangle([cx, cy, cx + cell_w - 6, cy + cell_h - 6], radius=4, fill=(32, 36, 46, 255), outline=(64, 72, 88, 255))
            # Render 1x glyph into tiny image then scale nearest 4x
            gw = font.glyph_width(ch)
            gh = font.height
            g1x = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
            draw_text(g1x, 0, 0, ch, font=font, color=(248, 250, 252, 255))
            g4x = g1x.resize((gw * scale, gh * scale), Image.NEAREST)
            # Draw subtle baseline & width guide box behind glyph
            gx = cx + 10
            gy = cy + 12
            dr.rectangle([gx, gy, gx + gw * scale - 1, gy + gh * scale - 1], fill=(20, 24, 32, 255), outline=(56, 70, 92, 255))
            sheet.alpha_composite(g4x, (gx, gy))
            # Also paste true 1x sample top-right of cell
            sheet.alpha_composite(g1x, (cx + cell_w - 22, cy + 8))
            dr.text((cx + 10 + gw * scale + 6, cy + 28), f"{ch}\n{gw}x{gh}", fill=(160, 174, 192, 255), font=fmono)
        rows_used = (len(REQUIRED_CHARSET) + cols - 1) // cols
        return gy_start + rows_used * cell_h + 10

    y_next = draw_glyph_grid(24, 88, FONT_A, "Font A · display_6x8 (招牌标题 / 横幅粗体 — 左为 4x 格网检验，右上角为 1x 原大)", (250, 204, 21, 255))
    y_next = draw_glyph_grid(24, y_next + 6, FONT_B, "Font B · ui_5x7 (对话气泡 / 物品标签 / 价格字标 — 左为 4x 格网检验，右上角为 1x 原大)", (74, 222, 128, 255))

    # Bottom Specimen Bar (Words & Punctuation stress test in 1x + 3x)
    dr.rounded_rectangle([24, y_next + 8, W - 24, H - 18], radius=6, fill=(30, 34, 44, 255), outline=(71, 85, 105, 255))
    dr.text((40, y_next + 18), "双字体整句连写与易混字符辨识度检验 (0/O, I/1, B/8, G/6, S/5, M/W, 标点组合 — 下方为 3x 实景缩放)", fill=(248, 250, 252, 255), font=fh2)

    samples = [
        ("FONT_A 招牌样本:", "BROWSE FREELY! GOAL: IMPERIAL GREEN", FONT_A, (254, 243, 199, 255)),
        ("FONT_B 气泡样本:", "WAITING... CUTTING! GREEN!! LOOKS GOOD OOPS... +100/G", FONT_B, (255, 255, 255, 255)),
        ("易混对照测试:", "O0 I1 B8 G6 S5 Z2 MW A-Z !?.,:;-+/", FONT_B, (134, 239, 172, 255)),
    ]
    sy = y_next + 52
    for label, text_str, fspec, col in samples:
        dr.text((40, sy + 4), label, fill=(148, 163, 184, 255), font=fmono)
        # 1x preview
        t1x = render_text_bitmap(text_str, font=fspec, color=col, shadow_color=(24, 24, 27, 255))
        sheet.alpha_composite(t1x, (170, sy + 6))
        # 2x or 3x preview aligned cleanly on right half
        t3x = t1x.resize((t1x.width * 3, t1x.height * 3), Image.NEAREST)
        if t3x.width <= W - 640:
            sheet.alpha_composite(t3x, (580, sy))
        else:
            t2x = t1x.resize((t1x.width * 2, t1x.height * 2), Image.NEAREST)
            sheet.alpha_composite(t2x, (580, sy + 2))
        sy += 34

    sheet.save(out_path)
    print("FONT ATLAS SAVED:", out_path)


if __name__ == "__main__":
    validate_fonts()
    build_font_atlas_sheet(Path(r"c:\Users\ASUS\Desktop\flork\pixel_assets\fonts\PIXEL_FONT_ATLAS.png"))
