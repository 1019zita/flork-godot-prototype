# -*- coding: utf-8 -*-
"""
tools/build_stone_cutting_v3.py
Flork Stone Cutting V3 动作组资产生成器（深嘴腔 + 三层 Z-Order + 单臂无重影收尾版）
- stone_cutting_v3_base (56 帧)
- 10 个 stone_cutting_v3_showcase_<result_id> (各 12 帧，共 120 帧)
- stone_cutting_v3_return (12 帧)
- 各自独立的 manifest.json 与 preview.gif
- 静态故事板与总览图

严格遵守冻结基线边界：
- 仅操作 assets/animations/stone_cutting_v3_* 与 docs/screenshots/v3/
- 绝不触碰 V2、原始 G0/G2 冻结动画、assets/characters/locked/ 及其他冻结资产
- 全帧严格 480x280，硬 Alpha {0, 255}
"""

import argparse
import json
import math
import pathlib
import sys
from typing import Optional, Tuple, List
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# 导入已通过人工验收的新版深嘴腔表情库
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_flork_expression_atlas import (
    render_flork_expression,
    COLOR_OUTLINE,
    COLOR_BODY,
    COLOR_SHADOW,
    COLOR_TONGUE,
    COLOR_TONGUE_SH,
    COLOR_TEARS,
    COLOR_TEARS_SH,
    COLOR_ANGER,
    COLOR_GOLD,
    COLOR_JADE,
)

ROOT = pathlib.Path(__file__).resolve().parent.parent
ANIM_DIR = ROOT / "assets/animations"
SCENE_DIR = ROOT / "assets/scene"
PROPS_DIR = ROOT / "assets/props"
GEMS_DIR = ROOT / "assets/gems"
SIGNS_DIR = ROOT / "assets/signs"
BUBBLES_DIR = ROOT / "assets/dialogue_bubbles"
EFFECTS_DIR = ROOT / "assets/effects"

CANVAS_W = 480
CANVAS_H = 280

# 场景空间基准坐标 (480x280，严格对齐 idle 2x 桌椅与地面基线)
TABLE_POS = (152, 88)        # scene_table_wood 2x (256x144) -> 台面 Y=124..152, 桌裙底 Y=162, 桌布底 Y=172
CUTTER_BASE_POS = (274, 86)  # 切石机 2x (76x68) -> 底座贴合桌面 Y=154，位于角色脸右前方绝不挡嘴
SIGN_POS = (34, 174)         # 浏览立牌 1x (84x56)
STOOL_POS = (382, 142)       # 小木凳 2x (68x72)
FLORK_BASE_X = 258           # 人物中轴 X（头部中心≈262对齐 idle=265，双脚稳落两前桌腿之间空档）
FLORK_FEET_Y = 212           # 人物双脚站立地面基线 Y
FLORK_SCALE = 1.42           # 160 * 1.42 = 227px
TORSO_CLIP_Y = 160           # 严格裁切躯干层至桌裙上方，杜绝躯干底黑线漏出桌下
GEM_CENTER_X = 250           # 胸前双手托举玉石中心 X
BUBBLE_POS = (324, 18)       # 对话气泡位置（人物头右上方，绝不遮挡惊叹号/声波）

# 读取静态道具素材并缓存（只读）
img_table_wood = Image.open(SCENE_DIR / "scene_table_wood.png").convert("RGBA")
img_table_runner = Image.open(SCENE_DIR / "scene_table_cloth_runner.png").convert("RGBA")
img_cutter = Image.open(PROPS_DIR / "prop_stone_cutter.png").convert("RGBA")
img_sign = Image.open(SIGNS_DIR / "sign_browse_freely.png").convert("RGBA")
img_stool = Image.open(PROPS_DIR / "prop_small_stool.png").convert("RGBA")

img_table_wood_2x = img_table_wood.resize((img_table_wood.width * 2, img_table_wood.height * 2), Image.Resampling.NEAREST)
img_table_runner_2x = img_table_runner.resize((img_table_runner.width * 2, img_table_runner.height * 2), Image.Resampling.NEAREST)
img_cutter_2x = img_cutter.resize((img_cutter.width * 2, img_cutter.height * 2), Image.Resampling.NEAREST)
img_stool_2x = img_stool.resize((img_stool.width * 2, img_stool.height * 2), Image.Resampling.NEAREST)

# 10 大展示分支定义
SHOWCASE_DEFS = [
    {
        "id": "imperial_round",
        "name": "帝王绿精品明料",
        "tier": "rare",
        "material": "imperial_jade",
        "cut_type": "single_round_face",
        "weight": 10.0,
        "gem_file": GEMS_DIR / "rough_stones/split_face_showpiece.png",
        "bubble_file": BUBBLES_DIR / "bubble_wow.png",
        "expression": "happy",
        "sparkle_type": "jade_sparkle",
    },
    {
        "id": "icy_slice",
        "name": "高冰飘花薄切片",
        "tier": "great",
        "material": "icy_floating_flower",
        "cut_type": "thin_translucent_slice",
        "weight": 14.0,
        "gem_file": GEMS_DIR / "processed_stones/proc_cut_single_slab.png",
        "bubble_file": BUBBLES_DIR / "bubble_nice_cut.png",
        "expression": "smug",
        "sparkle_type": "gold_sparkle",
    },
    {
        "id": "split_pair",
        "name": "对半满绿双切块",
        "tier": "great",
        "material": "vivid_green_core",
        "cut_type": "dual_split_pair",
        "weight": 14.0,
        "gem_file": GEMS_DIR / "rough_stones/split_pair_imperial_green.png",
        "bubble_file": BUBBLES_DIR / "bubble_opened_green.png",
        "expression": "laughing",
        "sparkle_type": "jade_sparkle",
    },
    {
        "id": "windowed_good",
        "name": "开窗见绿俏色石",
        "tier": "good",
        "material": "windowed_green",
        "cut_type": "bevel_window_cut",
        "weight": 16.0,
        "gem_file": GEMS_DIR / "rough_stones/win_big_imperial.png",
        "bubble_file": BUBBLES_DIR / "bubble_looks_good.png",
        "expression": "talking",
        "sparkle_type": "none",
    },
    {
        "id": "dud_plain",
        "name": "白灰普通废石料",
        "tier": "common",
        "material": "plain_gray_rock",
        "cut_type": "dry_split_dud",
        "weight": 12.0,
        "gem_file": GEMS_DIR / "rough_stones/split_pair_dud_gray.png",
        "bubble_file": BUBBLES_DIR / "bubble_no_luck.png",
        "expression": "disappointed",
        "sparkle_type": "dark_cloud",
    },
    {
        "id": "white_mist_jade",
        "name": "白雾半透温润玉",
        "tier": "good",
        "material": "white_mist_jade",
        "cut_type": "soft_cushion_cut",
        "weight": 12.0,
        "gem_file": GEMS_DIR / "processed_stones/proc_white_mist_jade.png",
        "bubble_file": BUBBLES_DIR / "bubble_checking.png",
        "expression": "neutral_closed",
        "sparkle_type": "none",
    },
    {
        "id": "spring_floating_flower",
        "name": "春彩飘花方料",
        "tier": "great",
        "material": "pastel_spring_flower",
        "cut_type": "cubic_block_cut",
        "weight": 10.0,
        "gem_file": GEMS_DIR / "processed_stones/proc_pastel_spring_cube.png",
        "bubble_file": BUBBLES_DIR / "bubble_wow.png",
        "expression": "happy",
        "sparkle_type": "jade_sparkle",
    },
    {
        "id": "deep_oldmine",
        "name": "深色老坑浓绿料",
        "tier": "rare",
        "material": "deep_oldmine_jade",
        "cut_type": "solid_ingot_block",
        "weight": 8.0,
        "gem_file": GEMS_DIR / "processed_stones/proc_deep_oldmine_block.png",
        "bubble_file": BUBBLES_DIR / "bubble_opened_green.png",
        "expression": "smug",
        "sparkle_type": "gold_sparkle",
    },
    {
        "id": "multifacet_prism",
        "name": "多面几何棱晶料",
        "tier": "rare",
        "material": "crystal_multifacet",
        "cut_type": "multifacet_gem_cut",
        "weight": 8.0,
        "gem_file": GEMS_DIR / "processed_stones/proc_cut_multifacet_block.png",
        "bubble_file": BUBBLES_DIR / "bubble_wow.png",
        "expression": "shocked",
        "sparkle_type": "gold_sparkle",
    },
    {
        "id": "cracked_mixed",
        "name": "裂纹杂色瑕疵料",
        "tier": "common",
        "material": "cracked_moss_rock",
        "cut_type": "moss_broke_split",
        "weight": 16.0,
        "gem_file": GEMS_DIR / "rough_stones/cut_half_moss_broke.png",
        "bubble_file": BUBBLES_DIR / "bubble_oops.png",
        "expression": "worried",
        "sparkle_type": "sweat_drop",
    },
]


def _enforce_hard_alpha(im: Image.Image) -> Image.Image:
    """强制硬二值 Alpha {0, 255}，消除任何半透明残边"""
    arr = np.array(im, dtype=np.uint8)
    mask = arr[:, :, 3] >= 128
    arr[:, :, 3] = np.where(mask, 255, 0)
    arr[~mask, :3] = 0
    return Image.fromarray(arr, mode="RGBA")


def _strip_original_limbs(char_160: Image.Image, strip_left_arm: bool, strip_right_arm: bool) -> Tuple[Image.Image, Image.Image]:
    """
    在 160x160 基准空间中精确剥离原图下垂手臂与双腿：
    - body_160: 仅保留 y <= 110 躯干与头部，并按需剥离左/右原版下垂手臂（杜绝四只手重影）
    - legs_160: 仅保留 y >= 114 纯双腿双脚（彻底剥离 y=112..113 躯干底水平黑线，杜绝桌底穿帮）
    """
    arr = np.array(char_160, dtype=np.uint8)
    body_arr = arr.copy()
    legs_arr = np.zeros_like(arr)

    # 双腿层仅保留 y >= 114
    legs_arr[114:, :, :] = arr[114:, :, :]
    # 躯干层裁掉 y >= 111（去掉躯干底黑线与双腿）
    body_arr[111:, :, :] = 0

    is_white = (arr[:, :, 3] == 255) & (arr[:, :, 0] > 200) & (arr[:, :, 1] > 200) & (arr[:, :, 2] > 200)

    for y in range(56, 105):
        wxs = np.where(is_white[y, :])[0]
        if len(wxs) == 0:
            continue
        w_left = int(wxs.min())
        w_right = int(wxs.max())
        # 躯干轮廓紧贴白体左右各 2px，轮廓外侧全部为原版垂下手臂像素
        # 注意：深张嘴表情 (shocked/laughing/yelling) 的下唇延伸至 x=111..112，
        # 原版外伸右臂位于 x>=113，因此右侧裁切下限锁定为 113，避免误裁下唇！
        if strip_left_arm:
            cut_l = max(0, w_left - 2)
            body_arr[y, :cut_l, :] = 0
        if strip_right_arm:
            cut_r = max(113, min(160, w_right + 3))
            body_arr[y, cut_r:, :] = 0

    return Image.fromarray(body_arr, mode="RGBA"), Image.fromarray(legs_arr, mode="RGBA")


def _compute_elbow(shoulder: Tuple[int, int], wrist: Tuple[int, int], bend_x: int, bend_y: int) -> Tuple[int, int]:
    """计算自然连续的肘关节坐标，确保上臂与前臂关节顺滑不折断"""
    mx = (shoulder[0] + wrist[0]) // 2 + bend_x
    my = (shoulder[1] + wrist[1]) // 2 + bend_y
    return (mx, my)


def render_character_layers(
    expr_id: str = "neutral_closed",
    pos_x: int = FLORK_BASE_X,
    pos_y: int = FLORK_FEET_Y,
    scale: float = FLORK_SCALE,
    crouch_y: int = 0,
    arm_l_pose: str = "down",
    arm_r_pose: str = "down",
    arm_l_target: Optional[Tuple[int, int]] = None,
    arm_r_target: Optional[Tuple[int, int]] = None,
) -> dict:
    """
    返回分层渲染的角色字典：
      - "legs": 桌后双腿层（仅双腿与双脚，无躯干底黑线）
      - "body": 桌后躯干头部层（已精准剥离动态侧旧垂臂，裁切至桌裙内）
      - "arms_fg": 桌前/道具前动态手臂与三指手层（关节连续，真实握持道具）
    """
    char_160 = render_flork_expression(expr_id)
    strip_l = (arm_l_pose != "down")
    strip_r = (arm_r_pose != "down")
    body_160, legs_160 = _strip_original_limbs(char_160, strip_l, strip_r)

    target_w = int(round(160 * scale))
    target_h = int(round(160 * scale))
    body_scaled = body_160.resize((target_w, target_h), Image.Resampling.NEAREST)
    legs_scaled = legs_160.resize((target_w, target_h), Image.Resampling.NEAREST)

    offset_x = pos_x - target_w // 2
    offset_y = (pos_y + crouch_y) - int(round(144 * scale))

    legs_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    legs_layer.alpha_composite(legs_scaled, (offset_x, offset_y))

    body_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    body_layer.alpha_composite(body_scaled, (offset_x, offset_y))
    # 严格裁切躯干层至桌裙上方，杜绝躯干在桌下露边
    b_arr = np.array(body_layer, dtype=np.uint8)
    b_arr[TORSO_CLIP_Y:, :, :] = 0
    body_layer = Image.fromarray(b_arr, mode="RGBA")

    arms_fg = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(arms_fg)

    # 精确肩关节锚点（紧贴 160 原图左右轮廓线 x=50 与 x=111, y=62）
    shoulder_l = (offset_x + int(round(50 * scale)), offset_y + int(round(62 * scale)))
    shoulder_r = (offset_x + int(round(111 * scale)), offset_y + int(round(62 * scale)))

    def draw_thick_limb(p1: Tuple[int, int], p2: Tuple[int, int], width: int = 4):
        draw.line([p1, p2], fill=COLOR_OUTLINE, width=width)
        r = width // 2
        draw.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=COLOR_OUTLINE)
        draw.ellipse([p2[0] - r, p2[1] - r, p2[0] + r, p2[1] + r], fill=COLOR_OUTLINE)

    def draw_3finger_hand(wrist: Tuple[int, int], angle_rad: float, length: int = 7):
        draw.ellipse([wrist[0] - 2, wrist[1] - 2, wrist[0] + 2, wrist[1] + 2], fill=COLOR_OUTLINE)
        for da in (-0.42, 0.0, 0.42):
            tip_x = wrist[0] + int(round(math.cos(angle_rad + da) * length))
            tip_y = wrist[1] + int(round(math.sin(angle_rad + da) * length))
            draw.line([wrist, (tip_x, tip_y)], fill=COLOR_OUTLINE, width=2)

    def draw_arm_to(shoulder: Tuple[int, int], wrist: Tuple[int, int], bend_x: int, bend_y: int, hand_ang: Optional[float] = None):
        elbow = _compute_elbow(shoulder, wrist, bend_x, bend_y)
        draw_thick_limb(shoulder, elbow, width=4)
        draw_thick_limb(elbow, wrist, width=4)
        ang = math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0]) if hand_ang is None else hand_ang
        draw_3finger_hand(wrist, ang)

    # 左臂前景绘制
    if arm_l_pose != "down":
        if arm_l_target is not None:
            draw_arm_to(shoulder_l, arm_l_target, bend_x=-10, bend_y=12)
        elif arm_l_pose == "hold_cutter":
            draw_arm_to(shoulder_l, (CUTTER_BASE_POS[0] + 6, CUTTER_BASE_POS[1] + 44), bend_x=-10, bend_y=14, hand_ang=0.1)
        elif arm_l_pose == "hold_gem":
            draw_arm_to(shoulder_l, (GEM_CENTER_X - 18, 120), bend_x=-12, bend_y=12, hand_ang=-0.1)
        elif arm_l_pose == "press_lever":
            draw_arm_to(shoulder_l, (CUTTER_BASE_POS[0] + 8, CUTTER_BASE_POS[1] + 36), bend_x=-10, bend_y=12, hand_ang=0.25)
        elif arm_l_pose == "reach_table":
            draw_arm_to(shoulder_l, (shoulder_l[0] + 18, 134), bend_x=-12, bend_y=10, hand_ang=0.4)

    # 右臂前景绘制（完整覆盖所有姿态含 press_lever）
    if arm_r_pose != "down":
        if arm_r_target is not None:
            draw_arm_to(shoulder_r, arm_r_target, bend_x=10, bend_y=12)
        elif arm_r_pose == "hold_cutter":
            draw_arm_to(shoulder_r, (CUTTER_BASE_POS[0] + 66, CUTTER_BASE_POS[1] + 44), bend_x=10, bend_y=14, hand_ang=3.0)
        elif arm_r_pose == "hold_gem":
            draw_arm_to(shoulder_r, (GEM_CENTER_X + 18, 120), bend_x=10, bend_y=12, hand_ang=3.24)
        elif arm_r_pose == "press_lever":
            draw_arm_to(shoulder_r, (CUTTER_BASE_POS[0] + 54, CUTTER_BASE_POS[1] + 24), bend_x=12, bend_y=10, hand_ang=2.6)
        elif arm_r_pose == "reach_table":
            draw_arm_to(shoulder_r, (shoulder_r[0] + 16, 134), bend_x=10, bend_y=10, hand_ang=2.5)

    return {
        "legs": legs_layer,
        "body": body_layer,
        "arms_fg": arms_fg,
    }


def compose_frame(
    layers: dict,
    table_shift_y: int = 0,
    cutter_pos: Optional[Tuple[int, int]] = None,
    stone_img: Optional[Image.Image] = None,
    stone_pos: Optional[Tuple[int, int]] = None,
    stone_before_cutter: bool = True,
) -> Image.Image:
    """
    物理正确的 6 层 Z-Order 合成：
    1. 背景矮凳 (stool)
    2. 人物双腿层 (legs)
    3. 人物躯干与头部层 (body)
    4. 木桌 + 桌布 + 左侧立牌 (table + runner + sign)
    5. 桌面道具：切石机与原石/展示玉石
    6. 前景手臂与三指手层 (arms_fg，真实扶握切石机与托举玉石)
    """
    frame = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    # 1. 矮凳
    frame.alpha_composite(img_stool_2x, STOOL_POS)
    # 2-3. 人物腿与躯干（处于桌子后方）
    frame.alpha_composite(layers["legs"])
    frame.alpha_composite(layers["body"])
    # 4. 桌子、桌布与立牌
    t_pos = (TABLE_POS[0], TABLE_POS[1] + table_shift_y)
    frame.alpha_composite(img_table_wood_2x, t_pos)
    frame.alpha_composite(img_table_runner_2x, t_pos)
    frame.alpha_composite(img_sign, SIGN_POS)
    # 5. 桌面道具
    if stone_before_cutter:
        if stone_img is not None and stone_pos is not None:
            frame.alpha_composite(stone_img, stone_pos)
        if cutter_pos is not None:
            frame.alpha_composite(img_cutter_2x, cutter_pos)
    else:
        if cutter_pos is not None:
            frame.alpha_composite(img_cutter_2x, cutter_pos)
        if stone_img is not None and stone_pos is not None:
            frame.alpha_composite(stone_img, stone_pos)
    # 6. 前景手臂与手掌（叠在桌子与道具前）
    frame.alpha_composite(layers["arms_fg"])
    return frame


def build_stone_cutting_v3_base() -> List[Image.Image]:
    """生成 Base 56 帧动画"""
    out_dir = ANIM_DIR / "stone_cutting_v3_base"
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    raw_stone = Image.open(GEMS_DIR / "rough_stones/raw_round_egg.png").convert("RGBA")
    raw_stone_2x = raw_stone.resize((int(round(raw_stone.width * 1.35)), int(round(raw_stone.height * 1.35))), Image.Resampling.NEAREST)
    dust_fx = Image.open(EFFECTS_DIR / "fx_stone_dust.png").convert("RGBA")
    sparkle_fx = Image.open(EFFECTS_DIR / "fx_green_sparkle.png").convert("RGBA")

    slot_x = CUTTER_BASE_POS[0] + 10
    slot_y = CUTTER_BASE_POS[1] + 16

    frame_list: List[Image.Image] = []

    for f_idx in range(1, 57):
        # 阶段 1：F01-F08 准备阶段（双手抱出切石机）
        if 1 <= f_idx <= 8:
            t = (f_idx - 1) / 7.0
            crouch = int(round(math.sin(t * math.pi) * 3))
            cur_cut_x = int(round(310 - t * (310 - CUTTER_BASE_POS[0])))
            cur_cut_y = int(round(72 + math.sin(t * math.pi) * 5 + t * (CUTTER_BASE_POS[1] - 72)))
            layers = render_character_layers(
                expr_id="neutral_closed",
                crouch_y=crouch,
                arm_l_pose="hold_cutter",
                arm_r_pose="hold_cutter",
                arm_l_target=(cur_cut_x + 8, cur_cut_y + 44),
                arm_r_target=(cur_cut_x + 68, cur_cut_y + 44),
            )
            frame_img = compose_frame(layers, table_shift_y=0, cutter_pos=(cur_cut_x, cur_cut_y))

        # 阶段 2：F09-F16 放置阶段（落桌受力震动，F11-F12 talking 新深嘴腔）
        elif 9 <= f_idx <= 16:
            rel = f_idx - 9
            shake_y = 2 if rel in (1, 2) else (1 if rel in (3, 4) else 0)
            cpos = (CUTTER_BASE_POS[0], CUTTER_BASE_POS[1] + shake_y)
            layers = render_character_layers(
                expr_id="talking" if rel in (2, 3) else "neutral_closed",
                crouch_y=shake_y,
                arm_l_pose="hold_cutter",
                arm_r_pose="hold_cutter",
                arm_l_target=(cpos[0] + 10, cpos[1] + 44),
                arm_r_target=(cpos[0] + 64, cpos[1] + 44),
            )
            frame_img = compose_frame(layers, table_shift_y=shake_y, cutter_pos=cpos)

        # 阶段 3：F17-F24 准备石头（左手拿取原石推入夹具，右手扶拉杆，F18-F19 confused）
        elif 17 <= f_idx <= 24:
            rel = f_idx - 17
            t = rel / 7.0
            stone_x = int(round(206 + t * (slot_x - 206)))
            stone_y = int(round(126 + t * (slot_y - 126)))
            layers = render_character_layers(
                expr_id="confused" if rel in (1, 2) else "neutral_closed",
                crouch_y=1,
                arm_l_pose="hold_gem",
                arm_r_pose="press_lever",
                arm_l_target=(stone_x + 8, stone_y + raw_stone_2x.height // 2),
                arm_r_target=(CUTTER_BASE_POS[0] + 56, CUTTER_BASE_POS[1] + 24),
            )
            frame_img = compose_frame(
                layers,
                table_shift_y=0,
                cutter_pos=CUTTER_BASE_POS,
                stone_img=raw_stone_2x,
                stone_pos=(stone_x, stone_y),
                stone_before_cutter=False,
            )

        # 阶段 4：F25-F32 启动切割（全程 focus_smile 闭嘴专注微笑 + 高频微震）
        elif 25 <= f_idx <= 32:
            rel = f_idx - 25
            cutter_jitter = 1 if rel % 2 == 1 else -1
            cpos = (CUTTER_BASE_POS[0] + cutter_jitter, CUTTER_BASE_POS[1])
            layers = render_character_layers(
                expr_id="focus_smile",
                crouch_y=1,
                arm_l_pose="hold_gem",
                arm_r_pose="press_lever",
                arm_l_target=(slot_x + 4, slot_y + raw_stone_2x.height // 2),
                arm_r_target=(cpos[0] + 54, cpos[1] + 26 + (1 if rel >= 4 else 0)),
            )
            frame_img = compose_frame(
                layers,
                table_shift_y=0,
                cutter_pos=cpos,
                stone_img=raw_stone_2x,
                stone_pos=(slot_x, slot_y),
                stone_before_cutter=True,
            )
            if rel >= 4:
                frame_img.alpha_composite(dust_fx, (cpos[0] + 22, cpos[1] + 18))

        # 阶段 5：F33-F44 持续切割（focus_smile 闭嘴专注微笑 + 碎屑火花飞溅 + 呼吸施力）
        elif 33 <= f_idx <= 44:
            rel = f_idx - 33
            jitter_x = 1 if rel % 2 == 1 else -1
            jitter_y = 1 if (rel // 2) % 2 == 1 else 0
            crouch = 2 if rel % 3 == 0 else 1
            cpos = (CUTTER_BASE_POS[0] + jitter_x, CUTTER_BASE_POS[1] + jitter_y)
            layers = render_character_layers(
                expr_id="focus_smile",
                crouch_y=crouch,
                arm_l_pose="hold_gem",
                arm_r_pose="press_lever",
                arm_l_target=(slot_x + 4, slot_y + raw_stone_2x.height // 2 + jitter_y),
                arm_r_target=(cpos[0] + 54, cpos[1] + 30),
            )
            frame_img = compose_frame(
                layers,
                table_shift_y=jitter_y,
                cutter_pos=cpos,
                stone_img=raw_stone_2x,
                stone_pos=(slot_x, slot_y + jitter_y),
                stone_before_cutter=True,
            )
            dust_scaled = dust_fx.resize(
                (int(dust_fx.width * (1.2 + 0.1 * (rel % 3))), int(dust_fx.height * 1.2)),
                Image.Resampling.NEAREST,
            )
            frame_img.alpha_composite(dust_scaled, (cpos[0] + 16 + (rel * 2) % 7, cpos[1] + 10 + (rel % 4)))
            if rel % 2 == 0:
                frame_img.alpha_composite(sparkle_fx, (cpos[0] + 30 - (rel * 3) % 10, cpos[1] + 14 - (rel % 3) * 2))
            dr = ImageDraw.Draw(frame_img)
            for d_pt in [(cpos[0] + 6, 144), (cpos[0] + 12, 146), (cpos[0] + 44, 145), (cpos[0] + 52, 147)]:
                dr.rectangle([d_pt[0], d_pt[1], d_pt[0] + 2, d_pt[1] + 2], fill=(100, 116, 139, 255))

        # 阶段 6：F45-F50 停机观察（抬杆、粉尘沉降、smug/talking 新深嘴腔）
        elif 45 <= f_idx <= 50:
            rel = f_idx - 45
            layers = render_character_layers(
                expr_id="talking" if rel in (2, 3) else "smug",
                crouch_y=0,
                arm_l_pose="reach_table",
                arm_r_pose="press_lever",
                arm_l_target=(slot_x - 2, slot_y + 20),
                arm_r_target=(CUTTER_BASE_POS[0] + 58, CUTTER_BASE_POS[1] + 20),
            )
            frame_img = compose_frame(
                layers,
                table_shift_y=0,
                cutter_pos=CUTTER_BASE_POS,
                stone_img=raw_stone_2x,
                stone_pos=(slot_x, slot_y),
                stone_before_cutter=True,
            )
            if rel <= 2:
                frame_img.alpha_composite(dust_fx, (CUTTER_BASE_POS[0] + 24, CUTTER_BASE_POS[1] + 20))

        # 阶段 7：F51-F56 取石准备（双手平稳捧玉石至胸前展示起点，无缝衔接 Showcase F001）
        else:
            rel = f_idx - 51
            t = rel / 5.0
            start_cx = slot_x + raw_stone_2x.width // 2
            start_cy = slot_y + raw_stone_2x.height // 2
            end_cx = GEM_CENTER_X
            end_cy = 126
            cur_cx = int(round(start_cx + t * (end_cx - start_cx)))
            cur_cy = int(round(start_cy + t * (end_cy - start_cy)))
            st_x = cur_cx - raw_stone_2x.width // 2
            st_y = cur_cy - raw_stone_2x.height // 2
            half_w = max(12, raw_stone_2x.width // 2 - 2)
            layers = render_character_layers(
                expr_id="smug" if rel >= 3 else "neutral_closed",
                crouch_y=0,
                arm_l_pose="hold_gem",
                arm_r_pose="hold_gem",
                arm_l_target=(cur_cx - half_w, cur_cy + 4),
                arm_r_target=(cur_cx + half_w, cur_cy + 4),
            )
            frame_img = compose_frame(
                layers,
                table_shift_y=0,
                cutter_pos=CUTTER_BASE_POS,
                stone_img=raw_stone_2x,
                stone_pos=(st_x, st_y),
                stone_before_cutter=False,
            )

        frame_out = _enforce_hard_alpha(frame_img)
        frame_out.save(frames_dir / f"F{f_idx:03d}.png")
        frame_list.append(frame_out)

    manifest_data = {
        "schema_version": "1.0",
        "id": "stone_cutting_v3_base",
        "display_name": "切石 V3 主动作",
        "description": "56 帧加长重绘版切石主线：抱出切石机、放置抗震、准备原石、专注切石、碎屑飞溅沉降与取石准备。结尾由 Godot 抽样分支接入。",
        "playback_mode": "one_shot",
        "base_fps": 8,
        "priority": 11,
        "interruptible": False,
        "on_complete": "stone_cutting_v3_return",
        "canvas_size": [CANVAS_W, CANVAS_H],
        "logical_size": [CANVAS_W, CANVAS_H],
        "anchor": "bottom_center",
        "trigger": {
            "type": "manual",
            "hotkey": "b",
            "ui_visible": True,
            "order": 16,
        },
        "result_meta": {
            "branch_mode": "godot_sampler_v3",
            "showcase_variants": [f"stone_cutting_v3_showcase_{b['id']}" for b in SHOWCASE_DEFS],
            "default_followup": "stone_cutting_v3_return",
        },
        "frames": [
            {"file": f"frames/F{i:03d}.png", "duration_ms": 150} for i in range(1, 57)
        ],
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest_data, ensure_ascii=False, indent=2), encoding="utf-8")

    frame_list[0].save(
        out_dir / "preview.gif",
        save_all=True,
        append_images=frame_list[1:],
        duration=150,
        loop=0,
    )
    print(f"Base 56 frames generated in {out_dir}")
    return frame_list


def build_stone_cutting_v3_showcase(branch_def: dict) -> List[Image.Image]:
    """为指定分支生成 12 帧 Showcase 动画"""
    branch_id = branch_def["id"]
    out_dir = ANIM_DIR / f"stone_cutting_v3_showcase_{branch_id}"
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    gem_raw = Image.open(branch_def["gem_file"]).convert("RGBA")
    gem_2x = gem_raw.resize((gem_raw.width * 2, gem_raw.height * 2), Image.Resampling.NEAREST)
    half_w = max(12, gem_2x.width // 2 - 2)

    bub_raw = Image.open(branch_def["bubble_file"]).convert("RGBA")
    sparkle_fx = Image.open(EFFECTS_DIR / "fx_green_sparkle.png").convert("RGBA")
    dark_cloud_fx = Image.open(EFFECTS_DIR / "fx_dark_cloud.png").convert("RGBA")
    sweat_drop_fx = Image.open(EFFECTS_DIR / "fx_sweat_drop.png").convert("RGBA")

    frame_list: List[Image.Image] = []

    for f_idx in range(1, 13):
        # F01-F03: 举起与角度调整（自 Base F056 平滑衔接，双手托举玉石至胸前黄金高度 cy=114）
        if 1 <= f_idx <= 3:
            t = (f_idx - 1) / 2.0
            gem_cy = int(round(126 - t * 12))
            gem_pos = (GEM_CENTER_X - gem_2x.width // 2, gem_cy - gem_2x.height // 2)
            layers = render_character_layers(
                expr_id="neutral_closed" if f_idx == 1 else branch_def["expression"],
                crouch_y=0,
                arm_l_pose="hold_gem",
                arm_r_pose="hold_gem",
                arm_l_target=(GEM_CENTER_X - half_w, gem_cy + 4),
                arm_r_target=(GEM_CENTER_X + half_w, gem_cy + 4),
            )
            frame_img = compose_frame(
                layers,
                table_shift_y=0,
                cutter_pos=CUTTER_BASE_POS,
                stone_img=gem_2x,
                stone_pos=gem_pos,
                stone_before_cutter=False,
            )

        # F04-F08: 黄金展示停留（新深嘴腔专属表情 + 气泡防遮挡 + 特效）
        elif 4 <= f_idx <= 8:
            gem_cy = 114
            gem_pos = (GEM_CENTER_X - gem_2x.width // 2, gem_cy - gem_2x.height // 2)
            layers = render_character_layers(
                expr_id=branch_def["expression"],
                crouch_y=0,
                arm_l_pose="hold_gem",
                arm_r_pose="hold_gem",
                arm_l_target=(GEM_CENTER_X - half_w, gem_cy + 4),
                arm_r_target=(GEM_CENTER_X + half_w, gem_cy + 4),
            )
            frame_img = compose_frame(
                layers,
                table_shift_y=0,
                cutter_pos=CUTTER_BASE_POS,
                stone_img=gem_2x,
                stone_pos=gem_pos,
                stone_before_cutter=False,
            )
            # 对话气泡置于右上方开阔区，绝不遮挡惊叹号/声波
            frame_img.alpha_composite(bub_raw, BUBBLE_POS)

            # 专属特效（置于玉石左上外侧，避免落入张嘴嘴腔）
            if branch_def["sparkle_type"] == "jade_sparkle":
                frame_img.alpha_composite(sparkle_fx, (gem_pos[0] - 8, gem_pos[1] - 8))
            elif branch_def["sparkle_type"] == "gold_sparkle":
                dr = ImageDraw.Draw(frame_img)
                cx, cy = gem_pos[0] - 4, gem_pos[1] - 4
                dr.line([(cx - 5, cy), (cx + 5, cy)], fill=COLOR_GOLD, width=2)
                dr.line([(cx, cy - 5), (cx, cy + 5)], fill=COLOR_GOLD, width=2)
            elif branch_def["sparkle_type"] == "dark_cloud":
                frame_img.alpha_composite(dark_cloud_fx, (FLORK_BASE_X - 24, 14))
                frame_img.alpha_composite(sweat_drop_fx, (FLORK_BASE_X - 50, 48))
            elif branch_def["sparkle_type"] == "sweat_drop":
                frame_img.alpha_composite(sweat_drop_fx, (FLORK_BASE_X - 50, 48))

        # F09-F12: 平滑收敛放回台面并松手，准备衔接 Return F001
        else:
            rel = f_idx - 9
            t = rel / 3.0
            gem_cy = int(round(114 + t * (138 - 114)))
            gem_cx = int(round(GEM_CENTER_X - t * 24))
            gem_pos = (gem_cx - gem_2x.width // 2, gem_cy - gem_2x.height // 2)
            if rel < 2:
                layers = render_character_layers(
                    expr_id="neutral_closed",
                    crouch_y=0,
                    arm_l_pose="hold_gem",
                    arm_r_pose="hold_gem",
                    arm_l_target=(gem_cx - half_w, gem_cy + 4),
                    arm_r_target=(gem_cx + half_w, gem_cy + 4),
                )
            else:
                layers = render_character_layers(
                    expr_id="neutral_closed",
                    crouch_y=0,
                    arm_l_pose="down",
                    arm_r_pose="down",
                )
            frame_img = compose_frame(
                layers,
                table_shift_y=0,
                cutter_pos=CUTTER_BASE_POS,
                stone_img=gem_2x,
                stone_pos=gem_pos,
                stone_before_cutter=False,
            )

        frame_out = _enforce_hard_alpha(frame_img)
        frame_out.save(frames_dir / f"F{f_idx:03d}.png")
        frame_list.append(frame_out)

    manifest_data = {
        "schema_version": "1.0",
        "id": f"stone_cutting_v3_showcase_{branch_id}",
        "display_name": f"切石展示·{branch_def['name']}",
        "description": f"V3 独立展示分支：{branch_def['name']}，品级 {branch_def['tier']}，材质 {branch_def['material']}，切口 {branch_def['cut_type']}。12 帧专属表情与演出，结尾收敛接共享归位。",
        "playback_mode": "one_shot",
        "base_fps": 8,
        "priority": 12,
        "interruptible": False,
        "on_complete": "stone_cutting_v3_return",
        "canvas_size": [CANVAS_W, CANVAS_H],
        "logical_size": [CANVAS_W, CANVAS_H],
        "anchor": "bottom_center",
        "trigger": {
            "type": "none",
            "ui_visible": False,
        },
        "result_meta": {
            "result_id": branch_id,
            "display_name": branch_def["name"],
            "result_tier": branch_def["tier"],
            "material_type": branch_def["material"],
            "cut_type": branch_def["cut_type"],
            "suggested_weight": branch_def["weight"],
            "followup_animation": "stone_cutting_v3_return",
            "optional_bubble": branch_def["bubble_file"].name,
        },
        "frames": [
            {"file": f"frames/F{i:03d}.png", "duration_ms": 250 if (4 <= i <= 8) else 180} for i in range(1, 13)
        ],
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest_data, ensure_ascii=False, indent=2), encoding="utf-8")

    frame_list[0].save(
        out_dir / "preview.gif",
        save_all=True,
        append_images=frame_list[1:],
        duration=200,
        loop=0,
    )
    print(f"Showcase branch {branch_id} (12 frames) generated in {out_dir}")
    return frame_list


def build_stone_cutting_v3_return() -> List[Image.Image]:
    """生成 Return 12 帧共享归位动画"""
    out_dir = ANIM_DIR / "stone_cutting_v3_return"
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    frame_list: List[Image.Image] = []

    for f_idx in range(1, 13):
        # F01-F04: 双手重拾切石机，屈膝受力
        if 1 <= f_idx <= 4:
            t = (f_idx - 1) / 3.0
            crouch = int(round(t * 3))
            layers = render_character_layers(
                expr_id="neutral_closed",
                crouch_y=crouch,
                arm_l_pose="hold_cutter",
                arm_r_pose="hold_cutter",
                arm_l_target=(CUTTER_BASE_POS[0] + 8, CUTTER_BASE_POS[1] + 44),
                arm_r_target=(CUTTER_BASE_POS[0] + 68, CUTTER_BASE_POS[1] + 44),
            )
            frame_img = compose_frame(layers, table_shift_y=0, cutter_pos=CUTTER_BASE_POS)

        # F05-F08: 搬起切石机向右侧后方移回收起，双手全程紧跟机器两侧
        elif 5 <= f_idx <= 8:
            rel = f_idx - 5
            t = rel / 3.0
            cur_cut_x = int(round(CUTTER_BASE_POS[0] + t * (310 - CUTTER_BASE_POS[0])))
            cur_cut_y = int(round(CUTTER_BASE_POS[1] - math.sin(t * math.pi) * 5 - t * 14))
            layers = render_character_layers(
                expr_id="neutral_closed",
                crouch_y=2 - rel // 2,
                arm_l_pose="hold_cutter",
                arm_r_pose="hold_cutter",
                arm_l_target=(cur_cut_x + 8, cur_cut_y + 44),
                arm_r_target=(cur_cut_x + 68, cur_cut_y + 44),
            )
            frame_img = compose_frame(layers, table_shift_y=0, cutter_pos=(cur_cut_x, cur_cut_y))

        # F09-F12: 切石机入库，双手垂下，站直平滑接回 idle F001
        else:
            layers = render_character_layers(
                expr_id="neutral_closed",
                crouch_y=0,
                arm_l_pose="down",
                arm_r_pose="down",
            )
            frame_img = compose_frame(layers, table_shift_y=0, cutter_pos=None)

        frame_out = _enforce_hard_alpha(frame_img)
        frame_out.save(frames_dir / f"F{f_idx:03d}.png")
        frame_list.append(frame_out)

    manifest_data = {
        "schema_version": "1.0",
        "id": "stone_cutting_v3_return",
        "display_name": "切石归位 V3",
        "description": "V3 共享归位动画：12 帧平缓整理收起切石机，恢复自然站立，完全平滑接回 idle。",
        "playback_mode": "one_shot",
        "base_fps": 8,
        "priority": 13,
        "interruptible": False,
        "on_complete": "idle",
        "canvas_size": [CANVAS_W, CANVAS_H],
        "logical_size": [CANVAS_W, CANVAS_H],
        "anchor": "bottom_center",
        "trigger": {
            "type": "none",
            "ui_visible": False,
        },
        "frames": [
            {"file": f"frames/F{i:03d}.png", "duration_ms": 180} for i in range(1, 13)
        ],
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest_data, ensure_ascii=False, indent=2), encoding="utf-8")

    frame_list[0].save(
        out_dir / "preview.gif",
        save_all=True,
        append_images=frame_list[1:],
        duration=180,
        loop=0,
    )
    print(f"Return 12 frames generated in {out_dir}")
    return frame_list


def generate_storyboards_and_overview(base_frames, showcase_results, return_frames):
    """生成 V3 故事板与 10 分支总览图"""
    v3_docs = ROOT / "docs/screenshots/v3"
    v3_docs.mkdir(parents=True, exist_ok=True)

    font_path = r"C:\Windows\Fonts\msyh.ttc"
    try:
        font_title = ImageFont.truetype(font_path, 16)
        font_sub = ImageFont.truetype(font_path, 11)
    except Exception:
        font_title = font_sub = ImageFont.load_default()

    # 1. Base 56 帧故事板 (8 列 x 7 行)
    sb_cols = 8
    sb_rows = 7
    thumb_w, thumb_h = 120, 70
    sb_w = 24 * 2 + sb_cols * thumb_w + (sb_cols - 1) * 8
    sb_h = 60 + sb_rows * (thumb_h + 18) + 24
    sb_img = Image.new("RGBA", (sb_w, sb_h), (248, 250, 252, 255))
    dr_sb = ImageDraw.Draw(sb_img)
    dr_sb.rectangle([0, 0, sb_w, 46], fill=(24, 24, 27, 255))
    dr_sb.text((24, 12), "STONE CUTTING V3 BASE — 56 帧全量故事板 (深嘴腔 & Z-Order 收尾版)", fill=(255, 255, 255, 255), font=font_title)

    for i, f in enumerate(base_frames):
        r = i // sb_cols
        c = i % sb_cols
        x = 24 + c * (thumb_w + 8)
        y = 56 + r * (thumb_h + 18)
        th = f.resize((thumb_w, thumb_h), Image.Resampling.NEAREST)
        sb_img.alpha_composite(th, (x, y))
        dr_sb.text((x + 2, y + thumb_h + 2), f"F{i + 1:02d}", fill=(100, 116, 139, 255), font=font_sub)

    sb_path = v3_docs / "stone_cutting_v3_storyboard.png"
    sb_img.save(sb_path)
    sb_img.save(ROOT / "docs/STONE_CUTTING_V3_STORYBOARD.png")
    print(f"Saved Base Storyboard to {sb_path}")

    # 2. 10 个 Showcase 分支总览图 (10 行 x 4 选样关键帧)
    ov_w = 980
    ov_row_h = 80
    ov_h = 60 + 10 * ov_row_h + 30
    ov_img = Image.new("RGBA", (ov_w, ov_h), (255, 255, 255, 255))
    dr_ov = ImageDraw.Draw(ov_img)
    dr_ov.rectangle([0, 0, ov_w, 46], fill=(24, 24, 27, 255))
    dr_ov.text((24, 12), "STONE CUTTING V3 — 10 大展示分支全览 (深嘴腔 & Z-Order 收尾版)", fill=(255, 255, 255, 255), font=font_title)

    for s_idx, (b_def, frames) in enumerate(showcase_results):
        ry = 56 + s_idx * ov_row_h
        bg_col = (255, 255, 255, 255) if s_idx % 2 == 0 else (248, 250, 252, 255)
        dr_ov.rectangle([20, ry, ov_w - 20, ry + ov_row_h], fill=bg_col, outline=(226, 232, 240, 255))
        dr_ov.text((32, ry + 16), f"{s_idx + 1:02d}. {b_def['name']}", fill=(24, 24, 27, 255), font=font_title)
        dr_ov.text((32, ry + 42), f"ID: {b_def['id']} | 表情: {b_def['expression']} | 权重: {b_def['weight']:.1f}%", fill=(100, 116, 139, 255), font=font_sub)

        for k_i, k_fidx in enumerate([1, 5, 7, 10]):
            kx = 360 + k_i * (96 + 12)
            ky = ry + 8
            k_th = frames[k_fidx].resize((96, 56), Image.Resampling.NEAREST)
            ov_img.alpha_composite(k_th, (kx, ky))
            dr_ov.text((kx + 2, ky + 58), f"F{k_fidx + 1:02d}", fill=(148, 163, 184, 255), font=font_sub)

    ov_path = v3_docs / "stone_cutting_v3_branch_overview.png"
    ov_img.save(ov_path)
    ov_img.save(ROOT / "docs/STONE_CUTTING_V3_BRANCH_OVERVIEW.png")
    print(f"Saved Showcase Overview to {ov_path}")

    # 3. 完整 80 帧演示 GIF (Base 56 + Showcase 12 [帝王绿] + Return 12 = 80 帧)
    demo_80_frames = base_frames + showcase_results[0][1] + return_frames
    demo_gif_path = v3_docs / "stone_cutting_v3_preview.gif"
    demo_80_frames[0].save(
        demo_gif_path,
        save_all=True,
        append_images=demo_80_frames[1:],
        duration=160,
        loop=0,
    )
    demo_80_frames[0].save(
        ROOT / "docs/STONE_CUTTING_V3_PREVIEW.gif",
        save_all=True,
        append_images=demo_80_frames[1:],
        duration=160,
        loop=0,
    )
    print(f"Saved 80-frame Preview GIF to {demo_gif_path} (Frames: {len(demo_80_frames)})")


def main():
    parser = argparse.ArgumentParser(description="Build Stone Cutting V3 animation assets selectively or as a V3 set.")
    parser.add_argument(
        "--targets",
        default="base,showcase,return,docs",
        help="Comma-separated targets: base, showcase, return, docs, or specific showcase branch ids",
    )
    args = parser.parse_args()
    targets = {t.strip() for t in args.targets.split(",") if t.strip()}

    print(f"=== Building Stone Cutting V3 Assets (targets={sorted(targets)}) ===")
    base_frames = None
    showcase_results = []
    return_frames = None

    if "base" in targets:
        base_frames = build_stone_cutting_v3_base()

    for b_def in SHOWCASE_DEFS:
        if "showcase" in targets or b_def["id"] in targets:
            frames = build_stone_cutting_v3_showcase(b_def)
            showcase_results.append((b_def, frames))

    if "return" in targets:
        return_frames = build_stone_cutting_v3_return()

    if "docs" in targets:
        # 若未全选则从磁盘读取已有 V3 帧以便生成最新总览图
        if base_frames is None:
            base_frames = [Image.open(ANIM_DIR / f"stone_cutting_v3_base/frames/F{i:03d}.png").convert("RGBA") for i in range(1, 57)]
        if len(showcase_results) != len(SHOWCASE_DEFS):
            showcase_results = []
            for b_def in SHOWCASE_DEFS:
                frs = [Image.open(ANIM_DIR / f"stone_cutting_v3_showcase_{b_def['id']}/frames/F{i:03d}.png").convert("RGBA") for i in range(1, 13)]
                showcase_results.append((b_def, frs))
        if return_frames is None:
            return_frames = [Image.open(ANIM_DIR / f"stone_cutting_v3_return/frames/F{i:03d}.png").convert("RGBA") for i in range(1, 13)]
        generate_storyboards_and_overview(base_frames, showcase_results, return_frames)

    print("=== Stone Cutting V3 Build Completed Successfully! ===")


if __name__ == "__main__":
    main()
