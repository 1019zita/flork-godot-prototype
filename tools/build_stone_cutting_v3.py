"""
tools/build_stone_cutting_v3.py
全量生成 Flork Stone Cutting V3 动作组全套资产（总计 188 帧独立 PNG）：
- stone_cutting_v3_base (56 帧)
- 10 个 stone_cutting_v3_showcase_<result_id> (各 12 帧，共 120 帧)
- stone_cutting_v3_return (12 帧)
- 各自独立的 manifest.json 与 preview.gif
- 完整的静态故事板与总览图
"""

import json
import math
import os
import pathlib
import random
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# 导入 Phase 1 建立的标准表情库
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
    COLOR_JADE
)

ROOT = pathlib.Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")
ANIM_DIR = ROOT / "assets/animations"
SCENE_DIR = ROOT / "assets/scene"
PROPS_DIR = ROOT / "assets/props"
GEMS_DIR = ROOT / "assets/gems"
SIGNS_DIR = ROOT / "assets/signs"
BUBBLES_DIR = ROOT / "assets/dialogue_bubbles"
EFFECTS_DIR = ROOT / "assets/effects"

CANVAS_W = 480
CANVAS_H = 280

# 场景基准位置 (480x280)
TABLE_POS = (152, 88)      # scene_table_wood 2x 缩放放置位置 (256x144)
CUTTER_BASE_POS = (235, 75) # 切石机 2x 放置位置 (76x68)
SIGN_POS = (34, 174)        # 浏览立牌 1x (84x56)
STOOL_POS = (382, 142)      # 小木凳 2x (68x72)
FLORK_BASE_X = 226          # 人物中心 x
FLORK_FEET_Y = 212          # 人物双脚接触地平面 y
TORSO_CLIP_Y = 162          # 桌子台面遮挡下身 y

# 读取静态道具素材并缓存
img_table_wood = Image.open(SCENE_DIR / "scene_table_wood.png").convert("RGBA")
img_table_runner = Image.open(SCENE_DIR / "scene_table_cloth_runner.png").convert("RGBA")
img_cutter = Image.open(PROPS_DIR / "prop_stone_cutter.png").convert("RGBA")
img_sign = Image.open(SIGNS_DIR / "sign_browse_freely.png").convert("RGBA")
img_stool = Image.open(PROPS_DIR / "prop_small_stool.png").convert("RGBA")

# 缩放至 2x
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

def render_character_body(expr_id: str = "neutral_closed", 
                           pos_x: int = FLORK_BASE_X, 
                           pos_y: int = FLORK_FEET_Y, 
                           scale: float = 1.42, 
                           crouch_y: int = 0,
                           arm_l_pose: str = "down", 
                           arm_r_pose: str = "down",
                           custom_hand_gem: Image.Image = None) -> Image.Image:
    """
    生成单张 480x280 上处于指定姿态与表情的角色层。
    身体严格采用 C-SVG 锁定 3px 轮廓，下身在桌面遮挡线处整洁裁切。
    """
    char_canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    char_160 = render_flork_expression(expr_id)

    # 缩放至目标尺寸 (160 * 1.42 ≈ 227x227)
    target_w = int(160 * scale)
    target_h = int(160 * scale)
    char_scaled = char_160.resize((target_w, target_h), Image.Resampling.NEAREST)

    # 计算放置坐标：脚底固定在 pos_y + crouch_y
    # 在 160 原图中，脚底在 y=144，所以缩放后的脚底在 144 * scale
    offset_x = pos_x - target_w // 2
    offset_y = (pos_y + crouch_y) - int(144 * scale)

    # 贴到透明画布
    char_canvas.alpha_composite(char_scaled, (offset_x, offset_y))

    # 动态手臂绘制与修饰
    draw = ImageDraw.Draw(char_canvas)

    # 肩关节大致位置 (基于 scale 换算)
    shoulder_l = (offset_x + int(52 * scale), offset_y + int(60 * scale))
    shoulder_r = (offset_x + int(112 * scale), offset_y + int(60 * scale))

    # 绘制手臂逻辑（根据不同姿态覆盖或扩展默认手臂）
    def draw_thick_limb(p1, p2, width=4):
        draw.line([p1, p2], fill=COLOR_OUTLINE, width=width)
        # 关节圆头
        draw.ellipse([p1[0]-width//2, p1[1]-width//2, p1[0]+width//2, p1[1]+width//2], fill=COLOR_OUTLINE)
        draw.ellipse([p2[0]-width//2, p2[1]-width//2, p2[0]+width//2, p2[1]+width//2], fill=COLOR_OUTLINE)

    def draw_3finger_hand(wrist, angle_rad, length=8):
        for da in [-0.35, 0.0, 0.35]:
            tip_x = wrist[0] + int(math.cos(angle_rad + da) * length)
            tip_y = wrist[1] + int(math.sin(angle_rad + da) * length)
            draw.line([wrist, (tip_x, tip_y)], fill=COLOR_OUTLINE, width=2)

    if arm_l_pose == "hold_cutter":
        elbow = (shoulder_l[0] + 16, shoulder_l[1] + 28)
        wrist = (shoulder_l[0] + 34, shoulder_l[1] + 46)
        draw_thick_limb(shoulder_l, elbow, width=4)
        draw_thick_limb(elbow, wrist, width=4)
        draw_3finger_hand(wrist, 0.2)
    elif arm_l_pose == "hold_gem":
        elbow = (shoulder_l[0] + 18, shoulder_l[1] + 20)
        wrist = (shoulder_l[0] + 38, shoulder_l[1] + 28)
        draw_thick_limb(shoulder_l, elbow, width=4)
        draw_thick_limb(elbow, wrist, width=4)
        draw_3finger_hand(wrist, 0.0)
    elif arm_l_pose == "press_lever":
        elbow = (shoulder_l[0] + 14, shoulder_l[1] + 18)
        wrist = (shoulder_l[0] + 28, shoulder_l[1] + 32)
        draw_thick_limb(shoulder_l, elbow, width=4)
        draw_thick_limb(elbow, wrist, width=4)
        draw_3finger_hand(wrist, 0.4)

    if arm_r_pose == "hold_cutter":
        elbow = (shoulder_r[0] - 14, shoulder_r[1] + 28)
        wrist = (shoulder_r[0] - 32, shoulder_r[1] + 46)
        draw_thick_limb(shoulder_r, elbow, width=4)
        draw_thick_limb(elbow, wrist, width=4)
        draw_3finger_hand(wrist, 2.9)
    elif arm_r_pose == "hold_gem":
        elbow = (shoulder_r[0] - 16, shoulder_r[1] + 20)
        wrist = (shoulder_r[0] - 34, shoulder_r[1] + 28)
        draw_thick_limb(shoulder_r, elbow, width=4)
        draw_thick_limb(elbow, wrist, width=4)
        draw_3finger_hand(wrist, 3.14)
    elif arm_r_pose == "reach_table":
        elbow = (shoulder_r[0] - 12, shoulder_r[1] + 24)
        wrist = (shoulder_r[0] - 22, shoulder_r[1] + 44)
        draw_thick_limb(shoulder_r, elbow, width=4)
        draw_thick_limb(elbow, wrist, width=4)
        draw_3finger_hand(wrist, 2.6)

    # 裁切桌后白色穿帮：在 TORSO_CLIP_Y 以下，若身体躯干（纯白）漏在桌板下，进行合理裁剪
    arr = np.array(char_canvas)
    for y in range(TORSO_CLIP_Y, CANVAS_H):
        for x in range(160, 360):
            # 将白色填充在桌面下部分变为透明，只保留双腿双脚黑色线条
            if arr[y, x, 3] == 255 and (arr[y, x, 0] > 200 and arr[y, x, 1] > 200 and arr[y, x, 2] > 200):
                arr[y, x] = (0, 0, 0, 0)
    
    return Image.fromarray(arr)

def render_scene_base(table_shift_y: int = 0) -> Image.Image:
    """渲染稳定的基础场景（背景道具、矮凳、左侧立牌、桌子）"""
    bg = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    # 矮凳 (382, 142)
    bg.alpha_composite(img_stool_2x, STOOL_POS)
    # 木桌与桌布 (152, 88 + table_shift_y)
    t_pos = (TABLE_POS[0], TABLE_POS[1] + table_shift_y)
    bg.alpha_composite(img_table_wood_2x, t_pos)
    bg.alpha_composite(img_table_runner_2x, t_pos)
    # 浏览立牌 (34, 174)
    bg.alpha_composite(img_sign, SIGN_POS)
    return bg

def build_stone_cutting_v3_base():
    """生成 Base 56 帧动画"""
    out_dir = ANIM_DIR / "stone_cutting_v3_base"
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    raw_stone = Image.open(GEMS_DIR / "rough_stones/raw_round_egg.png").convert("RGBA")
    raw_stone_2x = raw_stone.resize((raw_stone.width * 2, raw_stone.height * 2), Image.Resampling.NEAREST)

    dust_fx = Image.open(EFFECTS_DIR / "fx_stone_dust.png").convert("RGBA")
    sparkle_fx = Image.open(EFFECTS_DIR / "fx_green_sparkle.png").convert("RGBA")

    frame_list = []

    for f_idx in range(1, 57):
        frame_img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(frame_img)

        # ----------------------------------------------------
        # 阶段 1：F01-F08 准备阶段（从身后抱出切石机）
        # ----------------------------------------------------
        if 1 <= f_idx <= 8:
            t = (f_idx - 1) / 7.0
            # 人物由站立微向右转，双手抱起切石机从右侧 (300, 60) 移动到桌面正上方 (235, 70)
            crouch = int(math.sin(t * math.pi) * 3)
            char = render_character_body(
                expr_id="neutral_closed", 
                pos_x=FLORK_BASE_X, 
                crouch_y=crouch,
                arm_l_pose="hold_cutter", 
                arm_r_pose="hold_cutter"
            )
            # 背景与桌子无震动
            scene = render_scene_base(table_shift_y=0)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)

            # 切石机平移轨迹 (从 x=300 移向 x=235)
            cur_cut_x = int(300 - t * (300 - CUTTER_BASE_POS[0]))
            cur_cut_y = int(58 + math.sin(t * math.pi) * 8 + t * (CUTTER_BASE_POS[1] - 58))
            frame_img.alpha_composite(img_cutter_2x, (cur_cut_x, cur_cut_y))

        # ----------------------------------------------------
        # 阶段 2：F09-F16 放置阶段（放置桌面、桌面受力震动）
        # ----------------------------------------------------
        elif 9 <= f_idx <= 16:
            rel = f_idx - 9
            # F09 切石机刚好触底，F10-F12 桌面发生短暂受力下沉 (1-2px) 并反弹
            shake_y = 2 if rel in [1, 2] else (1 if rel in [3, 4] else 0)
            char = render_character_body(
                expr_id="talking" if rel in [2, 3] else "neutral_closed",
                pos_x=FLORK_BASE_X,
                crouch_y=shake_y,
                arm_l_pose="press_lever",
                arm_r_pose="reach_table"
            )
            scene = render_scene_base(table_shift_y=shake_y)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)

            # 切石机稳稳落在桌面上
            frame_img.alpha_composite(img_cutter_2x, (CUTTER_BASE_POS[0], CUTTER_BASE_POS[1] + shake_y))

        # ----------------------------------------------------
        # 阶段 3：F17-F24 准备石头（拿取原石、安放夹具）
        # ----------------------------------------------------
        elif 17 <= f_idx <= 24:
            rel = f_idx - 17
            t = rel / 7.0
            char = render_character_body(
                expr_id="confused" if rel in [1, 2] else "neutral_closed",
                pos_x=FLORK_BASE_X,
                crouch_y=1,
                arm_l_pose="hold_gem",
                arm_r_pose="press_lever"
            )
            scene = render_scene_base(table_shift_y=0)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)
            frame_img.alpha_composite(img_cutter_2x, CUTTER_BASE_POS)

            # 原石自右侧被移入切石机夹具槽 (x从 330 移至 248, y从 130 移至 102)
            stone_x = int(330 - t * (330 - 248))
            stone_y = int(130 - t * (130 - 102))
            frame_img.alpha_composite(raw_stone_2x, (stone_x, stone_y))

        # ----------------------------------------------------
        # 阶段 4：F25-F32 启动切割（专注 focus_lick、启动微震）
        # ----------------------------------------------------
        elif 25 <= f_idx <= 32:
            rel = f_idx - 25
            # 电机启动微幅高频抖动 (±1px)
            cutter_jitter = 1 if rel % 2 == 1 else -1
            char = render_character_body(
                expr_id="focus_lick",
                pos_x=FLORK_BASE_X,
                crouch_y=1,
                arm_l_pose="press_lever",
                arm_r_pose="hold_cutter"
            )
            scene = render_scene_base(table_shift_y=0)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)

            # 原石已在切石槽位
            frame_img.alpha_composite(raw_stone_2x, (248, 102))
            frame_img.alpha_composite(img_cutter_2x, (CUTTER_BASE_POS[0] + cutter_jitter, CUTTER_BASE_POS[1]))

            # 初触微粉
            if rel >= 4:
                frame_img.alpha_composite(dust_fx, (260, 96))

        # ----------------------------------------------------
        # 阶段 5：F33-F44 持续切割（碎屑增多飞溅、火花与震动）
        # ----------------------------------------------------
        elif 33 <= f_idx <= 44:
            rel = f_idx - 33
            jitter_x = 1 if rel % 2 == 1 else -1
            jitter_y = 1 if (rel // 2) % 2 == 1 else 0
            # 人物呼吸施力
            crouch = 2 if rel % 3 == 0 else 1
            char = render_character_body(
                expr_id="focus_lick",
                pos_x=FLORK_BASE_X,
                crouch_y=crouch,
                arm_l_pose="press_lever",
                arm_r_pose="hold_cutter"
            )
            scene = render_scene_base(table_shift_y=jitter_y)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)

            # 原石在槽位被切入
            frame_img.alpha_composite(raw_stone_2x, (248, 102 + jitter_y))
            frame_img.alpha_composite(img_cutter_2x, (CUTTER_BASE_POS[0] + jitter_x, CUTTER_BASE_POS[1] + jitter_y))

            # 动态飞散火花与碎屑（抛物线散落）
            dust_scaled = dust_fx.resize((int(dust_fx.width * (1.2 + 0.1 * (rel % 3))), int(dust_fx.height * 1.2)), Image.Resampling.NEAREST)
            frame_img.alpha_composite(dust_scaled, (252 + (rel * 2) % 7, 88 + (rel % 4)))

            # 金绿火花点
            if rel % 2 == 0:
                frame_img.alpha_composite(sparkle_fx, (268 - (rel * 3) % 10, 92 - (rel % 3) * 2))

            # 碎屑堆积在台面 (画几粒 2px 灰绿碎屑)
            for d_pt in [(242, 122), (246, 124), (275, 123), (280, 125)]:
                draw.rectangle([d_pt[0], d_pt[1], d_pt[0]+2, d_pt[1]+2], fill=(100, 116, 139, 255))

        # ----------------------------------------------------
        # 阶段 6：F45-F50 停止与观察（抬杆、粉尘沉降、好奇期待）
        # ----------------------------------------------------
        elif 45 <= f_idx <= 50:
            rel = f_idx - 45
            char = render_character_body(
                expr_id="talking" if rel in [2, 3] else "smug",
                pos_x=FLORK_BASE_X,
                crouch_y=0,
                arm_l_pose="press_lever",
                arm_r_pose="reach_table"
            )
            scene = render_scene_base(table_shift_y=0)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)

            frame_img.alpha_composite(raw_stone_2x, (248, 102))
            frame_img.alpha_composite(img_cutter_2x, CUTTER_BASE_POS)

            # 粉尘渐渐消散
            if rel <= 2:
                frame_img.alpha_composite(dust_fx, (262, 98))

        # ----------------------------------------------------
        # 阶段 7：F51-F56 取石准备（取出玉石、胸前托举）
        # ----------------------------------------------------
        elif 51 <= f_idx <= 56:
            rel = f_idx - 51
            t = rel / 5.0
            char = render_character_body(
                expr_id="smug" if rel >= 3 else "neutral_closed",
                pos_x=FLORK_BASE_X,
                crouch_y=0,
                arm_l_pose="hold_gem",
                arm_r_pose="hold_gem"
            )
            scene = render_scene_base(table_shift_y=0)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)
            frame_img.alpha_composite(img_cutter_2x, CUTTER_BASE_POS)

            # 石头自夹具槽 (248, 102) 被双手平稳捧至胸前 (230, 94)
            st_x = int(248 - t * (248 - 230))
            st_y = int(102 - t * (102 - 94))
            frame_img.alpha_composite(raw_stone_2x, (st_x, st_y))

        # 保证硬 Alpha
        arr = np.array(frame_img)
        arr[arr[:, :, 3] < 128, 3] = 0
        arr[arr[:, :, 3] >= 128, 3] = 255
        frame_out = Image.fromarray(arr)

        f_name = f"F{f_idx:03d}.png"
        frame_path = frames_dir / f_name
        frame_out.save(frame_path)
        frame_list.append(frame_out)

    # 导出 manifest.json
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
            "order": 16
        },
        "result_meta": {
            "branch_mode": "godot_sampler_v3",
            "showcase_variants": [f"stone_cutting_v3_showcase_{b['id']}" for b in SHOWCASE_DEFS],
            "default_followup": "stone_cutting_v3_return"
        },
        "frames": [
            {"file": f"frames/F{i:03d}.png", "duration_ms": 150} for i in range(1, 57)
        ]
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest_data, ensure_ascii=False, indent=2), encoding="utf-8")

    # 导出 preview.gif
    frame_list[0].save(
        out_dir / "preview.gif",
        save_all=True,
        append_images=frame_list[1:],
        duration=150,
        loop=0
    )
    print(f"Base 56 frames generated in {out_dir}")
    return frame_list

def build_stone_cutting_v3_showcase(branch_def: dict):
    """为指定分支生成 12 帧 Showcase 动画"""
    branch_id = branch_def["id"]
    out_dir = ANIM_DIR / f"stone_cutting_v3_showcase_{branch_id}"
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    gem_raw = Image.open(branch_def["gem_file"]).convert("RGBA")
    gem_2x = gem_raw.resize((gem_raw.width * 2, gem_raw.height * 2), Image.Resampling.NEAREST)

    bub_raw = Image.open(branch_def["bubble_file"]).convert("RGBA")
    sparkle_fx = Image.open(EFFECTS_DIR / "fx_green_sparkle.png").convert("RGBA")
    dark_cloud_fx = Image.open(EFFECTS_DIR / "fx_dark_cloud.png").convert("RGBA")
    sweat_drop_fx = Image.open(EFFECTS_DIR / "fx_sweat_drop.png").convert("RGBA")

    frame_list = []

    for f_idx in range(1, 13):
        frame_img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))

        # ----------------------------------------------------
        # F01-F03: 举起与角度调整 (自 Base 衔接，双手将玉石举至黄金高度 y ≈ 88)
        # ----------------------------------------------------
        if 1 <= f_idx <= 3:
            t = (f_idx - 1) / 2.0
            gem_y = int(94 - t * 8)
            char = render_character_body(
                expr_id="neutral_closed" if f_idx == 1 else branch_def["expression"],
                pos_x=FLORK_BASE_X,
                crouch_y=0,
                arm_l_pose="hold_gem",
                arm_r_pose="hold_gem"
            )
            scene = render_scene_base(table_shift_y=0)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)
            frame_img.alpha_composite(img_cutter_2x, CUTTER_BASE_POS)

            # 玉石托举
            gem_pos = (CANVAS_W // 2 - gem_2x.width // 2, gem_y)
            frame_img.alpha_composite(gem_2x, gem_pos)

        # ----------------------------------------------------
        # F04-F08: 黄金展示停留 (专属表情、气泡与特效)
        # ----------------------------------------------------
        elif 4 <= f_idx <= 8:
            char = render_character_body(
                expr_id=branch_def["expression"],
                pos_x=FLORK_BASE_X,
                crouch_y=0,
                arm_l_pose="hold_gem",
                arm_r_pose="hold_gem"
            )
            scene = render_scene_base(table_shift_y=0)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)
            frame_img.alpha_composite(img_cutter_2x, CUTTER_BASE_POS)

            # 居中展示
            gem_pos = (CANVAS_W // 2 - gem_2x.width // 2, 86)
            frame_img.alpha_composite(gem_2x, gem_pos)

            # 对话气泡 (出现在人物头部左上方或右上方)
            bub_pos = (CANVAS_W // 2 + 50, 42)
            frame_img.alpha_composite(bub_raw, bub_pos)

            # 专属特效
            if branch_def["sparkle_type"] == "jade_sparkle":
                frame_img.alpha_composite(sparkle_fx, (gem_pos[0] + gem_2x.width - 6, gem_pos[1] - 8))
            elif branch_def["sparkle_type"] == "gold_sparkle":
                # 绘制金星
                dr = ImageDraw.Draw(frame_img)
                cx, cy = gem_pos[0] + gem_2x.width - 4, gem_pos[1] - 4
                dr.line([(cx-5, cy), (cx+5, cy)], fill=COLOR_GOLD, width=2)
                dr.line([(cx, cy-5), (cx, cy+5)], fill=COLOR_GOLD, width=2)
            elif branch_def["sparkle_type"] == "dark_cloud":
                frame_img.alpha_composite(dark_cloud_fx, (CANVAS_W // 2 - 20, 20))
                frame_img.alpha_composite(sweat_drop_fx, (CANVAS_W // 2 - 32, 50))
            elif branch_def["sparkle_type"] == "sweat_drop":
                frame_img.alpha_composite(sweat_drop_fx, (CANVAS_W // 2 - 30, 48))

        # ----------------------------------------------------
        # F09-F12: 平滑收敛与归位衔接 (气泡隐去，玉石放于台面，双手平稳下落)
        # ----------------------------------------------------
        elif 9 <= f_idx <= 12:
            rel = f_idx - 9
            t = rel / 3.0
            # 玉石降下放置在桌面托盘/切石机旁 (y从 88 降到 122)
            gem_y = int(88 + t * (122 - 88))
            char = render_character_body(
                expr_id="neutral_closed",
                pos_x=FLORK_BASE_X,
                crouch_y=0,
                arm_l_pose="down" if rel >= 2 else "hold_gem",
                arm_r_pose="down" if rel >= 2 else "hold_gem"
            )
            scene = render_scene_base(table_shift_y=0)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)
            frame_img.alpha_composite(img_cutter_2x, CUTTER_BASE_POS)

            gem_pos = (CANVAS_W // 2 - gem_2x.width // 2, gem_y)
            frame_img.alpha_composite(gem_2x, gem_pos)

        # 保证硬 Alpha
        arr = np.array(frame_img)
        arr[arr[:, :, 3] < 128, 3] = 0
        arr[arr[:, :, 3] >= 128, 3] = 255
        frame_out = Image.fromarray(arr)

        f_name = f"F{f_idx:03d}.png"
        frame_out.save(frames_dir / f_name)
        frame_list.append(frame_out)

    # 导出 manifest.json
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
            "ui_visible": False
        },
        "result_meta": {
            "result_id": branch_id,
            "display_name": branch_def["name"],
            "result_tier": branch_def["tier"],
            "material_type": branch_def["material"],
            "cut_type": branch_def["cut_type"],
            "suggested_weight": branch_def["weight"],
            "followup_animation": "stone_cutting_v3_return",
            "optional_bubble": branch_def["bubble_file"].name
        },
        "frames": [
            {"file": f"frames/F{i:03d}.png", "duration_ms": 250 if (4 <= i <= 8) else 180} for i in range(1, 13)
        ]
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest_data, ensure_ascii=False, indent=2), encoding="utf-8")

    # 导出 preview.gif
    frame_list[0].save(
        out_dir / "preview.gif",
        save_all=True,
        append_images=frame_list[1:],
        duration=200,
        loop=0
    )
    print(f"Showcase branch {branch_id} (12 frames) generated in {out_dir}")
    return frame_list

def build_stone_cutting_v3_return():
    """生成 Return 12 帧共享归位动画"""
    out_dir = ANIM_DIR / "stone_cutting_v3_return"
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    frame_list = []

    for f_idx in range(1, 13):
        frame_img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))

        # ----------------------------------------------------
        # F01-F04: 双手重拾切石机，屈膝受力
        # ----------------------------------------------------
        if 1 <= f_idx <= 4:
            t = (f_idx - 1) / 3.0
            crouch = int(t * 3)
            char = render_character_body(
                expr_id="neutral_closed",
                pos_x=FLORK_BASE_X,
                crouch_y=crouch,
                arm_l_pose="hold_cutter",
                arm_r_pose="hold_cutter"
            )
            scene = render_scene_base(table_shift_y=0)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)
            frame_img.alpha_composite(img_cutter_2x, CUTTER_BASE_POS)

        # ----------------------------------------------------
        # F05-F08: 搬起切石机向右侧后方移回收起
        # ----------------------------------------------------
        elif 5 <= f_idx <= 8:
            rel = f_idx - 5
            t = rel / 3.0
            cur_cut_x = int(CUTTER_BASE_POS[0] + t * (300 - CUTTER_BASE_POS[0]))
            cur_cut_y = int(CUTTER_BASE_POS[1] - math.sin(t * math.pi) * 6)
            char = render_character_body(
                expr_id="neutral_closed",
                pos_x=FLORK_BASE_X,
                crouch_y=2 - rel // 2,
                arm_l_pose="hold_cutter",
                arm_r_pose="hold_cutter"
            )
            scene = render_scene_base(table_shift_y=0)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)
            frame_img.alpha_composite(img_cutter_2x, (cur_cut_x, cur_cut_y))

        # ----------------------------------------------------
        # F09-F12: 切石机入库，双手垂下，站直完全接回 idle F001
        # ----------------------------------------------------
        elif 9 <= f_idx <= 12:
            rel = f_idx - 9
            t = rel / 3.0
            char = render_character_body(
                expr_id="neutral_closed",
                pos_x=FLORK_BASE_X,
                crouch_y=0,
                arm_l_pose="down",
                arm_r_pose="down"
            )
            scene = render_scene_base(table_shift_y=0)
            frame_img.alpha_composite(char)
            frame_img.alpha_composite(scene)

        # 保证硬 Alpha
        arr = np.array(frame_img)
        arr[arr[:, :, 3] < 128, 3] = 0
        arr[arr[:, :, 3] >= 128, 3] = 255
        frame_out = Image.fromarray(arr)

        f_name = f"F{f_idx:03d}.png"
        frame_out.save(frames_dir / f_name)
        frame_list.append(frame_out)

    # 导出 manifest.json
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
            "ui_visible": False
        },
        "frames": [
            {"file": f"frames/F{i:03d}.png", "duration_ms": 180} for i in range(1, 13)
        ]
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest_data, ensure_ascii=False, indent=2), encoding="utf-8")

    # 导出 preview.gif
    frame_list[0].save(
        out_dir / "preview.gif",
        save_all=True,
        append_images=frame_list[1:],
        duration=180,
        loop=0
    )
    print(f"Return 12 frames generated in {out_dir}")
    return frame_list

def generate_storyboards_and_overview(base_frames, showcase_results, return_frames):
    """生成故事板与总览图"""
    v3_docs = ROOT / "docs/screenshots/v3"
    v3_docs.mkdir(parents=True, exist_ok=True)

    font_path = r"C:\Windows\Fonts\msyh.ttc"
    font_title = ImageFont.truetype(font_path, 16)
    font_sub = ImageFont.truetype(font_path, 11)

    # 1. Base 56 帧故事板 (8 列 x 7 行)
    sb_cols = 8
    sb_rows = 7
    thumb_w, thumb_h = 120, 70
    sb_w = 24 * 2 + sb_cols * thumb_w + (sb_cols - 1) * 8
    sb_h = 60 + sb_rows * (thumb_h + 18) + 24
    sb_img = Image.new("RGBA", (sb_w, sb_h), (248, 250, 252, 255))
    dr_sb = ImageDraw.Draw(sb_img)
    dr_sb.rectangle([0, 0, sb_w, 46], fill=(24, 24, 27, 255))
    dr_sb.text((24, 12), "STONE CUTTING V3 BASE — 56 帧全量故事板 (56 Frames Storyboard)", fill=(255, 255, 255, 255), font=font_title)

    for i, f in enumerate(base_frames):
        r = i // sb_cols
        c = i % sb_cols
        x = 24 + c * (thumb_w + 8)
        y = 56 + r * (thumb_h + 18)
        th = f.resize((thumb_w, thumb_h), Image.Resampling.NEAREST)
        sb_img.alpha_composite(th, (x, y))
        dr_sb.text((x + 2, y + thumb_h + 2), f"F{i+1:02d}", fill=(100, 116, 139, 255), font=font_sub)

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
    dr_ov.text((24, 12), "STONE CUTTING V3 — 10 大展示分支全览 (Showcase Branches Overview)", fill=(255, 255, 255, 255), font=font_title)

    for s_idx, (b_def, frames) in enumerate(showcase_results):
        ry = 56 + s_idx * ov_row_h
        bg_col = (255, 255, 255, 255) if s_idx % 2 == 0 else (248, 250, 252, 255)
        dr_ov.rectangle([20, ry, ov_w - 20, ry + ov_row_h], fill=bg_col, outline=(226, 232, 240, 255))
        dr_ov.text((32, ry + 16), f"{s_idx+1:02d}. {b_def['name']}", fill=(24, 24, 27, 255), font=font_title)
        dr_ov.text((32, ry + 42), f"ID: {b_def['id']} | 品级: {b_def['tier']} | 权重: {b_def['weight']:.1f}%", fill=(100, 116, 139, 255), font=font_sub)

        # 采样 4 关键帧：F02 (举起), F06 (展示黄金帧), F08 (特写), F11 (收敛)
        for k_i, k_fidx in enumerate([1, 5, 7, 10]):
            kx = 360 + k_i * (96 + 12)
            ky = ry + 8
            k_th = frames[k_fidx].resize((96, 56), Image.Resampling.NEAREST)
            ov_img.alpha_composite(k_th, (kx, ky))
            dr_ov.text((kx + 2, ky + 58), f"F{k_fidx+1:02d}", fill=(148, 163, 184, 255), font=font_sub)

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
        loop=0
    )
    demo_80_frames[0].save(
        ROOT / "docs/STONE_CUTTING_V3_PREVIEW.gif",
        save_all=True,
        append_images=demo_80_frames[1:],
        duration=160,
        loop=0
    )
    print(f"Saved 80-frame Preview GIF to {demo_gif_path} (Frames: {len(demo_80_frames)})")

def main():
    print("=== Building Stone Cutting V3 Assets ===")
    base_frames = build_stone_cutting_v3_base()

    showcase_results = []
    for b_def in SHOWCASE_DEFS:
        frames = build_stone_cutting_v3_showcase(b_def)
        showcase_results.append((b_def, frames))

    return_frames = build_stone_cutting_v3_return()

    generate_storyboards_and_overview(base_frames, showcase_results, return_frames)
    print("=== Stone Cutting V3 Build Completed Successfully! ===")

if __name__ == "__main__":
    main()
