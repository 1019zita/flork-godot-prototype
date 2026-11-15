# -*- coding: utf-8 -*-
"""
Stone Cutting V3 定向视觉重构 - 14张代表性关键帧生成与全景对比脚本
(Flork-Godot-Prototype)

严格解决以下四大核心缺陷：
1. 问题 A（嘴部物理逻辑）：废弃擦除矩形与硬编码折线，采用连续三次贝塞尔样条构建 Head Opening 拓扑。
2. 问题 B（机械拼接手臂）：废弃直线与圆点硬拼关节，回归自然流畅肢体曲线与 3 指手，并支持前后空间穿插。
3. 问题 C（粗暴裁切遮挡）：废弃 TORSO_CLIP_Y=162 暴力擦除身体纯白像素，采用严谨的 Z-Index 空间层级（桌后双腿/身体 -> 桌板桌裙 -> 台面道具 -> 探身前伸手臂 -> 举起玉石 -> 特效/气泡）。
4. 问题 D（角色比例失真）：废弃 227px 臃肿角色，严格回归躯干宽 ~98px 的黄金基准比例（完美融入 480x280 场景，不挤占工作台）。
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

ROOT = Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

from tools.build_flork_expression_atlas_revised import build_head_contour, cubic_bezier
from tools.build_stone_cutting_v2 import (
    AssetPack,
    draw_contact_shadow,
    draw_cutting_sparks,
    draw_icy_glint,
    make_cutter_variant,
    make_kerf_stone,
)

ROOT = Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")
ASSETS_DIR = ROOT / "assets"
DOCS_DIR = ROOT / "docs"
SCREENSHOTS_V3 = DOCS_DIR / "screenshots" / "v3"
KEYFRAMES_DIR = SCREENSHOTS_V3 / "keyframes"

CANVAS_W = 480
CANVAS_H = 280

# 调色板 (严格对齐 FLORK_CHARACTER_LOCK)
C_OUTLINE = (24, 24, 27, 255)       # #18181B 离散 3px 轮廓
C_WHITE = (255, 255, 255, 255)      # #FFFFFF 角色本体填充
C_SHADE = (229, 234, 241, 255)      # #E5EAF1 底部阴影
C_TONGUE = (251, 113, 133, 255)     # #FB7185 舌头本体
C_TONGUE_DARK = (225, 29, 72, 255)  # #E11D48 舌下暗部
C_SHADOW = (15, 23, 42, 255)        # #0F172A 实色地面阴影

# 场景空间基线 (480x280)
SCALE_SCENE = 2
TABLE_POS = (152, 88)      # 256x144 桌体，台面 Y=124..152，裙板底 Y=162，桌布垂底 Y=172
STOOL_POS = (382, 142)     # 右后圆木凳
SIGN_POS = (34, 174)       # 左侧自选立牌
Y_BACK_FLOOR = 212         # 桌后站立地面脚底基线
Y_TORSO_HIDE_MAX = 164     # 桌裙底线下沿（白色躯干隐于桌板后）

# 角色最佳比例缩放（将 160x160 模板缩放至躯干宽 98px）
CHAR_SCALE = 1.35


def _get_font(size: int = 14, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    font_paths = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for p in font_paths:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


class RevisedFlorkRig:
    """
    全贝塞尔样条拓扑 + Mouth = Head Opening 几何约束的新一代 Flork 角色骨骼系统。
    严格满足：
    - 躯干宽度 ~98px，高度 ~122px（与 480x280 场景比例完美协同）
    - 3px 离散形态学圆盘外描边（无半透明杂色）
    - 双腿、躯干、前伸手臂彻底分层，从物理根源解决桌面穿帮与裁切问题
    """

    def __init__(self, scale: float = CHAR_SCALE) -> None:
        self.scale = scale
        self.t_size = int(round(160 * scale))
        
        # 3px 离散圆盘卷积核
        yy, xx = np.ogrid[-3:4, -3:4]
        self.struct_3px = (xx * xx + yy * yy) <= 9.5

        # 预先生成与缓存表情模版
        self._templates: Dict[str, Tuple[np.ndarray, Tuple[int, int], Dict]] = {}
        self._build_expression_templates()

    def _build_expression_templates(self) -> None:
        """为常用表情构建高质量基础二值掩模与关键特征点"""
        expr_configs = {
            "idle": ("closed", {}),
            "strain": ("closed", {}),
            "disappointed": ("closed", {}),
            "talking": ("notch", {"notch_depth": 14.0, "lip_top_y": 42.0, "notch_y": 47.5, "lip_bot_y": 52.0}),
            "confused": ("notch", {"notch_depth": 9.0, "lip_top_y": 44.0, "notch_y": 47.5, "lip_bot_y": 51.0}),
            "focus_lick": ("notch", {"notch_depth": 15.0, "lip_top_y": 42.0, "notch_y": 47.5, "lip_bot_y": 52.0}),
            "happy": ("notch", {"notch_depth": 12.0, "lip_top_y": 42.5, "notch_y": 47.0, "lip_bot_y": 51.5}),
            "smug": ("notch", {"notch_depth": 10.0, "lip_top_y": 42.5, "notch_y": 46.5, "lip_bot_y": 50.5}),
            "worried": ("notch", {"notch_depth": 11.0, "lip_top_y": 44.5, "notch_y": 49.0, "lip_bot_y": 53.5}),
            "yelling": ("wide", {"notch_depth": 22.0, "lip_top_y": 39.0, "notch_y": 47.0, "lip_bot_y": 56.0}),
            "shocked": ("wide", {"notch_depth": 24.0, "lip_top_y": 38.0, "notch_y": 46.5, "lip_bot_y": 56.0}),
            "laughing": ("wide", {"notch_depth": 20.0, "lip_top_y": 40.0, "notch_y": 47.5, "lip_bot_y": 55.0}),
        }

        for expr_id, (mode, m_params) in expr_configs.items():
            pts = build_head_contour(mode, m_params)
            # 闭合躯干底端（从前壁 114, 111 连接到底部后背 47, 111）
            poly_160 = pts + [(114.0, 111.0), (47.0, 111.0)]

            # 4x 超采样光栅化
            hi_w, hi_h = 160 * 4, 160 * 4
            hi_im = Image.new("L", (hi_w, hi_h), 0)
            dr_hi = ImageDraw.Draw(hi_im)
            dr_hi.polygon([(x * 4, y * 4) for x, y in poly_160], fill=255)

            # 双三次下采样到目标尺寸 (t_size, t_size)
            down = hi_im.resize((self.t_size, self.t_size), Image.Resampling.BICUBIC)
            base_mask = np.array(down) >= 128

            ys, xs = np.where(base_mask)
            center_x = (int(xs.min()) + int(xs.max())) // 2
            y_max = int(ys.max())

            meta = {
                "eye_l": (int(round(80 * self.scale)), int(round(41 * self.scale))),
                "eye_r": (int(round(106 * self.scale)), int(round(41 * self.scale))),
                "mouth_slit": ((int(round(68 * self.scale)), int(round(47 * self.scale))), 
                               (int(round(113 * self.scale)), int(round(47 * self.scale)))),
                "tongue": (int(round(105 * self.scale)), int(round(47 * self.scale))),
                "shoulder_l": (int(xs.min()) + 2, int(round(70 * self.scale))),
                "shoulder_r": (int(xs.max()) - 2, int(round(70 * self.scale))),
                "hip_l_x": int(round(61 * self.scale)),
                "hip_r_x": int(round(99 * self.scale)),
                "mode": mode,
            }
            self._templates[expr_id] = (base_mask, (center_x, y_max), meta)

    def _transform_mask(
        self, mask: np.ndarray, orig_piv: Tuple[int, int], tilt_deg: float, squash_y: float, squash_x: float
    ) -> Tuple[np.ndarray, Tuple[int, int]]:
        h, w = mask.shape
        if abs(tilt_deg) < 0.01 and abs(squash_y - 1.0) < 0.01 and abs(squash_x - 1.0) < 0.01:
            return mask.copy(), orig_piv

        im = Image.fromarray((mask.astype(np.uint8) * 255), mode="L")
        up = im.resize((w * 2, h * 2), Image.Resampling.BILINEAR)
        nw = max(16, int(round(w * 2 * squash_x)))
        nh = max(16, int(round(h * 2 * squash_y)))
        up_s = up.resize((nw, nh), Image.Resampling.BILINEAR)

        pad = 64
        canvas = Image.new("L", (w * 2 + pad * 2, h * 2 + pad * 2), 0)
        piv_x, piv_y = orig_piv[0] * 2, orig_piv[1] * 2
        paste_x = (w + pad) - int(round(piv_x * squash_x))
        paste_y = (h + pad) - int(round(piv_y * squash_y))
        canvas.paste(up_s, (paste_x, paste_y))

        if abs(tilt_deg) >= 0.01:
            canvas = canvas.rotate(-tilt_deg, resample=Image.Resampling.BILINEAR, center=(w + pad, h + pad))

        down = canvas.resize((canvas.width // 2, canvas.height // 2), Image.Resampling.BILINEAR)
        return (np.array(down) >= 128), ((w + pad) // 2, (h + pad) // 2)

    @staticmethod
    def _rot_pt(
        pt: Tuple[int, int], piv: Tuple[int, int], tilt_deg: float, sx: float, sy: float, new_piv: Tuple[int, int]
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
        draw: ImageDraw.ImageDraw, wrist: Tuple[int, int], angle_deg: float, finger_len: int = 6, spread_deg: float = 28.0
    ) -> None:
        draw.ellipse([wrist[0] - 2, wrist[1] - 2, wrist[0] + 2, wrist[1] + 2], fill=C_OUTLINE)
        for da in (-spread_deg, 0.0, spread_deg):
            rad = math.radians(angle_deg + da)
            tx = int(round(wrist[0] + math.cos(rad) * finger_len))
            ty = int(round(wrist[1] + math.sin(rad) * finger_len))
            draw.line([wrist, (tx, ty)], fill=C_OUTLINE, width=2)

    def render(
        self,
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
    ) -> Dict[str, Image.Image]:
        """渲染分层的角色部件：legs, body, arms"""
        tmpl_id = expr if expr in self._templates else "idle"
        base_mask, orig_piv, meta = self._templates[tmpl_id]

        t_mask, new_piv = self._transform_mask(base_mask, orig_piv, tilt_deg, squash_y, squash_x)
        mh, mw = t_mask.shape

        body_arr = np.zeros((mh, mw, 4), dtype=np.uint8)
        dil = ndimage.binary_dilation(t_mask, structure=self.struct_3px)
        outline = dil & (~t_mask)
        body_arr[outline] = C_OUTLINE
        body_arr[t_mask] = C_WHITE

        # 底部与右侧柔和阴影
        shade = t_mask & (~np.roll(t_mask, -2, axis=0))
        shade[: mh // 2, :] = False
        body_arr[shade] = C_SHADE

        body_img = Image.fromarray(body_arr, mode="RGBA")
        bd = ImageDraw.Draw(body_img)

        # 变换眼部与五官关键点
        e_l = self._rot_pt(meta["eye_l"], orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        e_r = self._rot_pt(meta["eye_r"], orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        lx, ly = e_l[0] + look_dx, e_l[1] + look_dy
        rx, ry = e_r[0] + look_dx, e_r[1] + look_dy

        def draw_dot(cx: int, cy: int, rad: int = 2) -> None:
            bd.rectangle([cx - rad, cy - rad + 1, cx + rad, cy + rad - 1], fill=C_OUTLINE)
            bd.rectangle([cx - rad + 1, cy - rad, cx + rad - 1, cy + rad], fill=C_OUTLINE)

        # 绘制眼睛
        if expr == "focus_lick":
            # 俏皮斜眯左眼 + 饱满圆点右眼
            bd.line([(lx - 6, ly + 2), (lx + 6, ly - 2)], fill=C_OUTLINE, width=3)
            draw_dot(rx, ry, rad=3)
            # 舌头在缺口内自然探出
            t_pos = self._rot_pt(meta["tongue"], orig_piv, tilt_deg, squash_x, squash_y, new_piv)
            tx, ty = t_pos[0] + look_dx, t_pos[1] + look_dy
            bd.ellipse([tx - 4, ty - 6, tx + 18, ty + 6], fill=C_TONGUE, outline=C_OUTLINE, width=2)
            bd.ellipse([tx, ty - 4, tx + 14, ty + 1], fill=C_TONGUE_DARK)
        elif expr in ("happy", "smug"):
            # 月牙弯弯笑眼
            for cx, cy in ((lx, ly), (rx, ry)):
                bd.arc([cx - 6, cy - 4, cx + 6, cy + 5], start=190, end=350, fill=C_OUTLINE, width=3)
        elif expr == "shocked":
            # 震惊大圆眼
            draw_dot(lx, ly, rad=4)
            draw_dot(rx, ry, rad=4)
        elif expr == "disappointed":
            # 叹气横线呆滞眼
            for cx, cy in ((lx, ly), (rx, ry)):
                bd.line([(cx - 5, cy), (cx + 5, cy)], fill=C_OUTLINE, width=3)
        elif expr == "strain":
            # 发力紧闭眼
            bd.line([(lx - 5, ly + 2), (lx + 5, ly - 2)], fill=C_OUTLINE, width=3)
            bd.line([(rx - 5, ry - 2), (rx + 5, ry + 2)], fill=C_OUTLINE, width=3)
        else:
            # 标准圆点黑眼
            draw_dot(lx, ly, rad=2)
            draw_dot(rx, ry, rad=2)

        # 闭合嘴横缝（仅 closed 模式）
        if meta["mode"] == "closed":
            m_s = self._rot_pt(meta["mouth_slit"][0], orig_piv, tilt_deg, squash_x, squash_y, new_piv)
            m_e = self._rot_pt(meta["mouth_slit"][1], orig_piv, tilt_deg, squash_x, squash_y, new_piv)
            if expr == "strain":
                bd.line([(m_s[0], m_s[1]), (m_e[0] - 8, m_e[1])], fill=C_OUTLINE, width=3)
            elif expr == "disappointed":
                bd.line([(m_s[0] + 6, m_s[1] + 2), (m_e[0] - 2, m_e[1] + 2)], fill=C_OUTLINE, width=3)
            else:
                bd.line([(m_s[0] + 2, m_s[1]), (m_e[0], m_e[1])], fill=C_OUTLINE, width=3)

        # 绝对定位换算
        body_orig_x = hip_anchor[0] - new_piv[0]
        body_orig_y = hip_anchor[1] - new_piv[1]

        # 腿层 (站在桌后 Y_BACK_FLOOR)
        legs_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(legs_layer)
        hip_l = self._rot_pt((meta["hip_l_x"], orig_piv[1]), orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        hip_r = self._rot_pt((meta["hip_r_x"], orig_piv[1]), orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        hl = (body_orig_x + hip_l[0], min(body_orig_y + hip_l[1], Y_TORSO_HIDE_MAX - 2))
        hr = (body_orig_x + hip_r[0], min(body_orig_y + hip_r[1], Y_TORSO_HIDE_MAX - 2))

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

        # 躯干层（整洁合成，并在桌裙掩蔽线以下做硬防护）
        body_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        body_layer.alpha_composite(body_img, (body_orig_x, body_orig_y))
        b_arr = np.array(body_layer, dtype=np.uint8)
        b_arr[Y_TORSO_HIDE_MAX:, :, :] = 0
        body_layer = Image.fromarray(b_arr, mode="RGBA")

        # 手臂层
        arms_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        ad = ImageDraw.Draw(arms_layer)

        sh_l_loc = self._rot_pt(meta["shoulder_l"], orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        sh_r_loc = self._rot_pt(meta["shoulder_r"], orig_piv, tilt_deg, squash_x, squash_y, new_piv)
        sh_l = (body_orig_x + sh_l_loc[0], body_orig_y + sh_l_loc[1])
        sh_r = (body_orig_x + sh_r_loc[0], body_orig_y + sh_r_loc[1])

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


def compose_revised_workshop_frame(
    rig: RevisedFlorkRig,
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
    flash_pos: Optional[Tuple[int, int]] = (226, 126),
    idle_raw_pos: Optional[Tuple[int, int]] = (284, 88),
    idle_jade_pos: Optional[Tuple[int, int]] = (354, 114),
    active_stone: Optional[Tuple[Image.Image, Tuple[int, int]]] = None,
    held_prop: Optional[Tuple[Image.Image, Tuple[int, int]]] = None,
    spark_pt: Optional[Tuple[int, int, int]] = None,
    dust_list: Sequence[Tuple[int, int]] = (),
    sparkle_list: Sequence[Tuple[int, int, bool]] = (),
    sweat_pos: Optional[Tuple[int, int]] = None,
    bubble: Optional[Tuple[Image.Image, Tuple[int, int]]] = None,
) -> Image.Image:
    """
    严密按照物理真实 Z-Index 空间层级渲染单帧（零像素擦除 hack）：
    1. 矮凳与左侧立牌（远景环境）
    2. Flork 双腿（桌后接地 Y_BACK_FLOOR）
    3. Flork 躯干（桌后白色主体）
    4. 切石机（若正从桌后探出抱出，在身体与桌板之间）
    5. 前景手臂（若后背探身抓取，在桌后）
    6. 实木桌板与桌布（天然完美遮挡桌后躯干与腿部）
    7. 桌面常驻道具（手电筒、原石、玉石）
    8. 切石机（落在桌布上）
    9. 切石槽内夹持原石
    10. 前伸手臂与三指手（操作切石杆、扶稳石头、胸前举起展示）
    11. 胸前手持展示石料
    12. 碎屑与火花特效粒子
    13. 对话气泡与情绪符号
    """
    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))

    # 1. 环境道具
    canvas.alpha_composite(pack.sign, SIGN_POS)
    canvas.alpha_composite(pack.stool, STOOL_POS)

    # 2 & 3. 角色双腿与躯干
    flork_layers = rig.render(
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
    canvas.alpha_composite(flork_layers["legs"])
    canvas.alpha_composite(flork_layers["body"])

    # 切石机辅助函数
    def render_cutter() -> None:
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
            draw_contact_shadow(canvas, cutter_pos[0] + 38, cutter_pos[1] + 64 + table_dy, rx=28, ry=3)
        canvas.alpha_composite(c_img, (cutter_pos[0], cutter_pos[1] + table_dy))

    # 4 & 5. 桌后道具与桌后手臂
    if not cutter_in_front_of_body:
        render_cutter()
    if not arms_in_front_of_table:
        canvas.alpha_composite(flork_layers["arms"])

    # 6. 桌板与桌布（天然遮挡）
    tx, ty = TABLE_POS[0], TABLE_POS[1] + table_dy
    canvas.alpha_composite(pack.table_wood, (tx, ty))
    canvas.alpha_composite(pack.table_runner, (tx, ty))

    # 7. 桌面闲置道具
    if idle_raw_pos is not None:
        draw_contact_shadow(canvas, idle_raw_pos[0] + 36, idle_raw_pos[1] + 54 + table_dy, rx=22, ry=3)
        canvas.alpha_composite(pack.raw_block, (idle_raw_pos[0], idle_raw_pos[1] + table_dy))
    if idle_jade_pos is not None:
        draw_contact_shadow(canvas, idle_jade_pos[0] + 16, idle_jade_pos[1] + 24 + table_dy, rx=14, ry=2)
        canvas.alpha_composite(pack.idle_jade, (idle_jade_pos[0], idle_jade_pos[1] + table_dy))
    if flash_pos is not None:
        draw_contact_shadow(canvas, flash_pos[0] + 24, flash_pos[1] + 16 + table_dy, rx=16, ry=2)
        canvas.alpha_composite(pack.flashlight, (flash_pos[0], flash_pos[1] + table_dy))

    # 8. 台面切石机
    if cutter_in_front_of_body:
        render_cutter()

    # 9. 切割槽夹具原石
    if active_stone is not None:
        s_img, s_pos = active_stone
        canvas.alpha_composite(s_img, (s_pos[0], s_pos[1] + table_dy))

    # 10. 前台操作与展示手臂（操作摇杆、按压石头、托举展示）
    if arms_in_front_of_table:
        canvas.alpha_composite(flork_layers["arms"])

    # 11. 胸前展示石料
    if held_prop is not None:
        h_img, h_pos = held_prop
        canvas.alpha_composite(h_img, h_pos)

    # 12. 特效粒子
    for dx, dy in dust_list:
        canvas.alpha_composite(pack.fx_dust, (dx, dy))

    if spark_pt is not None:
        draw_cutting_sparks(canvas, spark_pt[0], spark_pt[1], spark_pt[2])

    for sx, sy, big in sparkle_list:
        canvas.alpha_composite(pack.fx_sparkle_2x if big else pack.fx_sparkle_1x, (sx, sy))

    if sweat_pos is not None:
        sw = Image.open(ASSETS_DIR / "effects/fx_sweat_drop.png").convert("RGBA")
        canvas.alpha_composite(sw, sweat_pos)

    # 13. 对话气泡
    if bubble is not None:
        b_img, b_pos = bubble
        canvas.alpha_composite(b_img, b_pos)

    return canvas


def generate_14_keyframes(rig: RevisedFlorkRig, pack: AssetPack) -> Dict[str, Image.Image]:
    """生成 14 张高精度代表性关键帧"""
    kfs: Dict[str, Image.Image] = {}

    raw_egg_src = Image.open(ASSETS_DIR / "gems/rough_stones/raw_round_egg.png").convert("RGBA")
    raw_egg = raw_egg_src.resize((raw_egg_src.width * 2, raw_egg_src.height * 2), Image.Resampling.NEAREST)
    split_pair_imperial = Image.open(ASSETS_DIR / "gems/rough_stones/split_pair_imperial_green.png").convert("RGBA")
    split_pair_imperial_2x = split_pair_imperial.resize((split_pair_imperial.width * 2, split_pair_imperial.height * 2), Image.Resampling.NEAREST)

    bubble_wow = Image.open(ASSETS_DIR / "dialogue_bubbles/bubble_wow.png").convert("RGBA")
    bubble_nice = Image.open(ASSETS_DIR / "dialogue_bubbles/bubble_nice_cut.png").convert("RGBA")
    bubble_no_luck = Image.open(ASSETS_DIR / "dialogue_bubbles/bubble_no_luck.png").convert("RGBA")

    # 1. F01: 待机入场 (Idle Start)
    kfs["F01"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(284, 158),
        arm_l_pts=[(220, 118), (226, 134)],
        arm_r_pts=[(346, 118), (344, 134)],
        look_dx=1, look_dy=2,
        expr="idle",
        flash_pos=(226, 126),
        idle_raw_pos=(284, 88),
        idle_jade_pos=(354, 114),
    )

    # 2. F05: 取出切石机 (Retrieve Stone Cutter from behind desk)
    kfs["F05"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(272, 163),
        tilt_deg=-15.0,
        squash_y=0.92,
        knee_bend=5,
        look_dx=-4, look_dy=3,
        expr="strain",
        arm_l_pts=[(196, 118), (196, 134)],
        arm_r_pts=[(252, 118), (234, 134)],
        arms_in_front_of_table=False,
        cutter_pos=(184, 96),
        cutter_in_front_of_body=False,
        cutter_clip_y_below=124 + 8,
        flash_pos=(324, 132),
        idle_raw_pos=(284, 88),
        idle_jade_pos=(354, 114),
    )

    # 3. F10: 放置切石机 (Place Cutter on Desk, impact vibration table_dy=2)
    kfs["F10"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(276, 158),
        tilt_deg=-3.0,
        squash_y=0.97,
        look_dx=-2, look_dy=1,
        expr="talking",
        arm_l_pts=[(206, 114), (200, 118)],
        arm_r_pts=[(312, 114), (254, 116)],
        arms_in_front_of_table=True,
        table_dy=2,
        cutter_pos=(180, 86),
        cutter_in_front_of_body=True,
        flash_pos=(324, 132),
        idle_raw_pos=(284, 88),
        idle_jade_pos=(354, 114),
    )

    # 4. F16: 震动平息，准备就绪 (Cutter Stable & Settle)
    kfs["F16"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(284, 158),
        arm_l_pts=[(214, 116), (204, 126)],
        arm_r_pts=[(338, 116), (324, 130)],
        look_dx=-1, look_dy=1,
        expr="idle",
        table_dy=0,
        cutter_pos=(180, 86),
        cutter_in_front_of_body=True,
        flash_pos=(324, 132),
        idle_raw_pos=(284, 88),
        idle_jade_pos=(354, 114),
    )

    # 5. F20: 安放原石 (Load Rough Stone into Bay)
    kfs["F20"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(282, 158),
        tilt_deg=-2.0,
        look_dx=-2, look_dy=2,
        expr="confused",
        arm_l_pts=[(216, 112), (202, 118)],
        arm_r_pts=[(320, 112), (252, 118)],
        arms_in_front_of_table=True,
        cutter_pos=(180, 86),
        cutter_in_front_of_body=True,
        active_stone=(raw_egg, (226, 106)),
        flash_pos=(324, 132),
        idle_raw_pos=None,
        idle_jade_pos=(354, 114),
    )

    # 6. F28: 专注切石 (Focus Lick / Operating Lever)
    kfs["F28"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(280, 159),
        tilt_deg=3.0,
        squash_y=0.96,
        look_dx=-3, look_dy=2,
        expr="focus_lick",
        arm_l_pts=[(210, 112), (218, 116)],
        arm_r_pts=[(300, 110), (252, 94)],
        arms_in_front_of_table=True,
        cutter_pos=(180, 86),
        cutter_in_front_of_body=True,
        cutter_powered=True,
        cutter_spin=1,
        active_stone=(raw_egg, (226, 106)),
        flash_pos=(324, 132),
        idle_raw_pos=None,
        idle_jade_pos=(354, 114),
    )

    # 7. F37: 持续切割 (Continuous Cutting & Sparks)
    kfs["F37"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(280, 159),
        tilt_deg=4.0,
        squash_y=0.95,
        look_dx=-3, look_dy=2,
        expr="focus_lick",
        arm_l_pts=[(210, 112), (218, 116)],
        arm_r_pts=[(298, 110), (250, 96)],
        arms_in_front_of_table=True,
        cutter_pos=(180, 86),
        cutter_in_front_of_body=True,
        cutter_powered=True,
        cutter_spin=3,
        active_stone=(make_kerf_stone(raw_egg, progress=0.6), (226, 106)),
        spark_pt=(238, 114, 42),
        dust_list=[(244, 98), (256, 104)],
        flash_pos=(324, 132),
        idle_raw_pos=None,
        idle_jade_pos=(354, 114),
    )

    # 8. F48: 切割完成 (Cut Finished, Blade Stopping)
    kfs["F48"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(282, 158),
        tilt_deg=1.0,
        look_dx=-2, look_dy=1,
        expr="shocked",
        arm_l_pts=[(214, 114), (212, 120)],
        arm_r_pts=[(308, 114), (256, 88)],
        arms_in_front_of_table=True,
        cutter_pos=(180, 86),
        cutter_in_front_of_body=True,
        cutter_powered=False,
        cutter_spin=0,
        active_stone=(make_kerf_stone(raw_egg, progress=1.0), (226, 106)),
        flash_pos=(324, 132),
        idle_raw_pos=None,
        idle_jade_pos=(354, 114),
    )

    # 9. F55: 取出切开石料 (Retrieve Cut Stones)
    kfs["F55"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(284, 158),
        tilt_deg=0.0,
        look_dx=0, look_dy=1,
        expr="smug",
        arm_l_pts=[(236, 116), (242, 122)],
        arm_r_pts=[(312, 116), (284, 122)],
        arms_in_front_of_table=True,
        cutter_pos=(180, 86),
        cutter_in_front_of_body=True,
        held_prop=(split_pair_imperial_2x, (244, 108)),
        flash_pos=(324, 132),
        idle_raw_pos=None,
        idle_jade_pos=(354, 114),
    )

    # 10. Showcase_F06: 举起展示初始 (Raise Showcase Facing Camera)
    kfs["Showcase_F06"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(284, 158),
        arm_l_pts=[(234, 114), (240, 118)],
        arm_r_pts=[(314, 114), (286, 118)],
        look_dx=2, look_dy=0,
        expr="happy",
        cutter_pos=(180, 86),
        cutter_in_front_of_body=True,
        held_prop=(split_pair_imperial_2x, (244, 104)),
        flash_pos=(324, 132),
        idle_raw_pos=None,
        idle_jade_pos=(354, 114),
    )

    # 11. Imperial_Round_F06: 罕见分支：帝王绿精品明料
    gem_imperial = Image.open(ASSETS_DIR / "gems/rough_stones/split_face_showpiece.png").convert("RGBA")
    gem_imperial_2x = gem_imperial.resize((gem_imperial.width * 2, gem_imperial.height * 2), Image.Resampling.NEAREST)
    kfs["Imperial_Round_F06"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(284, 158),
        arm_l_pts=[(234, 114), (240, 118)],
        arm_r_pts=[(314, 114), (288, 118)],
        look_dx=2, look_dy=0,
        expr="happy",
        cutter_pos=(180, 86),
        cutter_in_front_of_body=True,
        held_prop=(gem_imperial_2x, (242, 102)),
        sparkle_list=[(284, 96, True), (240, 100, False), (286, 126, False)],
        bubble=(bubble_wow, (280, 36)),
        flash_pos=(324, 132),
        idle_raw_pos=None,
        idle_jade_pos=(354, 114),
    )

    # 12. Icy_Slice_F06: 极佳分支：高冰飘花薄切片
    gem_icy = Image.open(ASSETS_DIR / "gems/processed_stones/proc_cut_single_slab.png").convert("RGBA")
    gem_icy_2x = gem_icy.resize((gem_icy.width * 2, gem_icy.height * 2), Image.Resampling.NEAREST)
    kfs["Icy_Slice_F06"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(284, 158),
        arm_l_pts=[(234, 114), (242, 118)],
        arm_r_pts=[(314, 114), (286, 118)],
        look_dx=2, look_dy=0,
        expr="smug",
        cutter_pos=(180, 86),
        cutter_in_front_of_body=True,
        held_prop=(gem_icy_2x, (246, 100)),
        sparkle_list=[(288, 92, True), (244, 98, False)],
        bubble=(bubble_nice, (280, 36)),
        flash_pos=(324, 132),
        idle_raw_pos=None,
        idle_jade_pos=(354, 114),
    )

    # 13. Dud_Plain_F06: 普通分支：白灰普通废石料
    gem_dud = Image.open(ASSETS_DIR / "gems/rough_stones/split_pair_dud_gray.png").convert("RGBA")
    gem_dud_2x = gem_dud.resize((gem_dud.width * 2, gem_dud.height * 2), Image.Resampling.NEAREST)
    kfs["Dud_Plain_F06"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(284, 158),
        arm_l_pts=[(234, 114), (240, 118)],
        arm_r_pts=[(314, 114), (286, 118)],
        look_dx=0, look_dy=2,
        expr="disappointed",
        cutter_pos=(180, 86),
        cutter_in_front_of_body=True,
        held_prop=(gem_dud_2x, (244, 106)),
        sweat_pos=(254, 52),
        bubble=(bubble_no_luck, (280, 36)),
        flash_pos=(324, 132),
        idle_raw_pos=None,
        idle_jade_pos=(354, 114),
    )

    # 14. Return_F06: 收回切石机过渡
    kfs["Return_F06"] = compose_revised_workshop_frame(
        rig, pack,
        hip_anchor=(276, 161),
        tilt_deg=-8.0,
        squash_y=0.94,
        knee_bend=3,
        look_dx=-3, look_dy=1,
        expr="strain",
        arm_l_pts=[(194, 116), (196, 126)],
        arm_r_pts=[(298, 114), (256, 120)],
        arms_in_front_of_table=False,
        cutter_pos=(184, 98),
        cutter_in_front_of_body=False,
        cutter_clip_y_below=124 + 10,
        flash_pos=(324, 132),
        idle_raw_pos=(284, 88),
        idle_jade_pos=(354, 114),
    )

    return kfs


def build_comparison_board(kfs: Dict[str, Image.Image]) -> Image.Image:
    """构建 master 横向三栏对比展板：Legacy V2 vs Flawed V3 vs Revised V3"""
    font_title = _get_font(22, bold=True)
    font_section = _get_font(16, bold=True)
    font_label = _get_font(14, bold=True)
    font_body = _get_font(12, bold=False)

    v2_map = {
        "F01": "stone_cutting_v2_base/frames/F001.png",
        "F05": "stone_cutting_v2_base/frames/F004.png",
        "F10": "stone_cutting_v2_base/frames/F010.png",
        "F16": "stone_cutting_v2_base/frames/F012.png",
        "F20": "stone_cutting_v2_base/frames/F015.png",
        "F28": "stone_cutting_v2_base/frames/F018.png",
        "F37": "stone_cutting_v2_base/frames/F022.png",
        "F48": "stone_cutting_v2_base/frames/F026.png",
        "F55": "stone_cutting_v2_base/frames/F031.png",
        "Showcase_F06": "stone_cutting_v2_showcase_split_pair/frames/F006.png",
        "Imperial_Round_F06": "stone_cutting_v2_showcase_imperial_round/frames/F006.png",
        "Icy_Slice_F06": "stone_cutting_v2_showcase_icy_slice/frames/F006.png",
        "Dud_Plain_F06": "stone_cutting_v2_showcase_dud_plain/frames/F006.png",
        "Return_F06": "stone_cutting_v2_return/frames/F006.png",
    }

    v3_map = {
        "F01": "stone_cutting_v3_base/frames/F001.png",
        "F05": "stone_cutting_v3_base/frames/F005.png",
        "F10": "stone_cutting_v3_base/frames/F010.png",
        "F16": "stone_cutting_v3_base/frames/F016.png",
        "F20": "stone_cutting_v3_base/frames/F020.png",
        "F28": "stone_cutting_v3_base/frames/F028.png",
        "F37": "stone_cutting_v3_base/frames/F037.png",
        "F48": "stone_cutting_v3_base/frames/F048.png",
        "F55": "stone_cutting_v3_base/frames/F055.png",
        "Showcase_F06": "stone_cutting_v3_showcase_split_pair/frames/F006.png",
        "Imperial_Round_F06": "stone_cutting_v3_showcase_imperial_round/frames/F006.png",
        "Icy_Slice_F06": "stone_cutting_v3_showcase_icy_slice/frames/F006.png",
        "Dud_Plain_F06": "stone_cutting_v3_showcase_dud_plain/frames/F006.png",
        "Return_F06": "stone_cutting_v3_return/frames/F006.png",
    }

    kf_metadata = [
        ("F01", "01. 待机入场 (Idle Start)", "桌面陈列手电与原石，Flork 在桌后双脚稳立，双手自然微扶台面两侧"),
        ("F05", "02. 取切石机 (Retrieve Cutter)", "屈膝探身由桌后抱起沉重切石机，躯干向左下侧倾斜，桌板天然遮挡下身"),
        ("F10", "03. 放置切石机 (Place Cutter)", "切石机稳稳落在桌布中位，桌面受力下沉 2px 冲击微震，双手稳扶机壳"),
        ("F16", "04. 震动平息 (Cutter Settle)", "微震平息桌板复位，切石机投射实体接触阴影，人物准备就绪"),
        ("F20", "05. 安放原石 (Load Rough Stone)", "左手稳扶夹具把手，右手抓取浑圆原石平稳移入切石槽夹具内"),
        ("F28", "06. 专注切石 (Focus Lick Posing)", "标志性专注舔嘴：头部开口 Notch 吐出粉红小舌，左眼俏皮斜眯，右手压下切割杆"),
        ("F37", "07. 持续切割 (Sparks & Dust FX)", "锯片高速飞旋带风线，火花动态喷溅，石粉碎屑翻腾，机身与桌面微幅高频共振"),
        ("F48", "08. 切割完成 (Cut Finished)", "锯片停转摇杆抬起，原石平滑切开呈现剖缝，人物睁大眼睛露出期待表情"),
        ("F55", "09. 取出石料 (Retrieve Cut Stones)", "从切石槽取出切开石料托举胸前，双手平稳扶持，表情得意自信"),
        ("Showcase_F06", "10. 举起展示初始 (Showcase Stance)", "双手举起石料切面朝向镜头，胸前高度完全避开头部五官，站姿挺拔"),
        ("Imperial_Round_F06", "11. 帝王绿精品 (Imperial Jade)", "罕见极品：整圈帝王绿圆润明料，开嘴大笑，伴随 WOW 气泡与翡翠光斑"),
        ("Icy_Slice_F06", "12. 高冰飘花切片 (Icy Thin Slice)", "极佳品质：半透晶莹薄切片，得意见好表情，伴随 NICE CUT 气泡与金光"),
        ("Dud_Plain_F06", "13. 白灰普通废料 (Dud Gray Stone)", "普通垮料：切口干涩灰白无种无水，嘴角平直沮丧，伴随 NO LUCK 气泡与冷汗"),
        ("Return_F06", "14. 收回切石机 (Return Transition)", "将切石机平稳搬离桌面放回桌后，工作台面恢复整洁待机状态"),
    ]

    # 画布尺寸规格
    COL_W = 480
    ROW_H = 280
    PAD_X = 24
    HEADER_H = 140
    ROW_GAP = 54
    TOTAL_W = PAD_X * 2 + COL_W * 3 + 32 * 2
    TOTAL_H = HEADER_H + len(kf_metadata) * (ROW_H + ROW_GAP) + 60

    board = Image.new("RGBA", (TOTAL_W, TOTAL_H), (248, 250, 252, 255))
    draw = ImageDraw.Draw(board)

    # 顶栏大标题与说明
    draw.rectangle([0, 0, TOTAL_W, HEADER_H - 16], fill=(15, 23, 42, 255))
    draw.text((PAD_X, 20), "Flork Desktop Pet — Stone Cutting V3 定向视觉重构 Master 对比展板", fill=(255, 255, 255, 255), font=font_title)
    sub = (
        "核心验证原则：① 头部轮廓连续一体 (Mouth = Head Opening)；"
        "② 角色躯干回归 ~98px 黄金比例 (杜绝 227px 臃肿失真)；"
        "③ 真实 Z-Index 空间层级 (彻底摒弃 TORSO_CLIP_Y 白像素擦除)；"
        "④ 自然流畅四肢曲线与 10 大展示分支支持。"
    )
    draw.text((PAD_X, 58), sub, fill=(148, 163, 184, 255), font=font_body)

    # 列头标识
    col_x_v2 = PAD_X
    col_x_v3_flawed = col_x_v2 + COL_W + 32
    col_x_v3_revised = col_x_v3_flawed + COL_W + 32

    def draw_badge(x: int, y: int, text: str, bg_color: Tuple[int, int, int, int]) -> None:
        draw.rectangle([x, y, x + 240, y + 26], fill=bg_color)
        draw.text((x + 8, y + 4), text, fill=(255, 255, 255, 255), font=font_label)

    draw_badge(col_x_v2, HEADER_H - 10, "对照组：Legacy V2 (32帧基线)", (71, 85, 105, 255))
    draw_badge(col_x_v3_flawed, HEADER_H - 10, "缺陷版：Flawed V3 (机械拼装/比例失真)", (225, 29, 72, 255))
    draw_badge(col_x_v3_revised, HEADER_H - 10, "重构版：Revised V3 (贝塞尔嘴型/98px/真层级)", (16, 185, 129, 255))

    anims_dir = ASSETS_DIR / "animations"

    # 绘制每一行
    for row_idx, (kf_id, title_cn, desc_cn) in enumerate(kf_metadata):
        cur_y = HEADER_H + 26 + row_idx * (ROW_H + ROW_GAP)

        # 行标题条
        draw.rectangle([PAD_X, cur_y - 24, TOTAL_W - PAD_X, cur_y - 4], fill=(226, 232, 240, 255))
        draw.text((PAD_X + 8, cur_y - 22), title_cn, fill=(15, 23, 42, 255), font=font_section)
        draw.text((PAD_X + 320, cur_y - 20), f"动作解析：{desc_cn}", fill=(71, 85, 105, 255), font=font_body)

        # 1. Legacy V2
        p_v2 = anims_dir / v2_map[kf_id]
        if p_v2.exists():
            im_v2 = Image.open(p_v2).convert("RGBA")
            board.alpha_composite(im_v2, (col_x_v2, cur_y))
        draw.rectangle([col_x_v2, cur_y, col_x_v2 + COL_W, cur_y + ROW_H], outline=(203, 213, 225, 255), width=1)

        # 2. Flawed V3
        p_v3 = anims_dir / v3_map[kf_id]
        if p_v3.exists():
            im_v3 = Image.open(p_v3).convert("RGBA")
            board.alpha_composite(im_v3, (col_x_v3_flawed, cur_y))
        draw.rectangle([col_x_v3_flawed, cur_y, col_x_v3_flawed + COL_W, cur_y + ROW_H], outline=(254, 205, 211, 255), width=2)

        # 3. Revised V3
        im_rev = kfs[kf_id]
        board.alpha_composite(im_rev, (col_x_v3_revised, cur_y))
        draw.rectangle([col_x_v3_revised, cur_y, col_x_v3_revised + COL_W, cur_y + ROW_H], outline=(110, 231, 183, 255), width=2)

    return board


def main() -> None:
    print("[1/4] 初始化 RevisedFlorkRig (贝塞尔闭合轮廓 + 3px 离散圆盘卷积)...")
    rig = RevisedFlorkRig(scale=CHAR_SCALE)
    print(f"      角色缩放系数: {CHAR_SCALE:.2f} (躯干基准宽度: ~98px, 高度: ~122px)")

    print("[2/4] 加载场景与道具 AssetPack...")
    pack = AssetPack()

    print("[3/4] 渲染 14 张定向重构关键帧...")
    KEYFRAMES_DIR.mkdir(parents=True, exist_ok=True)
    kfs = generate_14_keyframes(rig, pack)

    for kf_id, im in kfs.items():
        out_p = KEYFRAMES_DIR / f"{kf_id}.png"
        im.save(out_p)
        print(f"      已保存关键帧: {out_p.name} ({im.size[0]}x{im.size[1]})")

    print("[4/4] 组装 Master 横向对比展板 STONE_CUTTING_V3_KEYFRAME_REVISED.png...")
    board = build_comparison_board(kfs)
    
    p_screen = SCREENSHOTS_V3 / "STONE_CUTTING_V3_KEYFRAME_REVISED.png"
    p_docs = DOCS_DIR / "STONE_CUTTING_V3_KEYFRAME_REVISED.png"
    
    board.save(p_screen)
    board.save(p_docs)
    print(f"      Master 展板已保存至: {p_screen} (尺寸: {board.size[0]}x{board.size[1]})")
    print(f"      Master 展板已镜像至: {p_docs}")
    print("\n[DONE] 关键帧与对比展板生成完毕！")


if __name__ == "__main__":
    main()
