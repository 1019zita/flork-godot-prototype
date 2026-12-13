"""
Generate timeline.json and timeline.md for the complete 40-frame Stone Cutting animation.
"""

import os
import json

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ANIM_DIR = os.path.join(BASE_DIR, "animations", "stone_cutting")

timeline_data = {
    "name": "stone_cutting",
    "title": "Flork 像素桌宠 · Stone Cutting (切石头) 40 帧逐帧动画",
    "version": "2.0.0",
    "phase": "Gate B Completed (Full 40 Frames)",
    "canvas": {
        "width": 240,
        "height": 140,
        "ground_baseline_y": 114,
        "table_depth_range": [62, 76]
    },
    "playback": {
        "base_fps": 8,
        "default_frame_duration_ms": 125,
        "total_frames": 40,
        "mode": "oneshot_with_exit_hold",
        "total_duration_ms": 6125
    },
    "godot_integration": {
        "spritesheet": "spritesheets/stone_cutting_sheet.png",
        "spritesheet_metadata": "spritesheets/stone_cutting_sheet.json",
        "frame_folder": "frames/",
        "recommended_node": "AnimatedSprite2D",
        "loop_mode": "none (hold on frame 40, ready for idle transition)"
    },
    "frames": [
        # Phase 1: Stash & Lift (F01–F08)
        {"frame": "F01", "index": 1, "duration_ms": 500, "is_keyframe": True, "name": "待机审视",
         "phase": "P1_STASH_LIFT", "desc": "Flork正常待机，立于桌后，低头看桌上原石",
         "events": ["idle_baseline"], "cutter_state": "in_stash", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F02", "index": 2, "duration_ms": 125, "is_keyframe": False, "name": "侧头回看",
         "phase": "P1_STASH_LIFT", "desc": "视线转向左后方，左臂微抬离开桌面准备探向储物区",
         "events": ["turn_head"], "cutter_state": "in_stash", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F03", "index": 3, "duration_ms": 125, "is_keyframe": False, "name": "后倾探身",
         "phase": "P1_STASH_LIFT", "desc": "躯干后倾下潜，左手伸入桌后收纳区，右手离桌",
         "events": ["reach_stash"], "cutter_state": "in_stash", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F04", "index": 4, "duration_ms": 125, "is_keyframe": False, "name": "下潜深探",
         "phase": "P1_STASH_LIFT", "desc": "身体大幅下倾，双臂探入桌后阴影中接近切石机",
         "events": ["deep_reach"], "cutter_state": "in_stash", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F05", "index": 5, "duration_ms": 125, "is_keyframe": True, "name": "摸机接触",
         "phase": "P1_STASH_LIFT", "desc": "双手接触切石机，身体下沉预备重量，手指扣牢机身",
         "events": ["touch_machine", "weight_brace"], "cutter_state": "stash_grasped", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F06", "index": 6, "duration_ms": 125, "is_keyframe": False, "name": "用力提气",
         "phase": "P1_STASH_LIFT", "desc": "弓腰提气发力，机器在桌后向上移动4px，双手承重",
         "events": ["lift_start"], "cutter_state": "rising_stash", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F07", "index": 7, "duration_ms": 125, "is_keyframe": False, "name": "托出桌后",
         "phase": "P1_STASH_LIFT", "desc": "机器升过桌板后沿从桌后显露，双臂肘部外展支撑",
         "events": ["emerge_table"], "cutter_state": "above_stash", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F08", "index": 8, "duration_ms": 125, "is_keyframe": True, "name": "重物抱胸",
         "phase": "P1_STASH_LIFT", "desc": "机器抱至胸口，Flork后弓身体对抗重力，双手紧托电机与底座",
         "events": ["lift_chest", "heavy_strain"], "cutter_state": "held_chest", "stone_state": "resting_desk", "lick_lip": False},

        # Phase 2: Move & Drop (F09–F15)
        {"frame": "F09", "index": 9, "duration_ms": 125, "is_keyframe": False, "name": "前移转向",
         "phase": "P2_MOVE_DROP", "desc": "身体重心前移，转正面向桌面，双手托运切石机前探",
         "events": ["carry_forward"], "cutter_state": "moving_forward", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F10", "index": 10, "duration_ms": 125, "is_keyframe": False, "name": "前倾下送",
         "phase": "P2_MOVE_DROP", "desc": "身体前倾贴近桌面，双臂向下延伸送机落位",
         "events": ["lower_machine"], "cutter_state": "lowering", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F11", "index": 11, "duration_ms": 125, "is_keyframe": True, "name": "悬空待落",
         "phase": "P2_MOVE_DROP", "desc": "机器悬于台面上方4px，双臂紧绷做好承重落桌准备",
         "events": ["hover_pre_impact"], "cutter_state": "hover_above_desk", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F12", "index": 12, "duration_ms": 125, "is_keyframe": False, "name": "触桌前夕",
         "phase": "P2_MOVE_DROP", "desc": "底座轻触台面，手臂开始吸收下压动量",
         "events": ["touch_table"], "cutter_state": "touching_desk", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F13", "index": 13, "duration_ms": 300, "is_keyframe": True, "name": "砸桌冲击",
         "phase": "P2_MOVE_DROP", "desc": "底座重重砸在桌面上！桌子下压1px，小玉石弹跳2px，冲击线绽开",
         "events": ["table_impact", "desk_drop_1px", "pebble_hop_2px"], "cutter_state": "impact_desk", "stone_state": "jolted", "lick_lip": False},
        {"frame": "F14", "index": 14, "duration_ms": 125, "is_keyframe": False, "name": "长桌回弹",
         "phase": "P2_MOVE_DROP", "desc": "长桌回弹复位Y=44，玉石下落至Y=59向右位移1px，震波消散",
         "events": ["desk_rebound", "pebble_fall"], "cutter_state": "settling", "stone_state": "settling", "lick_lip": False},
        {"frame": "F15", "index": 15, "duration_ms": 125, "is_keyframe": False, "name": "震颤沉定",
         "phase": "P2_MOVE_DROP", "desc": "玉石滚动至最终位(168,60)静止，切石机稳定落桌(114,46)，手臂松劲",
         "events": ["settle_complete"], "cutter_state": "table_stable_off", "stone_state": "resting_desk", "lick_lip": False},

        # Phase 3: Position & Focus (F16–F21)
        {"frame": "F16", "index": 16, "duration_ms": 125, "is_keyframe": False, "name": "上手准备",
         "phase": "P3_POSITION_FOCUS", "desc": "左手伸向红色电源开关，右手伸向原石",
         "events": ["reach_stone_switch"], "cutter_state": "table_stable_off", "stone_state": "resting_desk", "lick_lip": False},
        {"frame": "F17", "index": 17, "duration_ms": 125, "is_keyframe": False, "name": "滑石推进",
         "phase": "P3_POSITION_FOCUS", "desc": "右手推动原石沿桌面滑行至(136,54)，贴近切石机工作台",
         "events": ["slide_stone"], "cutter_state": "table_stable_off", "stone_state": "sliding", "lick_lip": False},
        {"frame": "F18", "index": 18, "duration_ms": 125, "is_keyframe": True, "name": "卡入导槽",
         "phase": "P3_POSITION_FOCUS", "desc": "原石顶紧切槽(120,52)，左手搭在开关上，右手紧压石体",
         "events": ["stone_aligned"], "cutter_state": "table_stable_off", "stone_state": "locked_slot", "lick_lip": False},
        {"frame": "F19", "index": 19, "duration_ms": 125, "is_keyframe": False, "name": "对准切线",
         "phase": "P3_POSITION_FOCUS", "desc": "头部前凑细看切槽对齐，右手锁定石头，眼神高度专注",
         "events": ["inspect_cut_line"], "cutter_state": "table_stable_off", "stone_state": "locked_slot", "lick_lip": False},
        {"frame": "F20", "index": 20, "duration_ms": 125, "is_keyframe": False, "name": "神态转换",
         "phase": "P3_POSITION_FOCUS", "desc": "左眼开始眯起，嘴唇微张，舌尖自左嘴角微露，预备切入",
         "events": ["face_transition"], "cutter_state": "table_stable_off", "stone_state": "locked_slot", "lick_lip": True},
        {"frame": "F21", "index": 21, "duration_ms": 400, "is_keyframe": True, "name": "认真舔唇",
         "phase": "P3_POSITION_FOCUS", "desc": "标志性神态：单眼闭缝紧盯，舌头自左嘴角向斜左上方舔舐左上唇！",
         "events": ["concentrate_face", "one_eye_squint", "lick_upper_left_lip"], "cutter_state": "ready_switch", "stone_state": "locked_slot", "lick_lip": True},

        # Phase 4: Cutting Action (F22–F31)
        {"frame": "F22", "index": 22, "duration_ms": 125, "is_keyframe": False, "name": "开机启动",
         "phase": "P4_CUTTING_LOOP", "desc": "按下红色开关！锯片启动旋转，接触点迸射第一粒火花，维持舔唇",
         "events": ["cutter_on", "spark_ignition"], "cutter_state": "blade_start", "stone_state": "locked_slot", "lick_lip": True},
        {"frame": "F23", "index": 23, "duration_ms": 125, "is_keyframe": False, "name": "锯片飞旋",
         "phase": "P4_CUTTING_LOOP", "desc": "电机全速旋转出现圆形虚影，石头推进1px，初起一团灰白石灰粉",
         "events": ["blade_high_rpm", "dust_puff"], "cutter_state": "high_rpm", "stone_state": "push_in_1px", "lick_lip": True},
        {"frame": "F24", "index": 24, "duration_ms": 125, "is_keyframe": False, "name": "碎屑初起",
         "phase": "P4_CUTTING_LOOP", "desc": "切痕加深，弧形碎屑射流喷发，机器与玉石轻微高频颤动",
         "events": ["debris_arc_start", "micro_vibration"], "cutter_state": "high_rpm", "stone_state": "cutting_slot", "lick_lip": True},
        {"frame": "F25", "index": 25, "duration_ms": 125, "is_keyframe": False, "name": "深入切割",
         "phase": "P4_CUTTING_LOOP", "desc": "身体下沉1px用力下压，火花与碎屑成弧线飞散，翠绿碎星首次显露",
         "events": ["deep_cutting", "green_specks_reveal"], "cutter_state": "high_rpm", "stone_state": "cutting_slot", "lick_lip": True},
        {"frame": "F26", "index": 26, "duration_ms": 400, "is_keyframe": True, "name": "飞屑高潮",
         "phase": "P4_CUTTING_LOOP", "desc": "切割最高潮：高速碎屑射流、明亮火花与翡翠碎屑齐飞，保持舔唇专注神态",
         "events": ["peak_cutting", "full_debris_spray"], "cutter_state": "high_rpm", "stone_state": "cutting_slot", "lick_lip": True},
        {"frame": "F27", "index": 27, "duration_ms": 125, "is_keyframe": False, "name": "碎屑下落",
         "phase": "P4_CUTTING_LOOP", "desc": "锯片深透，碎屑弧线开始向下弯折坠向桌面，保持专注推石",
         "events": ["debris_falling"], "cutter_state": "high_rpm", "stone_state": "cutting_slot", "lick_lip": True},
        {"frame": "F28", "index": 28, "duration_ms": 125, "is_keyframe": False, "name": "即将切透",
         "phase": "P4_CUTTING_LOOP", "desc": "已切透85%，黑色切痕贯通，碎屑射流减弱收窄",
         "events": ["cut_near_end"], "cutter_state": "high_rpm", "stone_state": "kerf_visible", "lick_lip": True},
        {"frame": "F29", "index": 29, "duration_ms": 125, "is_keyframe": False, "name": "切断断开",
         "phase": "P4_CUTTING_LOOP", "desc": "锯片完全切穿！石头分成两半，细微粉尘飘散，右手停止进给",
         "events": ["stone_severed"], "cutter_state": "high_rpm", "stone_state": "cut_through", "lick_lip": True},
        {"frame": "F30", "index": 30, "duration_ms": 125, "is_keyframe": False, "name": "关机收势",
         "phase": "P4_CUTTING_LOOP", "desc": "左手拨回开关关机，眯眼放松，舌头开始收回，锯片减速",
         "events": ["cutter_off", "blade_spindown"], "cutter_state": "slowing_down", "stone_state": "cut_through", "lick_lip": False},
        {"frame": "F31", "index": 31, "duration_ms": 125, "is_keyframe": False, "name": "碎屑沉定",
         "phase": "P4_CUTTING_LOOP", "desc": "电机完全停转，粉尘沉落在桌面上，震颤消失，面部恢复中性神情",
         "events": ["machine_stopped", "dust_settled"], "cutter_state": "stopped", "stone_state": "cut_through", "lick_lip": False},

        # Phase 5: Extract & Inspect (F32–F35)
        {"frame": "F32", "index": 32, "duration_ms": 125, "is_keyframe": False, "name": "松手机身",
         "phase": "P5_EXTRACT_INSPECT", "desc": "双手脱离切石机开关，向内侧分开原石伸展",
         "events": ["release_machine"], "cutter_state": "stopped", "stone_state": "cut_through", "lick_lip": False},
        {"frame": "F33", "index": 33, "duration_ms": 125, "is_keyframe": True, "name": "取出切石",
         "phase": "P5_EXTRACT_INSPECT", "desc": "双手小心从锯槽中取出切开的翡翠主石，边料留在机器旁",
         "events": ["stone_extracted"], "cutter_state": "stopped", "stone_state": "extracted_lifted", "lick_lip": False},
        {"frame": "F34", "index": 34, "duration_ms": 125, "is_keyframe": False, "name": "惊喜初探",
         "phase": "P5_EXTRACT_INSPECT", "desc": "石块举高到(128,40)，稍加侧转，眼睛睁大露出惊喜神情",
         "events": ["inspect_stone", "eyes_wide"], "cutter_state": "stopped", "stone_state": "tilted_view", "lick_lip": False},
        {"frame": "F35", "index": 35, "duration_ms": 125, "is_keyframe": False, "name": "翻转朝前",
         "phase": "P5_EXTRACT_INSPECT", "desc": "将翠绿色切面翻转完全朝向镜头，嘴角露出得意见笑",
         "events": ["turn_green_face_front"], "cutter_state": "stopped", "stone_state": "front_facing", "lick_lip": False},

        # Phase 6: Reveal & Hold (F36–F40)
        {"frame": "F36", "index": 36, "duration_ms": 125, "is_keyframe": False, "name": "端石至胸",
         "phase": "P6_REVEAL_HOLD", "desc": "昂首挺胸将切面翡翠端至胸前，绿色切面起荧反光",
         "events": ["present_gem"], "cutter_state": "stopped", "stone_state": "held_proud", "lick_lip": False},
        {"frame": "F37", "index": 37, "duration_ms": 125, "is_keyframe": False, "name": "绿光荧起",
         "phase": "P6_REVEAL_HOLD", "desc": "翠绿切面内部透光荧起，出现第一道十字星芒闪光",
         "events": ["gem_glow_start", "glint_appear"], "cutter_state": "stopped", "stone_state": "held_proud", "lick_lip": False},
        {"frame": "F38", "index": 38, "duration_ms": 800, "is_keyframe": True, "name": "高光闪烁",
         "phase": "P6_REVEAL_HOLD", "desc": "全场最高光：帝王绿切面透光起荧，4角璀璨星芒与伴生辉光大盛，Flork得意微笑！",
         "events": ["reveal_triumph", "peak_star_sparkle", "smug_smile"], "cutter_state": "stopped", "stone_state": "gem_triumph", "lick_lip": False},
        {"frame": "F39", "index": 39, "duration_ms": 125, "is_keyframe": False, "name": "星芒微烁",
         "phase": "P6_REVEAL_HOLD", "desc": "高光星芒旋转45度缩小为菱形微光，保持自豪展示姿态",
         "events": ["sparkle_decay"], "cutter_state": "stopped", "stone_state": "gem_triumph", "lick_lip": False},
        {"frame": "F40", "index": 40, "duration_ms": 600, "is_keyframe": False, "name": "微笑定格",
         "phase": "P6_REVEAL_HOLD", "desc": "翡翠留有柔和恒定高光，Flork温和微笑直视玩家，平稳收尾衔接待机",
         "events": ["final_hold_stable"], "cutter_state": "stopped", "stone_state": "gem_stable_hold", "lick_lip": False}
    ]
}

# Write timeline.json
json_path = os.path.join(ANIM_DIR, "timeline.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(timeline_data, f, indent=2, ensure_ascii=False)
print("Saved timeline.json:", json_path)

# Write timeline.md
md_lines = [
    "# Flork 像素逐帧动画 · Stone Cutting (切石头) 40 帧时间轴与动作表",
    "",
    "> **动画标识**：`stone_cutting`  ",
    "> **总帧数**：40 帧 (`F01` ~ `F40`)  ",
    "> **基准速率**：8 FPS（标准帧 125ms，关键帧含叙事停留）  ",
    "> **总播放时长**：6,125 ms (~6.1s)  ",
    "> **目标引擎**：Godot 4.x (`AnimatedSprite2D` / `SpriteFrames` / `AnimationPlayer`)  ",
    "",
    "---",
    "",
    "## 一、40 帧完整动作编排表",
    "",
    "| 帧号 | 索引 | 时长 (ms) | 类型 | 阶段 | 动作命名 | 动作与神态描述 | 关键事件标记 |",
    "|:---:|:---:|:---:|:---:|---|---|---|---|"
]

for item in timeline_data["frames"]:
    tag = "**KEY**" if item["is_keyframe"] else "补间"
    evs = "`, `".join(item["events"])
    md_lines.append(
        f"| **{item['frame']}** | {item['index']:02d} | {item['duration_ms']} | {tag} | {item['phase']} | **{item['name']}** | {item['desc']} | `{evs}` |"
    )

md_lines.extend([
    "",
    "---",
    "",
    "## 二、七大动作阶段分段说明",
    "",
    "1. **Phase 1: 探身取机 (F01–F08, 8帧, 1,375ms)**",
    "   - 从桌后待机（F01: 500ms 停留）到侧头回望、后倾下探，在身后 Stash 区摸紧切石机，弓腰提气将机器托出桌后，稳稳抱在胸口（F08 展露承重力学）。",
    "2. **Phase 2: 前移落桌与物理冲击 (F09–F15, 7帧, 1,050ms)**",
    "   - 双臂持机前移送台，在 F13（300ms 冲击停顿）切石机底座重砸在实木桌面上！长木桌与桌布下沉 1px，桌面小玉石受震弹起 2px，随后在 F14~F15 回弹阻尼沉定。",
    "3. **Phase 3: 推石对齐与专注神态 (F16–F21, 6帧, 1,025ms)**",
    "   - 右手推石沿桌面平滑滑行入槽，左手搭在红色电源开关；F20~F21 进入标志性神态：**单眼眯缝平线 + 单眼圆点锁定 + 舌头自左嘴角向斜左上方舔舐左上唇（F21: 400ms 强调）**。",
    "4. **Phase 4: 飞屑切割进行中 (F22–F31, 10帧, 1,525ms)**",
    "   - 刀片高速飞旋圆形虚影，碎屑射流经历【产生(F22-23) → 激增(F24-25) → 峰值喷发(F26: 400ms) → 下落衰减(F27-28) → 切断收势(F29-30) → 沉定(F31)】完整抛物线物理过程，全程维持舔唇专注神态。",
    "5. **Phase 5: 停机取石与翻面 (F32–F35, 4帧, 500ms)**",
    "   - 关机收手，小心将分开的原石从刀槽取出，边料留在机旁，石块抬升并翻转正面，帝王绿切面初露，眼神惊喜。",
    "6. **Phase 6: 举起展示与星芒高光 (F36–F40, 5帧, 1,775ms)**",
    "   - 双手平稳将原石端至胸前，绿色切面起荧透光；F38（800ms 最高光停留）4角璀璨星芒与伴生辉光闪耀，Flork 露出标志性得意微笑（^ ^）；F39 闪光消退收缩为菱形微光；F40（600ms 定格）平稳收尾衔接待机。",
    "",
    "---",
    "",
    "## 三、Godot 引擎导入与接入指南",
    "",
    "### 方式 A：单图 Spritesheet 导入（推荐）",
    "- **纹理文件**：`spritesheets/stone_cutting_sheet.png` (1920 × 700 px, 8 列 × 5 行)",
    "- **节点**：新建 `AnimatedSprite2D`，在 `SpriteFrames` 中选择 **Add Frames from Sprite Sheet**",
    "- **设置**：Horizontal Frames = 8, Vertical Frames = 5, Select All (40 frames)",
    "- **默认帧率**：8 FPS，Loop = Off",
    "",
    "### 方式 B：单帧 PNG 序列导入",
    "- **目录**：`frames/frame_01.png` ~ `frames/frame_40.png` (240 × 140 px RGBA)",
    "- **操作**：批量拖入 `SpriteFrames` 编辑器作为 `stone_cutting` 动画序列"
])

md_path = os.path.join(ANIM_DIR, "timeline.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines))
print("Saved timeline.md:", md_path)
