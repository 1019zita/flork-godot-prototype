# -*- coding: utf-8 -*-
"""
Stone Cutting v2 正式资产生成与多展示变体分支构建脚本 (Flork-Godot-Prototype)

严格遵循当前已冻结正式基线：
- 角色：C-SVG 粗线条圆润版 Flork（从 assets/characters/locked/ 提取锁定外形与特征坐标，保持 3px #18181B 离散硬描边 + #FFFFFF/#E5EAF1 + #FB7185/#E11D48 舔嘴唇 + 2px 三指手）
- 场景/道具：assets/scene/, assets/props/, assets/signs/, assets/dialogue_bubbles/, assets/effects/
- 宝石/原石/成品：assets/gems/rough_stones/ 与 assets/gems/processed_stones/
- 零抗锯齿与严格硬透明通道 (alpha in {0, 255})
- 画布尺寸：480x280 (logical_size = [480, 280])
- 保留旧版 stone_cutting / stone_showcase / stone_cutting_return 不覆写，输出到 stone_cutting_v2_* 目录
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

ROOT = Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")
ASSETS = ROOT / "assets"
ANIMS_DIR = ASSETS / "animations"
PREVIEW_DIR = ROOT / "docs" / "screenshots" / "v2"

CANVAS_W = 480
CANVAS_H = 280

# 标准调色板 (严格对齐 FLORK_CHARACTER_LOCK)
C_OUTLINE = (24, 24, 27, 255)      # #18181B
C_WHITE = (255, 255, 255, 255)     # #FFFFFF
C_SHADE = (229, 234, 241, 255)     # #E5EAF1
C_TONGUE = (251, 113, 133, 255)    # #FB7185
C_TONGUE_DARK = (225, 29, 72, 255) # #E11D48
C_SHADOW = (15, 23, 42, 255)       # #0F172A 实色接触阴影 (零半透明)

# 空间基线 (480x280 逻辑坐标系，严格对齐 idle 2x 后的桌椅基线)
SCALE_SCENE = 2
TABLE_POS = (152, 88)     # 128x72 * 2 = 256x144 -> 前桌脚 Y=230, 桌面 Y=124..152, 桌裙底边 Y=162, 桌布底边 Y=172
STOOL_POS = (382, 142)    # 34x36 * 2 = 68x72 -> 右后凳独立接地阴影无碰擦
SIGN_POS = (34, 174)      # sign_browse_freely 84x56 (1x 原生 FONT_A/B) -> 落地 Y=230
Y_BACK_FLOOR = 212        # 桌后站立地面基线（与后桌脚地面高度一致）
Y_DESK_BACK = 124
Y_DESK_FRONT = 152
Y_TORSO_HIDE_MAX = 164    # 桌后躯干白体下沿禁止漏出桌裙底线 (164)

# 平滑矢量缩放比 (以 160x160 锁定角色高清重采样至约 95px 宽，再用精确 3px 离散圆盘轮廓描边)
FLORK_SCALE = 1.42


def _load_rgba(rel: str) -> Image.Image:
    return Image.open(ASSETS / rel).convert("RGBA")


def _nn(im: Image.Image, s: int = 2) -> Image.Image:
    if s == 1:
        return im.copy()
    return im.resize((im.width * s, im.height * s), Image.Resampling.NEAREST)


def _enforce_hard_alpha(im: Image.Image) -> Image.Image:
    arr = np.array(im, dtype=np.uint8)
    alpha = arr[:, :, 3] >= 128
    arr[:, :, 3] = np.where(alpha, 255, 0)
    arr[~alpha, :3] = 0
    return Image.fromarray(arr, mode="RGBA")


def _alpha_composite_hard(dst: Image.Image, src: Image.Image, xy: Tuple[int, int]) -> None:
    """只做整数坐标与硬二值合成，杜绝出现任何半透明残边。"""
    ix, iy = int(round(xy[0])), int(round(xy[1]))
    d_arr = np.array(dst, dtype=np.uint8)
    s_arr = np.array(src, dtype=np.uint8)
    sh, sw = s_arr.shape[:2]
    dh, dw = d_arr.shape[:2]

    x0 = max(0, ix)
    y0 = max(0, iy)
    x1 = min(dw, ix + sw)
    y1 = min(dh, iy + sh)
    if x1 <= x0 or y1 <= y0:
        return

    sx0 = x0 - ix
    sy0 = y0 - iy
    sx1 = sx0 + (x1 - x0)
    sy1 = sy0 + (y1 - y0)

    patch_s = s_arr[sy0:sy1, sx0:sx1]
    patch_d = d_arr[y0:y1, x0:x1]
    mask = patch_s[:, :, 3] >= 128
    patch_d[mask] = patch_s[mask]
    patch_d[mask, 3] = 255
    dst.paste(Image.fromarray(d_arr, mode="RGBA"))


def _get_ui_font(size: int = 14) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in (
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


class LockedFlorkModel:
    """严格基于 flork_locked_*.png 精确比例提取的 C-SVG 粗描边圆润体与表情系统。"""

    def __init__(self) -> None:
        locked = _load_rgba("characters/locked/flork_locked_idle.png")
        arr = np.array(locked)
        white = (arr[:, :, 3] > 0) & (arr[:, :, 0] > 180)
        white_closed = ndimage.binary_closing(white, structure=np.ones((6, 6), dtype=bool))
        filled = ndimage.binary_fill_holes(white_closed)
        filled[112:, :] = False  # 保留到 y<=111 为平滑髋部底边

        hi_sz = (160 * 4, 160 * 4)
        mask_img = Image.fromarray((filled.astype(np.uint8) * 255), mode="L")
        up = mask_img.resize(hi_sz, Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(radius=3.4))
        self.t_size = int(round(160 * FLORK_SCALE))
        self.base_mask = np.array(up.resize((self.t_size, self.t_size), Image.Resampling.BICUBIC)) >= 128

        ys, xs = np.where(self.base_mask)
        self.x_min = int(xs.min())
        self.x_max = int(xs.max())
        self.y_min = int(ys.min())
        self.y_max = int(ys.max())
        self.center_x = (self.x_min + self.x_max) // 2

        # 精确映射 flork_locked_idle.png 原生坐标 (eye=(81,41), (105,41), mouth=47):
        self.eye_l = (int(round(81 * FLORK_SCALE)), int(round(41 * FLORK_SCALE)))
        self.eye_r = (int(round(105 * FLORK_SCALE)), int(round(41 * FLORK_SCALE)))
        self.mouth_left_x = int(round(68 * FLORK_SCALE))
        self.mouth_right_x = int(round(113 * FLORK_SCALE))
        self.mouth_y = int(round(47 * FLORK_SCALE))
        self.shoulder_l = (self.x_min + 2, int(round(70 * FLORK_SCALE)))
        self.shoulder_r = (self.x_max - 2, int(round(70 * FLORK_SCALE)))
        self.hip_l_x = int(round(61 * FLORK_SCALE))
        self.hip_r_x = int(round(99 * FLORK_SCALE))

        yy, xx = np.ogrid[-3:4, -3:4]
        self.struct_3px = (xx * xx + yy * yy) <= 9.5

    def _transform_mask(
        self, mask: np.ndarray, tilt_deg: float = 0.0, scale_y: float = 1.0, scale_x: float = 1.0
    ) -> Tuple[np.ndarray, Tuple[int, int]]:
        h, w = mask.shape
        if abs(tilt_deg) < 0.01 and abs(scale_y - 1.0) < 0.01 and abs(scale_x - 1.0) < 0.01:
            return mask.copy(), (self.center_x, self.y_max)

        im = Image.fromarray((mask.astype(np.uint8) * 255), mode="L")
        up = im.resize((w * 2, h * 2), Image.Resampling.BILINEAR)
        nw = max(16, int(round(w * 2 * scale_x)))
        nh = max(16, int(round(h * 2 * scale_y)))
        up_s = up.resize((nw, nh), Image.Resampling.BILINEAR)
        pad = 64
        canvas = Image.new("L", (w * 2 + pad * 2, h * 2 + pad * 2), 0)
        piv_x = self.center_x * 2
        piv_y = self.y_max * 2
        paste_x = (w + pad) - int(round(piv_x * scale_x))
        paste_y = (h + pad) - int(round(piv_y * scale_y))
        canvas.paste(up_s, (paste_x, paste_y))
        if abs(tilt_deg) >= 0.01:
            canvas = canvas.rotate(
                -tilt_deg,
                resample=Image.Resampling.BILINEAR,
                center=(w + pad, h + pad),
            )
        down = canvas.resize((canvas.width // 2, canvas.height // 2), Image.Resampling.BILINEAR)
        return (np.array(down) >= 128), ((w + pad) // 2, (h + pad) // 2)

    @staticmethod
    def _rot_pt(
        pt: Tuple[int, int],
        piv: Tuple[int, int],
        tilt_deg: float,
        sx: float,
        sy: float,
        new_piv: Tuple[int, int],
    ) -> Tuple[int, int]:
        dx = (pt[0] - piv[0]) * sx
        dy = (pt[1] - piv[1]) * sy
        rad = math.radians(tilt_deg)
        rx = dx * math.cos(rad) - dy * math.sin(rad)
        ry = dx * math.sin(rad) + dy * math.cos(rad)
        return (int(round(new_piv[0] + rx)), int(round(new_piv[1] + ry)))

    @staticmethod
    def _draw_thick_segment(draw: ImageDraw.ImageDraw, p0: Tuple[int, int], p1: Tuple[int, int], width: int = 4) -> None:
        r = width // 2
        draw.line([p0, p1], fill=C_OUTLINE, width=width)
        for p in (p0, p1):
            draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=C_OUTLINE)

    @staticmethod
    def _draw_hand_3fingers(
        draw: ImageDraw.ImageDraw,
        wrist: Tuple[int, int],
        angle_deg: float,
        finger_len: int = 6,
        spread_deg: float = 28.0,
    ) -> None:
        draw.ellipse([wrist[0] - 2, wrist[1] - 2, wrist[0] + 2, wrist[1] + 2], fill=C_OUTLINE)
        for da in (-spread_deg, 0.0, spread_deg):
            rad = math.radians(angle_deg + da)
            tx = int(round(wrist[0] + math.cos(rad) * finger_len))
            ty = int(round(wrist[1] + math.sin(rad) * finger_len))
            draw.line([wrist, (tx, ty)], fill=C_OUTLINE, width=2)

    def _draw_face(
        self,
        draw: ImageDraw.ImageDraw,
        eye_l: Tuple[int, int],
        eye_r: Tuple[int, int],
        m_left: Tuple[int, int],
        m_right: Tuple[int, int],
        look_dx: int,
        look_dy: int,
        expr: str,
    ) -> None:
        """精准复刻 flork_locked_idle / smile / focus_lick / blink 的眉眼嘴比例。"""
        lx, ly = eye_l[0] + look_dx, eye_l[1] + look_dy
        rx, ry = eye_r[0] + look_dx, eye_r[1] + look_dy
        mlx, mly = m_left[0] + look_dx, m_left[1] + look_dy
        mrx, mry = m_right[0] + look_dx, m_right[1] + look_dy
        mcx = (mlx + mrx) // 2

        def round_dot(cx: int, cy: int, rad: int = 3) -> None:
            draw.rectangle([cx - rad, cy - rad + 1, cx + rad, cy + rad - 1], fill=C_OUTLINE)
            draw.rectangle([cx - rad + 1, cy - rad, cx + rad - 1, cy + rad], fill=C_OUTLINE)

        if expr == "blink_closed":
            for cx, cy in ((lx, ly), (rx, ry)):
                draw.line([(cx - 5, cy), (cx + 5, cy)], fill=C_OUTLINE, width=3)
        elif expr == "blink_half":
            for cx, cy in ((lx, ly), (rx, ry)):
                draw.rectangle([cx - 4, cy - 1, cx + 4, cy + 2], fill=C_OUTLINE)
        elif expr == "deadpan":
            for cx, cy in ((lx, ly), (rx, ry)):
                draw.line([(cx - 5, cy - 1), (cx + 5, cy - 1)], fill=C_OUTLINE, width=2)
                draw.rectangle([cx - 2, cy, cx + 2, cy + 2], fill=C_OUTLINE)
        elif expr == "focus_lick":
            # 严格对齐 flork_locked_focus_lick: 左眼俏皮斜眯，右眼饱满圆点
            draw.line([(lx - 6, ly + 2), (lx + 6, ly - 2)], fill=C_OUTLINE, width=3)
            round_dot(rx, ry, rad=3)
        elif expr in ("smile", "happy"):
            # 弯弯月牙笑眼 (精确对齐 flork_locked_smile)
            for cx, cy in ((lx, ly), (rx, ry)):
                draw.arc([cx - 6, cy - 4, cx + 6, cy + 5], start=190, end=350, fill=C_OUTLINE, width=3)
        elif expr == "wide":
            round_dot(lx, ly, rad=4)
            round_dot(rx, ry, rad=4)
        else:
            round_dot(lx, ly, rad=3)
            round_dot(rx, ry, rad=3)

        # 嘴型系统
        if expr == "focus_lick":
            # 唇线 + 嘴角左上挑出粉红小舌 (带下方 1px 白缝隔离)
            draw.line([(mlx + 8, mly), (mrx, mry)], fill=C_OUTLINE, width=3)
            tx, ty = mlx + 2, mly - 4
            draw.ellipse([tx - 6, ty - 6, tx + 5, ty + 4], fill=C_TONGUE, outline=C_OUTLINE, width=2)
            draw.rectangle([tx - 3, ty - 3, tx, ty - 1], fill=C_TONGUE_DARK)
            draw.line([(tx - 4, ty + 4), (tx + 3, ty + 4)], fill=C_WHITE, width=1)
        elif expr == "smile":
            draw.arc([mlx - 4, mly - 10, mrx + 2, mly + 10], start=8, end=172, fill=C_OUTLINE, width=3)
        elif expr == "happy":
            draw.arc([mlx - 5, mly - 11, mrx + 3, mly + 11], start=8, end=172, fill=C_OUTLINE, width=3)
            draw.chord([mcx - 8, mly + 2, mcx + 12, mly + 13], start=0, end=180, fill=C_TONGUE, outline=C_OUTLINE, width=2)
        elif expr == "wide":
            draw.ellipse([mcx - 4, mly - 3, mcx + 7, mly + 7], fill=C_WHITE, outline=C_OUTLINE, width=3)
        elif expr == "deadpan":
            draw.line([(mlx + 12, mly + 2), (mrx - 4, mly + 2)], fill=C_OUTLINE, width=3)
        elif expr == "strain":
            draw.line([(mlx + 8, mly + 1), (mcx - 4, mly - 2), (mcx + 8, mly + 2), (mrx - 2, mly)], fill=C_OUTLINE, width=3)
        else:
            # 标志性齐唇长线 (3bar_flat)
            draw.rectangle([mlx, mly - 1, mrx, mly + 1], fill=C_OUTLINE)

    def render(
        self,
        hip_anchor: Tuple[int, int],
        tilt_deg: float = 0.0,
        squash_x: float = 1.0,
        squash_y: float = 1.0,
        look_dx: int = 0,
        look_dy: int = 0,
        expr: str = "idle",
        knee_bend: int = 0,
        arm_l_pts: Optional[Sequence[Tuple[int, int]]] = None,
        arm_r_pts: Optional[Sequence[Tuple[int, int]]] = None,
        hand_l_angle: Optional[float] = None,
        hand_r_angle: Optional[float] = None,
    ) -> Dict[str, Image.Image]:
        t_mask, new_piv = self._transform_mask(self.base_mask, tilt_deg, squash_y, squash_x)
        mh, mw = t_mask.shape
        body_arr = np.zeros((mh, mw, 4), dtype=np.uint8)
        dil = ndimage.binary_dilation(t_mask, structure=self.struct_3px)
        outline = dil & (~t_mask)
        body_arr[outline] = C_OUTLINE
        body_arr[t_mask] = C_WHITE

        shade = t_mask & (~np.roll(t_mask, -2, axis=0))
        shade[: mh // 2, :] = False
        body_arr[shade] = C_SHADE

        body_img = Image.fromarray(body_arr, mode="RGBA")
        bd = ImageDraw.Draw(body_img)

        orig_piv = (self.center_x, self.y_max)
        e_l = self._rot_pt(self.eye_l, orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        e_r = self._rot_pt(self.eye_r, orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        m_l = self._rot_pt((self.mouth_left_x, self.mouth_y), orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        m_r = self._rot_pt((self.mouth_right_x, self.mouth_y), orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        self._draw_face(bd, e_l, e_r, m_l, m_r, look_dx, look_dy, expr)

        body_origin_x = hip_anchor[0] - new_piv[0]
        body_origin_y = hip_anchor[1] - new_piv[1]

        sh_l_loc = self._rot_pt(self.shoulder_l, orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        sh_r_loc = self._rot_pt(self.shoulder_r, orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        sh_l = (body_origin_x + sh_l_loc[0], body_origin_y + sh_l_loc[1])
        sh_r = (body_origin_x + sh_r_loc[0], body_origin_y + sh_r_loc[1])

        legs_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(legs_layer)
        hip_l_loc = self._rot_pt((self.hip_l_x, self.y_max), orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        hip_r_loc = self._rot_pt((self.hip_r_x, self.y_max), orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        hl = (body_origin_x + hip_l_loc[0], min(body_origin_y + hip_l_loc[1], Y_TORSO_HIDE_MAX - 2))
        hr = (body_origin_x + hip_r_loc[0], min(body_origin_y + hip_r_loc[1], Y_TORSO_HIDE_MAX - 2))

        mid_l = (hl[0] - 3 - knee_bend, (hl[1] + Y_BACK_FLOOR) // 2)
        mid_r = (hr[0] + 3 + knee_bend, (hr[1] + Y_BACK_FLOOR) // 2)
        foot_l = (hl[0] - 5, Y_BACK_FLOOR)
        foot_r = (hr[0] + 5, Y_BACK_FLOOR)
        self._draw_thick_segment(ld, hl, mid_l, width=4)
        self._draw_thick_segment(ld, mid_l, foot_l, width=4)
        self._draw_thick_segment(ld, foot_l, (foot_l[0] + 9, foot_l[1]), width=4)
        self._draw_thick_segment(ld, hr, mid_r, width=4)
        self._draw_thick_segment(ld, mid_r, foot_r, width=4)
        self._draw_thick_segment(ld, foot_r, (foot_r[0] + 9, foot_r[1]), width=4)

        body_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        _alpha_composite_hard(body_layer, body_img, (body_origin_x, body_origin_y))
        # 严格掩蔽：站在桌后，白色躯干绝不漏出桌裙底线 (Y_TORSO_HIDE_MAX=164) 下方！
        b_arr = np.array(body_layer, dtype=np.uint8)
        b_arr[Y_TORSO_HIDE_MAX:, :, :] = 0
        body_layer = Image.fromarray(b_arr, mode="RGBA")

        arms_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        ad = ImageDraw.Draw(arms_layer)

        def paint_arm(shoulder: Tuple[int, int], pts: Optional[Sequence[Tuple[int, int]]], default_end: Tuple[int, int], h_ang: Optional[float]) -> None:
            chain = [shoulder] + (list(pts) if pts else [default_end])
            for a, b in zip(chain[:-1], chain[1:]):
                self._draw_thick_segment(ad, a, b, width=4)
            w_p = chain[-1]
            p_prev = chain[-2]
            ang = math.degrees(math.atan2(w_p[1] - p_prev[1], w_p[0] - p_prev[0])) if h_ang is None else h_ang
            self._draw_hand_3fingers(ad, w_p, ang, finger_len=6)

        paint_arm(sh_l, arm_l_pts, (sh_l[0] - 18, 132), hand_l_angle)
        paint_arm(sh_r, arm_r_pts, (sh_r[0] + 14, 132), hand_r_angle)

        return {"legs": legs_layer, "body": body_layer, "arms": arms_layer}


class AssetPack:
    """加载全套 Phase A1.5 正式冻结静态资产（只读）。"""

    def __init__(self) -> None:
        self.table_wood = _nn(_load_rgba("scene/scene_table_wood.png"), SCALE_SCENE)
        self.table_runner = _nn(_load_rgba("scene/scene_table_cloth_runner.png"), SCALE_SCENE)
        self.stool = _nn(_load_rgba("props/prop_small_stool.png"), SCALE_SCENE)
        self.sign = _load_rgba("signs/sign_browse_freely.png")  # 1x 保留 FONT_A/B 锐利文字

        self.cutter_base = _nn(_load_rgba("props/prop_stone_cutter.png"), SCALE_SCENE)
        self.flashlight = _nn(_load_rgba("props/prop_flashlight.png"), SCALE_SCENE)

        # 石头 & 玉料全系 (2x 对齐桌子 2px 像素网)
        self.raw_block = _nn(_load_rgba("gems/rough_stones/raw_medium_block.png"), SCALE_SCENE)
        self.cut_wedge = _nn(_load_rgba("gems/rough_stones/cut_half_wedge_dark.png"), SCALE_SCENE)
        self.cut_hinged_green = _nn(_load_rgba("gems/rough_stones/cut_half_hinged_green.png"), SCALE_SCENE)

        # 5 大展示结果变体资产
        self.gem_imperial_hold = _nn(_load_rgba("gems/rough_stones/split_holdable_half.png"), SCALE_SCENE)
        self.gem_imperial_face = _nn(_load_rgba("gems/rough_stones/split_face_showpiece.png"), SCALE_SCENE)
        self.gem_icy_slice = _nn(_load_rgba("gems/processed_stones/proc_icy_blue_flower.png"), SCALE_SCENE)
        self.gem_icy_slab = _nn(_load_rgba("gems/processed_stones/proc_cut_single_slab.png"), SCALE_SCENE)
        self.gem_split_pair = _nn(_load_rgba("gems/rough_stones/split_pair_imperial_green.png"), SCALE_SCENE)
        self.gem_windowed_big = _nn(_load_rgba("gems/rough_stones/win_big_imperial.png"), SCALE_SCENE)
        self.gem_dud_pair = _nn(_load_rgba("gems/rough_stones/split_pair_dud_gray.png"), SCALE_SCENE)
        self.idle_jade = _nn(_load_rgba("gems/processed_stones/proc_vivid_emerald_ingot.png"), 1)

        # 特效
        self.fx_sparkle_2x = _nn(_load_rgba("effects/fx_green_sparkle.png"), SCALE_SCENE)
        self.fx_sparkle_1x = _load_rgba("effects/fx_green_sparkle.png")
        self.fx_dust = _nn(_load_rgba("effects/fx_stone_dust.png"), SCALE_SCENE)
        self.fx_cloud = _nn(_load_rgba("effects/fx_dark_cloud.png"), SCALE_SCENE)
        self.fx_sweat = _nn(_load_rgba("effects/fx_sweat_drop.png"), SCALE_SCENE)

        # 正式像素气泡 (FONT_B 原生 1x 锐利显示)
        self.bubbles = {
            "cutting": _load_rgba("dialogue_bubbles/bubble_cutting.png"),
            "wow": _load_rgba("dialogue_bubbles/bubble_wow.png"),
            "nice_cut": _load_rgba("dialogue_bubbles/bubble_nice_cut.png"),
            "opened_green": _load_rgba("dialogue_bubbles/bubble_opened_green.png"),
            "looks_good": _load_rgba("dialogue_bubbles/bubble_looks_good.png"),
            "no_luck": _load_rgba("dialogue_bubbles/bubble_no_luck.png"),
        }


def make_cutter_variant(base_cutter: Image.Image, powered: bool, spin_phase: int) -> Image.Image:
    arr = np.array(base_cutter, dtype=np.uint8)
    if powered:
        arr[54:56, 30:32] = (74, 222, 128, 255)
        arr[54:56, 20:22] = (120, 45, 45, 255)
        offsets = [((24, 28), (34, 34)), ((28, 26), (32, 36)), ((26, 34), (34, 28))]
        for ox, oy in offsets[spin_phase % len(offsets)]:
            arr[oy:oy + 2, ox:ox + 2] = (255, 255, 255, 255)
    return Image.fromarray(arr, mode="RGBA")


def make_kerf_stone(raw_block: Image.Image, progress: float) -> Image.Image:
    if progress <= 0.0:
        return raw_block
    arr = np.array(raw_block, dtype=np.uint8)
    max_depth = int(round(36 * min(1.0, progress)))
    y_top = 12
    y_bot = min(52, y_top + max_depth)
    if y_bot > y_top + 2:
        arr[y_top:y_bot, 32:36] = (24, 24, 27, 255)
        if progress > 0.45 and y_bot > y_top + 6:
            arr[y_top + 3:y_bot - 3, 33:35] = (34, 197, 94, 255)
    return Image.fromarray(arr, mode="RGBA")


def draw_contact_shadow(canvas: Image.Image, cx: int, cy: int, rx: int, ry: int = 2) -> None:
    d = ImageDraw.Draw(canvas)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=C_SHADOW)


def draw_cutting_sparks(canvas: Image.Image, bx: int, by: int, phase: int) -> None:
    d = ImageDraw.Draw(canvas)
    patterns = [
        [(-8, -10, (253, 224, 71, 255)), (6, -12, (251, 146, 60, 255)), (-14, -4, (226, 232, 240, 255)), (10, -5, (74, 222, 128, 255))],
        [(-5, -14, (251, 146, 60, 255)), (11, -9, (254, 240, 138, 255)), (-12, -8, (148, 163, 184, 255)), (4, -15, (255, 255, 255, 255))],
        [(-11, -6, (253, 224, 71, 255)), (8, -14, (251, 146, 60, 255)), (-6, -15, (226, 232, 240, 255)), (14, -3, (74, 222, 128, 255))],
    ]
    for dx, dy, col in patterns[phase % len(patterns)]:
        x, y = bx + dx, by + dy
        d.rectangle([x, y, x + 2, y + 2], fill=col)


def draw_icy_glint(canvas: Image.Image, x: int, y: int, phase: int) -> None:
    d = ImageDraw.Draw(canvas)
    c1 = (224, 242, 254, 255)
    c2 = (56, 189, 248, 255)
    r = 6 if phase % 2 == 0 else 4
    d.line([(x - r, y), (x + r, y)], fill=c1, width=2)
    d.line([(x, y - r), (x, y + r)], fill=c1, width=2)
    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=c2)


def compose_workshop_frame(
    flork: LockedFlorkModel,
    pack: AssetPack,
    *,
    hip_anchor: Tuple[int, int] = (284, 158),
    tilt_deg: float = 0.0,
    squash_x: float = 1.0,
    squash_y: float = 1.0,
    look_dx: int = 0,
    look_dy: int = 0,
    expr: str = "idle",
    knee_bend: int = 0,
    arm_l_pts: Optional[Sequence[Tuple[int, int]]] = None,
    arm_r_pts: Optional[Sequence[Tuple[int, int]]] = None,
    hand_l_angle: Optional[float] = None,
    hand_r_angle: Optional[float] = None,
    arms_in_front_of_table: bool = True,
    table_dy: int = 0,
    cutter_pos: Optional[Tuple[int, int]] = None,
    cutter_in_front_of_body: bool = True,
    cutter_powered: bool = False,
    cutter_spin: int = 0,
    cutter_clip_y_below: Optional[int] = None,
    flash_pos: Tuple[int, int] = (226, 126),
    idle_raw_pos: Optional[Tuple[int, int]] = (284, 88),
    idle_jade_pos: Optional[Tuple[int, int]] = (354, 114),
    active_stone: Optional[Tuple[Image.Image, Tuple[int, int], bool]] = None,
    held_prop: Optional[Tuple[Image.Image, Tuple[int, int], bool]] = None,
    dust_list: Sequence[Tuple[int, int]] = (),
    spark_pt: Optional[Tuple[int, int, int]] = None,
    sparkle_list: Sequence[Tuple[int, int, bool]] = (),
    icy_glints: Sequence[Tuple[int, int, int]] = (),
    sweat_pos: Optional[Tuple[int, int]] = None,
    cloud_pos: Optional[Tuple[int, int]] = None,
    bubble: Optional[Tuple[str, Tuple[int, int]]] = None,
) -> Image.Image:
    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))

    # 1. 左侧立牌 (Y=230) 与右后木凳 (Y=214)
    _alpha_composite_hard(canvas, pack.sign, SIGN_POS)
    _alpha_composite_hard(canvas, pack.stool, STOOL_POS)

    # 2. Flork 双腿 + 圆润躯干（桌后）
    flork_layers = flork.render(
        hip_anchor=hip_anchor,
        tilt_deg=tilt_deg,
        squash_x=squash_x,
        squash_y=squash_y,
        look_dx=look_dx,
        look_dy=look_dy,
        expr=expr,
        knee_bend=knee_bend,
        arm_l_pts=arm_l_pts,
        arm_r_pts=arm_r_pts,
        hand_l_angle=hand_l_angle,
        hand_r_angle=hand_r_angle,
    )
    _alpha_composite_hard(canvas, flork_layers["legs"], (0, 0))
    _alpha_composite_hard(canvas, flork_layers["body"], (0, 0))

    def draw_cutter() -> None:
        if cutter_pos is None:
            return
        c_img = make_cutter_variant(pack.cutter_base, cutter_powered, cutter_spin)
        if cutter_clip_y_below is not None:
            arr = np.array(c_img, dtype=np.uint8)
            cut_rel = cutter_clip_y_below - cutter_pos[1]
            if 0 < cut_rel < arr.shape[0]:
                arr[cut_rel:, :, :] = 0
                c_img = Image.fromarray(arr, mode="RGBA")
        else:
            draw_contact_shadow(canvas, cutter_pos[0] + 38, cutter_pos[1] + 64, rx=28, ry=3)
        _alpha_composite_hard(canvas, c_img, cutter_pos)

    if not cutter_in_front_of_body:
        draw_cutter()
    if not arms_in_front_of_table:
        _alpha_composite_hard(canvas, flork_layers["arms"], (0, 0))

    # 3. 桌子与跑道布 (带落桌微震 table_dy)
    tx, ty = TABLE_POS[0], TABLE_POS[1] + table_dy
    _alpha_composite_hard(canvas, pack.table_wood, (tx, ty))
    _alpha_composite_hard(canvas, pack.table_runner, (tx, ty))

    # 4. 桌面分区常驻道具（互斥摆位：左手电 / 中右原石 / 远右精料）
    if idle_raw_pos is not None:
        draw_contact_shadow(canvas, idle_raw_pos[0] + 36, idle_raw_pos[1] + 54 + table_dy, rx=22, ry=3)
        _alpha_composite_hard(canvas, pack.raw_block, (idle_raw_pos[0], idle_raw_pos[1] + table_dy))
    if idle_jade_pos is not None:
        _alpha_composite_hard(canvas, pack.idle_jade, (idle_jade_pos[0], idle_jade_pos[1] + table_dy))
    if flash_pos is not None:
        _alpha_composite_hard(canvas, pack.flashlight, (flash_pos[0], flash_pos[1] + table_dy))

    # 5. 切石机与切割台面上的石料
    if cutter_in_front_of_body:
        draw_cutter()
    if active_stone is not None:
        st_img, st_xy, has_sh = active_stone
        if has_sh:
            draw_contact_shadow(canvas, st_xy[0] + st_img.width // 2, st_xy[1] + st_img.height - 6, rx=st_img.width // 3, ry=2)
        _alpha_composite_hard(canvas, st_img, st_xy)

    # 6. 手持物与自然外折手臂遮挡关系
    if held_prop is not None and held_prop[2]:
        _alpha_composite_hard(canvas, held_prop[0], held_prop[1])
    if arms_in_front_of_table:
        _alpha_composite_hard(canvas, flork_layers["arms"], (0, 0))
    if held_prop is not None and not held_prop[2]:
        _alpha_composite_hard(canvas, held_prop[0], held_prop[1])

    # 7. 特效层
    for dx, dy in dust_list:
        _alpha_composite_hard(canvas, pack.fx_dust, (dx, dy))
    if spark_pt is not None:
        draw_cutting_sparks(canvas, spark_pt[0], spark_pt[1], spark_pt[2])
    for sx, sy, large in sparkle_list:
        _alpha_composite_hard(canvas, pack.fx_sparkle_2x if large else pack.fx_sparkle_1x, (sx, sy))
    for gx, gy, gp in icy_glints:
        draw_icy_glint(canvas, gx, gy, gp)
    if sweat_pos is not None:
        _alpha_composite_hard(canvas, pack.fx_sweat, sweat_pos)
    if cloud_pos is not None:
        _alpha_composite_hard(canvas, pack.fx_cloud, cloud_pos)

    # 8. 正式 FONT_B 气泡
    if bubble is not None:
        b_name, b_xy = bubble
        _alpha_composite_hard(canvas, pack.bubbles[b_name], b_xy)

    return _enforce_hard_alpha(canvas)


# ==============================================================================
# 1) BASE 主线 (32帧)
# ==============================================================================

def build_base_frames(flork: LockedFlorkModel, pack: AssetPack) -> List[Tuple[str, int, Image.Image]]:
    frames: List[Tuple[str, int, Image.Image]] = []

    def add(idx: int, dur: int, **kw: object) -> None:
        frames.append((f"F{idx:03d}.png", dur, compose_workshop_frame(flork, pack, **kw)))  # type: ignore[arg-type]

    # F01: 站在桌后 Y=158 -> 头顶 Y=34, 眼 Y=58, 嘴 Y=67, 肩 Y=96，双手自然轻扶台面外侧
    add(1, 360, hip_anchor=(284, 158), arm_l_pts=[(220, 118), (226, 134)], arm_r_pts=[(346, 118), (344, 134)],
        look_dx=2, look_dy=2, expr="idle", flash_pos=(226, 126), idle_raw_pos=(284, 88), idle_jade_pos=(354, 114))
    # F02: 转头左看，右手把手电推到右侧空位 (324, 132)
    add(2, 115, hip_anchor=(282, 158), tilt_deg=-3.0, look_dx=-3, look_dy=1, expr="idle",
        arm_l_pts=[(218, 112), (208, 122)], arm_r_pts=[(344, 118), (336, 134)],
        flash_pos=(322, 132), idle_raw_pos=(284, 88), idle_jade_pos=(354, 114))
    # F03-F05: 向左下探身取机器（hip_y <= 163，绝不露白底边！）
    for i, (hx, hy, tilt, kb, lx, ly, rx, ry) in enumerate([
        (278, 160, -8.0, 2, 206, 124, 246, 126),
        (274, 162, -13.0, 4, 198, 130, 236, 130),
        (272, 163, -15.0, 5, 196, 134, 234, 134),
    ], start=3):
        add(i, 110, hip_anchor=(hx, hy), tilt_deg=tilt, squash_y=0.93, knee_bend=kb, look_dx=-4, look_dy=3, expr="idle",
            arm_l_pts=[(lx + 6, 118), (lx, ly)], arm_r_pts=[(rx + 18, 118), (rx, ry)],
            arms_in_front_of_table=False, flash_pos=(324, 132), idle_raw_pos=(284, 88), idle_jade_pos=(354, 114))

    # F06-F07: 握机发力托出 (切石机顶部护罩从桌后露出，手臂自然向下斜握两侧机壳)
    add(6, 120, hip_anchor=(272, 163), tilt_deg=-12.0, squash_x=1.03, squash_y=0.92, knee_bend=5, expr="strain", look_dx=-2, look_dy=1,
        arm_l_pts=[(190, 118), (194, 128)], arm_r_pts=[(316, 116), (258, 124)], arms_in_front_of_table=False,
        cutter_pos=(184, 108), cutter_in_front_of_body=False, cutter_clip_y_below=Y_DESK_BACK + 4,
        flash_pos=(324, 132), idle_raw_pos=(284, 88), idle_jade_pos=(354, 114))
    add(7, 130, hip_anchor=(275, 161), tilt_deg=-6.0, squash_x=1.02, squash_y=0.95, knee_bend=3, expr="strain", look_dx=-1, look_dy=0,
        arm_l_pts=[(190, 112), (192, 122)], arm_r_pts=[(316, 110), (260, 118)], arms_in_front_of_table=False,
        cutter_pos=(184, 92), cutter_in_front_of_body=False, cutter_clip_y_below=Y_DESK_BACK + 10,
        flash_pos=(324, 132), idle_raw_pos=(284, 88), idle_jade_pos=(354, 114))

    # F08-F10: 抱过桌面放置机器在左中位 (180, 86)
    for i, (cx, cy, hx, hy, tilt) in enumerate([
        (182, 74, 278, 159, -2.0),
        (180, 80, 281, 158, 0.0),
        (180, 84, 283, 158, 1.0),
    ], start=8):
        add(i, 110, hip_anchor=(hx, hy), tilt_deg=tilt, expr="strain" if i == 8 else "idle", look_dx=-2, look_dy=2,
            arm_l_pts=[(cx + 4, cy + 28), (cx + 12, cy + 44)],
            arm_r_pts=[(cx + 76, cy + 28), (cx + 68, cy + 46)],
            cutter_pos=(cx, cy), cutter_in_front_of_body=True,
            flash_pos=(324, 132), idle_raw_pos=(284, 88), idle_jade_pos=(354, 114))

    # F11: 落桌重击反馈 (table_dy=+1, 轻尘扬起)
    add(11, 250, hip_anchor=(284, 159), squash_x=1.03, squash_y=0.97, tilt_deg=2.0, expr="idle", look_dx=-2, look_dy=3,
        arm_l_pts=[(190, 114), (192, 128)], arm_r_pts=[(264, 114), (254, 128)],
        table_dy=1, cutter_pos=(180, 87), cutter_in_front_of_body=True,
        flash_pos=(324, 131), idle_raw_pos=(284, 85), idle_jade_pos=(354, 113),
        dust_list=[(176, 116)])

    # F12-F13: 起身稳手 -> 点亮控制面板绿灯开机
    add(12, 115, hip_anchor=(284, 158), expr="idle", look_dx=-1, look_dy=2,
        arm_l_pts=[(214, 118), (194, 130)], arm_r_pts=[(334, 118), (248, 136)],
        cutter_pos=(180, 86), cutter_in_front_of_body=True,
        flash_pos=(324, 132), idle_raw_pos=(284, 88), idle_jade_pos=(354, 114))
    add(13, 135, hip_anchor=(284, 158), expr="idle", look_dx=-2, look_dy=2,
        arm_l_pts=[(214, 118), (200, 130)], arm_r_pts=[(330, 118), (222, 140)],
        cutter_pos=(180, 86), cutter_in_front_of_body=True, cutter_powered=True, cutter_spin=0,
        flash_pos=(324, 132), idle_raw_pos=(284, 88), idle_jade_pos=(354, 114))

    # F14-F16: 右臂外展绕过原石外缘把原料推进机器卡位 (绝不横贯胸口!)
    stone_steps = [
        (280, 88, (346, 112), (338, 118), (220, 124)),
        (258, 88, (342, 110), (318, 116), (222, 118)),
        (236, 88, (336, 112), (298, 114), (222, 116)),
    ]
    for i, (sx, sy, r_elb, r_w, l_w) in enumerate(stone_steps, start=14):
        add(i, 115, hip_anchor=(284, 158), tilt_deg=2.0, expr="idle", look_dx=-1, look_dy=2,
            arm_l_pts=[(222, 114), l_w], arm_r_pts=[r_elb, r_w],
            cutter_pos=(180, 86), cutter_in_front_of_body=True, cutter_powered=True, cutter_spin=i,
            flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114),
            active_stone=(pack.raw_block, (sx, sy), True))

    # F17-F18: focus_lick 经典全表情 (左斜眯眼+右睁圆眼+左上翘粉舌) + CUTTING 气泡 + 紧张微汗
    add(17, 130, hip_anchor=(284, 159), tilt_deg=3.0, expr="focus_lick", look_dx=-2, look_dy=2,
        arm_l_pts=[(214, 112), (224, 114)], arm_r_pts=[(336, 112), (296, 114)],
        cutter_pos=(180, 86), cutter_in_front_of_body=True, cutter_powered=True, cutter_spin=1,
        flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114),
        active_stone=(pack.raw_block, (228, 88), True),
        bubble=("cutting", (336, 18)))
    add(18, 340, hip_anchor=(284, 160), tilt_deg=4.0, expr="focus_lick", look_dx=-2, look_dy=2,
        arm_l_pts=[(214, 112), (224, 114)], arm_r_pts=[(336, 112), (296, 114)],
        cutter_pos=(180, 86), cutter_in_front_of_body=True, cutter_powered=True, cutter_spin=2,
        flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114),
        active_stone=(pack.raw_block, (228, 88), True),
        sweat_pos=(236, 42), bubble=("cutting", (336, 18)))

    # F19-F27: 切割过程主循环 (切缝渐深 + 锯口粉尘与干净电火花 + 微微颤动)
    for step_idx, frame_no in enumerate(range(19, 28)):
        prog = min(1.0, (step_idx + 1) / 8.0)
        sx = int(round(226 - prog * 18))
        vib_x = (-1 if step_idx % 2 == 0 else 1) if step_idx < 7 else 0
        vib_y = (1 if step_idx % 3 == 0 else 0) if step_idx < 7 else 0
        dur = 330 if frame_no == 24 else 115
        expr_now = "focus_lick" if step_idx < 6 else "strain"
        stone_now = make_kerf_stone(pack.raw_block, prog)
        # 粉尘恰好在锯片进石处出现，右肘轻垂扶稳石块右肩外缘
        dust = [(sx - 24, 86 + (step_idx % 2) * 2)] if step_idx % 2 == 0 else [(sx - 18, 84)]
        add(frame_no, dur, hip_anchor=(284, 160 + (step_idx % 2)), tilt_deg=4.0, expr=expr_now, look_dx=-3, look_dy=2,
            arm_l_pts=[(212, 114), (sx + 4, 116)], arm_r_pts=[(336, 122), (sx + 68, 114)],
            cutter_pos=(180 + vib_x, 86 + vib_y), cutter_in_front_of_body=True,
            cutter_powered=(step_idx < 7), cutter_spin=step_idx,
            flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114),
            active_stone=(stone_now, (sx + vib_x, 88), True),
            dust_list=dust if step_idx < 7 else (),
            spark_pt=(sx + 18, 106, step_idx) if step_idx < 7 else None,
            sweat_pos=(236, 42) if step_idx in (1, 2, 5) else None,
            bubble=("cutting", (336, 18)) if step_idx < 4 else None)

    # F28-F32: 停机熄灯 -> 惊喜睁眼 -> 双手托起切好尚未翻开的原石，停止于共有分岔基准位 (y=96..158，绝不遮脸!)
    add(28, 125, hip_anchor=(284, 158), tilt_deg=2.0, expr="idle", look_dx=-2, look_dy=2,
        arm_l_pts=[(214, 116), (212, 118)], arm_r_pts=[(334, 116), (274, 118)],
        cutter_pos=(180, 86), cutter_in_front_of_body=True, cutter_powered=False,
        flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114),
        active_stone=(pack.cut_wedge, (202, 84), True))
    add(29, 125, hip_anchor=(284, 158), tilt_deg=1.0, expr="wide", look_dx=-1, look_dy=1,
        arm_l_pts=[(218, 116), (216, 112)], arm_r_pts=[(334, 116), (274, 112)],
        cutter_pos=(180, 86), cutter_in_front_of_body=True, cutter_powered=False,
        flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114),
        active_stone=(pack.cut_wedge, (204, 82), True))

    # F30 -> F32: 双手将切好石头捧起并平移至胸前中线展示锚点 (250, 92)，清晰露出整个面部眼睛与惊讶小嘴
    for i, (sx, sy, hx, hy) in enumerate([
        (220, 88, 284, 158),
        (238, 90, 284, 158),
        (250, 92, 284, 158),
    ], start=30):
        add(i, 120 if i < 32 else 140, hip_anchor=(hx, hy), tilt_deg=0.0, expr="wide", look_dx=0, look_dy=2,
            arm_l_pts=[(230, 118), (sx + 6, sy + 36)],
            arm_r_pts=[(336, 118), (sx + 68, sy + 36)],
            cutter_pos=(180, 86), cutter_in_front_of_body=True, cutter_powered=False,
            flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114),
            held_prop=(pack.cut_wedge, (sx, sy), True))

    return frames


# ==============================================================================
# 2) 5 个清晰差异化展示分支变体 (SHOWCASE)
# ==============================================================================

@dataclass(frozen=True)
class ShowcaseSpec:
    result_id: str
    display_name: str
    result_tier: str
    material_type: str
    cut_type: str
    suggested_weight: int
    optional_bubble: str
    description: str
    reveal_prop_fn: Callable[[AssetPack], Tuple[Image.Image, Image.Image]]
    expr_peak: str
    bubble_name: str
    sparkle_mode: str


SHOWCASE_SPECS: List[ShowcaseSpec] = [
    ShowcaseSpec(
        result_id="imperial_round",
        display_name="帝王绿精品明料",
        result_tier="rare",
        material_type="imperial_jade",
        cut_type="single_round_face",
        suggested_weight=10,
        optional_bubble="bubble_wow",
        description="切出高饱和帝王绿圆润满绿明料切面，伴随金绿高光闪耀与惊喜表情",
        reveal_prop_fn=lambda p: (p.gem_imperial_hold, p.gem_imperial_face),
        expr_peak="happy",
        bubble_name="wow",
        sparkle_mode="double_large",
    ),
    ShowcaseSpec(
        result_id="icy_slice",
        display_name="高冰飘花薄切片",
        result_tier="great",
        material_type="icy_floating_flower",
        cut_type="thin_translucent_slice",
        suggested_weight=18,
        optional_bubble="bubble_nice_cut",
        description="切出清透冰蓝飘花薄片状切片料，呈高冰微蓝寒光质感与爽利斜切面",
        reveal_prop_fn=lambda p: (p.gem_icy_slab, p.gem_icy_slice),
        expr_peak="smile",
        bubble_name="nice_cut",
        sparkle_mode="icy_glint",
    ),
    ShowcaseSpec(
        result_id="split_pair",
        display_name="对半满绿双切块",
        result_tier="great",
        material_type="vivid_green_core",
        cut_type="dual_split_pair",
        suggested_weight=22,
        optional_bubble="bubble_opened_green",
        description="一刀对半完全剖开并由双手平分托举展示左右双块满绿对称切面",
        reveal_prop_fn=lambda p: (p.cut_hinged_green, p.gem_split_pair),
        expr_peak="happy",
        bubble_name="opened_green",
        sparkle_mode="pair_green",
    ),
    ShowcaseSpec(
        result_id="windowed_good",
        display_name="开窗见绿俏色石",
        result_tier="good",
        material_type="windowed_green",
        cut_type="bevel_window_cut",
        suggested_weight=28,
        optional_bubble="bubble_looks_good",
        description="外皮保留原石肌理的清晰角切大开窗，内部透出饱满正绿水头",
        reveal_prop_fn=lambda p: (p.gem_windowed_big, p.gem_windowed_big),
        expr_peak="smile",
        bubble_name="looks_good",
        sparkle_mode="window_mild",
    ),
    ShowcaseSpec(
        result_id="dud_plain",
        display_name="白灰普通废石料",
        result_tier="common",
        material_type="plain_gray_rock",
        cut_type="dry_split_dud",
        suggested_weight=22,
        optional_bubble="bubble_no_luck",
        description="对半切开后内部为干涩暗灰石头（切垮/普通石料），Flork 配合黑云汗珠无语展示",
        reveal_prop_fn=lambda p: (p.cut_wedge, p.gem_dud_pair),
        expr_peak="deadpan",
        bubble_name="no_luck",
        sparkle_mode="dud_cloud",
    ),
]


def build_showcase_frames(
    flork: LockedFlorkModel, pack: AssetPack, spec: ShowcaseSpec
) -> List[Tuple[str, int, Image.Image]]:
    prop_trans, prop_peak = spec.reveal_prop_fn(pack)
    frames: List[Tuple[str, int, Image.Image]] = []
    px_trans = 288 - prop_trans.width // 2
    px_peak = 288 - prop_peak.width // 2
    # 胸口高举高度 Y=90..94：既完全悬空高于桌面，又绝对不挡住眼(Y=58)与嘴(Y=66..76)！
    py_peak = 90 if prop_peak.height <= 64 else 88

    def add(idx: int, dur: int, **kw: object) -> None:
        frames.append((f"F{idx:03d}.png", dur, compose_workshop_frame(flork, pack, **kw)))  # type: ignore[arg-type]

    is_dud = spec.sparkle_mode == "dud_cloud"

    # S01: 从 Base F32 顺滑翻转展示
    add(1, 110, hip_anchor=(284, 158), expr="wide", look_dx=0, look_dy=1,
        arm_l_pts=[(230, 116), (px_trans + 8, 126)],
        arm_r_pts=[(340, 116), (px_trans + prop_trans.width - 8, 126)],
        cutter_pos=(180, 86), flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114),
        held_prop=(prop_trans, (px_trans, 92), True))

    # S02: 展开面向镜头
    add(2, 125, hip_anchor=(284, 156 if not is_dud else 159), tilt_deg=0.0 if not is_dud else 1.5,
        expr=spec.expr_peak, look_dx=0, look_dy=1,
        arm_l_pts=[(226, 114), (px_peak + 8, py_peak + 34)],
        arm_r_pts=[(344, 114), (px_peak + prop_peak.width - 8, py_peak + 34)],
        cutter_pos=(180, 86), flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114),
        held_prop=(prop_peak, (px_peak, py_peak), True))

    # S03 & S04: 反应停顿峰值 (~920ms 总时长)
    for s_idx, (idx, dur, bob) in enumerate([(3, 440, -2 if not is_dud else 2), (4, 480, 0 if not is_dud else 3)]):
        sparkles: List[Tuple[int, int, bool]] = []
        icy: List[Tuple[int, int, int]] = []
        sweat = None
        cloud = None
        if spec.sparkle_mode == "double_large":
            sparkles = [(px_peak - 24, py_peak - 14 + bob, True), (px_peak + prop_peak.width - 12, py_peak - 8 - bob, True)]
            if s_idx == 1:
                sparkles.append((px_peak + prop_peak.width // 2 - 12, py_peak - 24, False))
        elif spec.sparkle_mode == "icy_glint":
            icy = [(px_peak + 12, py_peak + 14 + bob, s_idx), (px_peak + prop_peak.width - 14, py_peak + 28 - bob, s_idx + 1)]
            sparkles = [(px_peak + prop_peak.width - 8, py_peak - 10, False)]
        elif spec.sparkle_mode == "pair_green":
            sparkles = [(px_peak - 18, py_peak - 12 + bob, s_idx == 0), (px_peak + prop_peak.width - 18, py_peak - 10 - bob, s_idx == 1)]
        elif spec.sparkle_mode == "window_mild":
            if s_idx == 0:
                sparkles = [(px_peak + 20, py_peak + 6, False)]
            else:
                icy = [(px_peak + 44, py_peak + 32, 0)]
        elif spec.sparkle_mode == "dud_cloud":
            cloud = (242 + (2 if s_idx == 1 else 0), 8 + bob // 2)
            sweat = (338, 36 + s_idx * 3)

        b_xy = (334, 12 if not is_dud else 16)
        hy = (156 + bob) if not is_dud else (159 + bob)
        y_stone = py_peak + bob
        add(idx, dur, hip_anchor=(284, hy),
            squash_y=1.02 if (not is_dud and bob < 0) else (0.97 if is_dud else 1.0),
            squash_x=0.98 if (not is_dud and bob < 0) else (1.02 if is_dud else 1.0),
            expr=spec.expr_peak, look_dx=0, look_dy=1 if not is_dud else 3,
            arm_l_pts=[(224, 112), (px_peak + 8, y_stone + 34)],
            arm_r_pts=[(346, 112), (px_peak + prop_peak.width - 8, y_stone + 34)],
            cutter_pos=(180, 86), flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114),
            held_prop=(prop_peak, (px_peak, y_stone), True),
            sparkle_list=sparkles, icy_glints=icy, sweat_pos=sweat, cloud_pos=cloud,
            bubble=(spec.bubble_name, b_xy))

    # S05-S07: 平缓收回个人藏宝篮，统一收束至返回准备姿势
    add(5, 135, hip_anchor=(286, 158), tilt_deg=2.0, expr="idle" if not is_dud else "deadpan", look_dx=2, look_dy=2,
        arm_l_pts=[(240, 116), (292, 118)], arm_r_pts=[(344, 116), (344, 118)],
        cutter_pos=(180, 86), flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114),
        held_prop=(prop_trans, (292, 92), True))

    add(6, 125, hip_anchor=(288, 159), tilt_deg=3.0, expr="idle", look_dx=2, look_dy=3,
        arm_l_pts=[(244, 118), (304, 128)], arm_r_pts=[(346, 118), (350, 128)],
        cutter_pos=(180, 86), flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114))

    add(7, 115, hip_anchor=(284, 158), tilt_deg=0.0, expr="idle", look_dx=-1, look_dy=2,
        arm_l_pts=[(228, 118), (218, 128)], arm_r_pts=[(338, 118), (272, 128)],
        cutter_pos=(180, 86), flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114))

    return frames


# ==============================================================================
# 3) SHARED RETURN (7帧 -> idle)
# ==============================================================================

def build_return_frames(flork: LockedFlorkModel, pack: AssetPack) -> List[Tuple[str, int, Image.Image]]:
    frames: List[Tuple[str, int, Image.Image]] = []

    def add(idx: int, dur: int, **kw: object) -> None:
        frames.append((f"F{idx:03d}.png", dur, compose_workshop_frame(flork, pack, **kw)))  # type: ignore[arg-type]

    add(1, 130, hip_anchor=(282, 158), tilt_deg=-1.0, expr="idle", look_dx=-2, look_dy=2,
        arm_l_pts=[(202, 116), (190, 126)], arm_r_pts=[(280, 116), (252, 126)],
        cutter_pos=(180, 86), cutter_in_front_of_body=True, flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114))
    add(2, 135, hip_anchor=(278, 159), tilt_deg=-3.0, knee_bend=2, expr="strain", look_dx=-2, look_dy=1,
        arm_l_pts=[(196, 112), (190, 118)], arm_r_pts=[(274, 112), (252, 118)],
        cutter_pos=(180, 78), cutter_in_front_of_body=True, flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114))
    add(3, 135, hip_anchor=(274, 161), tilt_deg=-8.0, knee_bend=3, squash_y=0.95, expr="idle", look_dx=-3, look_dy=2,
        arm_l_pts=[(192, 114), (192, 122)], arm_r_pts=[(318, 114), (258, 118)], arms_in_front_of_table=False,
        cutter_pos=(184, 96), cutter_in_front_of_body=False, cutter_clip_y_below=Y_DESK_BACK + 10,
        flash_pos=(324, 132), idle_raw_pos=None, idle_jade_pos=(354, 114))
    add(4, 135, hip_anchor=(272, 163), tilt_deg=-12.0, knee_bend=5, squash_y=0.92, expr="idle", look_dx=-3, look_dy=3,
        arm_l_pts=[(200, 120), (196, 132)], arm_r_pts=[(246, 120), (242, 132)],
        arms_in_front_of_table=False, flash_pos=(316, 131), idle_raw_pos=None, idle_jade_pos=(354, 114))
    add(5, 135, hip_anchor=(279, 159), tilt_deg=-4.0, knee_bend=2, expr="idle", look_dx=1, look_dy=2,
        arm_l_pts=[(226, 122), (228, 132)], arm_r_pts=[(336, 118), (324, 126)],
        flash_pos=(280, 128), idle_raw_pos=(292, 88), idle_jade_pos=(354, 114))
    add(6, 135, hip_anchor=(284, 158), tilt_deg=0.0, expr="blink_half", look_dx=0, look_dy=1,
        arm_l_pts=[(222, 118), (226, 134)], arm_r_pts=[(346, 118), (336, 134)],
        flash_pos=(244, 126), idle_raw_pos=(284, 88), idle_jade_pos=(354, 114))
    add(7, 145, hip_anchor=(284, 158), tilt_deg=0.0, expr="idle", look_dx=0, look_dy=0,
        arm_l_pts=[(220, 118), (226, 134)], arm_r_pts=[(346, 118), (344, 134)],
        flash_pos=(226, 126), idle_raw_pos=(284, 88), idle_jade_pos=(354, 114))

    return frames


def save_animation_package(
    anim_id: str,
    display_name: str,
    description: str,
    frames: Sequence[Tuple[str, int, Image.Image]],
    *,
    on_complete: str,
    priority: int,
    ui_visible: bool,
    order: int,
    hotkey: str = "",
    result_meta: Optional[Dict[str, object]] = None,
) -> Path:
    anim_dir = ANIMS_DIR / anim_id
    frames_dir = anim_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    for old_png in frames_dir.glob("*.png"):
        old_png.unlink()

    frame_entries = []
    pil_frames = []
    durations = []
    for fn, dur_ms, im in frames:
        im.save(frames_dir / fn, format="PNG")
        frame_entries.append({"file": f"frames/{fn}", "duration_ms": int(dur_ms)})
        pil_frames.append(im)
        durations.append(int(dur_ms))

    manifest: Dict[str, object] = {
        "schema_version": "1.0",
        "id": anim_id,
        "display_name": display_name,
        "description": description,
        "playback_mode": "one_shot",
        "base_fps": 8,
        "priority": priority,
        "interruptible": False,
        "on_complete": on_complete,
        "canvas_size": [CANVAS_W, CANVAS_H],
        "logical_size": [CANVAS_W, CANVAS_H],
        "anchor": "bottom_center",
        "trigger": {
            "type": "manual" if ui_visible else "chained",
            "hotkey": hotkey,
            "ui_visible": ui_visible,
            "order": order,
        },
        "frames": frame_entries,
    }
    if result_meta is not None:
        manifest["result_meta"] = result_meta

    (anim_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    gif_frames = []
    for im in pil_frames:
        bg = Image.new("RGBA", im.size, (241, 245, 249, 255))
        bg.alpha_composite(im)
        gif_frames.append(bg.convert("P", palette=Image.Palette.ADAPTIVE))

    for target_gif in (anim_dir / "preview.gif", PREVIEW_DIR / f"{anim_id}.gif"):
        gif_frames[0].save(
            target_gif,
            save_all=True,
            append_images=gif_frames[1:],
            duration=durations,
            loop=0,
            disposal=2,
        )
    return anim_dir


def build_storyboard_overview(
    base_frames: Sequence[Tuple[str, int, Image.Image]],
    showcases: Sequence[Tuple[ShowcaseSpec, List[Tuple[str, int, Image.Image]]]],
    return_frames: Sequence[Tuple[str, int, Image.Image]],
) -> Path:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    base_picks = [0, 3, 6, 10, 12, 15, 17, 23, 28, 31]
    cols = 5
    cell_w, cell_h = 240, 140
    pad = 12
    title_h = 28
    font_title = _get_ui_font(15)
    font_sub = _get_ui_font(13)
    font_tag = _get_ui_font(11)

    rows_data: List[Tuple[str, List[Tuple[str, Image.Image]]]] = [
        ("1. BASE MAINLINE (stone_cutting_v2_base · Keyframes)", [(base_frames[i][0].replace(".png", ""), base_frames[i][2]) for i in base_picks[:5]]),
        ("   BASE CUTTING -> SHARED EXTRACT POSE (F032 Anchor)", [(base_frames[i][0].replace(".png", ""), base_frames[i][2]) for i in base_picks[5:]]),
        ("2. SHOWCASE BRANCHES (5 Variants · Peak Reveal Frames)", [(sp.result_id, fr[2][2]) for sp, fr in showcases]),
        ("3. SHARED RETURN (stone_cutting_v2_return -> idle)", [(fr[0].replace(".png", ""), fr[2]) for fr in return_frames[::2]] + [("F007", return_frames[-1][2])]),
    ]

    total_w = cols * cell_w + (cols + 1) * pad
    total_h = sum(title_h + cell_h + pad for _ in rows_data) + 56
    board = Image.new("RGBA", (total_w, total_h), (24, 24, 27, 255))
    d = ImageDraw.Draw(board)

    d.rectangle([0, 0, total_w, 44], fill=(15, 23, 42, 255))
    d.text((14, 12), "FLORK STONE CUTTING V2 - REMASTER STORYBOARD & 5-BRANCH OVERVIEW (480x280 Locked Baseline)", font=font_title, fill=(134, 239, 172, 255))

    y_cur = 52
    for header, cells in rows_data:
        d.text((pad, y_cur + 4), header, font=font_sub, fill=(226, 232, 240, 255))
        y_cur += title_h
        for c_idx, (lbl, im) in enumerate(cells[:cols]):
            x = pad + c_idx * (cell_w + pad)
            thumb = im.resize((cell_w, cell_h), Image.Resampling.NEAREST)
            cell_bg = Image.new("RGBA", (cell_w, cell_h), (241, 245, 249, 255))
            cell_bg.alpha_composite(thumb)
            board.alpha_composite(cell_bg, (x, y_cur))
            d.rectangle([x, y_cur, x + cell_w - 1, y_cur + cell_h - 1], outline=(71, 85, 105, 255), width=1)
            d.rectangle([x + 4, y_cur + 4, x + 4 + max(50, len(lbl) * 7 + 12), y_cur + 22], fill=(15, 23, 42, 235))
            d.text((x + 8, y_cur + 6), lbl, font=font_tag, fill=(255, 255, 255, 255))
        y_cur += cell_h + pad

    out = PREVIEW_DIR / "stone_cutting_v2_storyboard.png"
    board.save(out)
    return out


def build_branch_flow_diagram(
    base_frames: Sequence[Tuple[str, int, Image.Image]],
    showcases: Sequence[Tuple[ShowcaseSpec, List[Tuple[str, int, Image.Image]]]],
    return_frames: Sequence[Tuple[str, int, Image.Image]],
) -> Path:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    W, H = 1380, 640
    img = Image.new("RGBA", (W, H), (24, 24, 27, 255))
    d = ImageDraw.Draw(img)
    f_head = _get_ui_font(16)
    f_b = _get_ui_font(13)
    f_s = _get_ui_font(11)

    d.rectangle([0, 0, W, 48], fill=(15, 23, 42, 255))
    d.text((18, 13), "STONE CUTTING V2: MODULAR BRANCHING ARCHITECTURE & GODOT SHOWCASE SAMPLING FLOW", font=f_head, fill=(74, 222, 128, 255))

    def paste_card(x: int, y: int, w: int, h: int, title: str, subtitle: str, frame: Image.Image, border_col: Tuple[int, int, int, 255]) -> None:
        d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=(30, 41, 59, 255), outline=border_col, width=2)
        d.text((x + 10, y + 8), title, font=f_b, fill=(255, 255, 255, 255))
        d.text((x + 10, y + 26), subtitle, font=f_s, fill=(148, 163, 184, 255))
        fw, fh = w - 16, h - 54
        thumb = frame.resize((fw, fh), Image.Resampling.NEAREST)
        bg = Image.new("RGBA", (fw, fh), (241, 245, 249, 255))
        bg.alpha_composite(thumb)
        img.alpha_composite(bg, (x + 8, y + 46))

    paste_card(20, 175, 250, 215, "1. v2_base (32f)", "Shared Cut -> F032 Hold Pose", base_frames[-1][2], (56, 189, 248, 255))

    sx, sy, sw, sh = 304, 228, 210, 108
    d.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=10, fill=(20, 83, 45, 255), outline=(74, 222, 128, 255), width=2)
    d.text((sx + 14, sy + 12), "GODOT SAMPLER POOL", font=f_b, fill=(187, 247, 208, 255))
    d.text((sx + 14, sy + 36), "Weights in Godot config", font=f_s, fill=(226, 232, 240, 255))
    d.text((sx + 14, sy + 56), "No hardcoded GIF probs", font=f_s, fill=(226, 232, 240, 255))
    d.text((sx + 14, sy + 76), "play_sequence([b, var, ret])", font=f_s, fill=(134, 239, 172, 255))
    d.line([(270, 282), (sx, 282)], fill=(56, 189, 248, 255), width=3)

    card_x = 550
    card_w, card_h = 480, 104
    gap_y = 11
    start_y = 62
    tier_colors = {
        "rare": (250, 204, 21, 255),
        "great": (74, 222, 128, 255),
        "good": (56, 189, 248, 255),
        "common": (148, 163, 184, 255),
    }
    for i, (sp, fr) in enumerate(showcases):
        cy = start_y + i * (card_h + gap_y)
        col = tier_colors.get(sp.result_tier, (200, 200, 200, 255))
        mid_y = cy + card_h // 2
        d.line([(sx + sw, 282), (card_x, mid_y)], fill=col, width=2)
        d.line([(card_x + card_w, mid_y), (1076, 282)], fill=col, width=2)

        d.rounded_rectangle([card_x, cy, card_x + card_w, cy + card_h], radius=6, fill=(30, 41, 59, 255), outline=col, width=2)
        thumb = fr[2][2].resize((152, 88), Image.Resampling.NEAREST)
        bg = Image.new("RGBA", (152, 88), (241, 245, 249, 255))
        bg.alpha_composite(thumb)
        img.alpha_composite(bg, (card_x + 8, cy + 8))

        tx = card_x + 170
        d.text((tx, cy + 8), f"{sp.result_id} [{sp.result_tier.upper()}]", font=f_b, fill=col)
        d.text((tx, cy + 30), f"名称: {sp.display_name}", font=f_s, fill=(241, 245, 249, 255))
        d.text((tx, cy + 50), f"切口: {sp.cut_type}  |  材质: {sp.material_type}", font=f_s, fill=(148, 163, 184, 255))
        d.text((tx, cy + 70), f"气泡: {sp.optional_bubble}", font=f_s, fill=(186, 230, 253, 255))

    paste_card(1076, 175, 284, 215, "3. v2_return (7f) -> idle", "S07 Converge -> Stow -> Idle", return_frames[-1][2], (167, 139, 250, 255))

    out = PREVIEW_DIR / "stone_cutting_v2_branch_flow.png"
    img.save(out)
    return out


def main() -> None:
    flork = LockedFlorkModel()
    pack = AssetPack()

    print("[build_stone_cutting_v2] Building base frames...")
    base_frames = build_base_frames(flork, pack)
    save_animation_package(
        "stone_cutting_v2_base",
        "新版切石",
        "采用锁定 C-SVG 粗描边 Flork 与 Phase A1.5 全套正式资产重绘的切石主线；结尾由 Godot 从展示变体池抽样接入。",
        base_frames,
        on_complete="stone_cutting_v2_return",
        priority=11,
        ui_visible=True,
        order=15,
        hotkey="v",
        result_meta={
            "branch_mode": "godot_sampler",
            "showcase_variants": [f"stone_cutting_v2_showcase_{sp.result_id}" for sp in SHOWCASE_SPECS],
            "default_followup": "stone_cutting_v2_return",
        },
    )

    showcase_outputs: List[Tuple[ShowcaseSpec, List[Tuple[str, int, Image.Image]]]] = []
    for idx, spec in enumerate(SHOWCASE_SPECS):
        anim_id = f"stone_cutting_v2_showcase_{spec.result_id}"
        print(f"[build_stone_cutting_v2] Building showcase variant: {anim_id}...")
        s_frames = build_showcase_frames(flork, pack, spec)
        save_animation_package(
            anim_id,
            f"切石展示·{spec.display_name}",
            spec.description,
            s_frames,
            on_complete="stone_cutting_v2_return",
            priority=12,
            ui_visible=False,
            order=30 + idx,
            result_meta={
                "result_id": spec.result_id,
                "display_name": spec.display_name,
                "result_tier": spec.result_tier,
                "material_type": spec.material_type,
                "cut_type": spec.cut_type,
                "suggested_weight": spec.suggested_weight,
                "followup_animation": "stone_cutting_v2_return",
                "optional_bubble": spec.optional_bubble,
            },
        )
        showcase_outputs.append((spec, s_frames))

    print("[build_stone_cutting_v2] Building shared return frames...")
    return_frames = build_return_frames(flork, pack)
    save_animation_package(
        "stone_cutting_v2_return",
        "切石归位 v2",
        "新版切石机与工作台共有收尾归位，衔接 idle。",
        return_frames,
        on_complete="idle",
        priority=13,
        ui_visible=False,
        order=50,
    )

    sb = build_storyboard_overview(base_frames, showcase_outputs, return_frames)
    fl = build_branch_flow_diagram(base_frames, showcase_outputs, return_frames)
    print(f"[build_stone_cutting_v2] Done! Storyboard: {sb}\nBranch diagram: {fl}")


if __name__ == "__main__":
    main()
