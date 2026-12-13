# Flork 像素逐帧动画 · Stone Cutting (切石头) 40 帧时间轴与动作表

> **动画标识**：`stone_cutting`  
> **总帧数**：40 帧 (`F01` ~ `F40`)  
> **基准速率**：8 FPS（标准帧 125ms，关键帧含叙事停留）  
> **总播放时长**：6,125 ms (~6.1s)  
> **目标引擎**：Godot 4.x (`AnimatedSprite2D` / `SpriteFrames` / `AnimationPlayer`)  

---

## 一、40 帧完整动作编排表

| 帧号 | 索引 | 时长 (ms) | 类型 | 阶段 | 动作命名 | 动作与神态描述 | 关键事件标记 |
|:---:|:---:|:---:|:---:|---|---|---|---|
| **F01** | 01 | 500 | **KEY** | P1_STASH_LIFT | **待机审视** | Flork正常待机，立于桌后，低头看桌上原石 | `idle_baseline` |
| **F02** | 02 | 125 | 补间 | P1_STASH_LIFT | **侧头回看** | 视线转向左后方，左臂微抬离开桌面准备探向储物区 | `turn_head` |
| **F03** | 03 | 125 | 补间 | P1_STASH_LIFT | **后倾探身** | 躯干后倾下潜，左手伸入桌后收纳区，右手离桌 | `reach_stash` |
| **F04** | 04 | 125 | 补间 | P1_STASH_LIFT | **下潜深探** | 身体大幅下倾，双臂探入桌后阴影中接近切石机 | `deep_reach` |
| **F05** | 05 | 125 | **KEY** | P1_STASH_LIFT | **摸机接触** | 双手接触切石机，身体下沉预备重量，手指扣牢机身 | `touch_machine`, `weight_brace` |
| **F06** | 06 | 125 | 补间 | P1_STASH_LIFT | **用力提气** | 弓腰提气发力，机器在桌后向上移动4px，双手承重 | `lift_start` |
| **F07** | 07 | 125 | 补间 | P1_STASH_LIFT | **托出桌后** | 机器升过桌板后沿从桌后显露，双臂肘部外展支撑 | `emerge_table` |
| **F08** | 08 | 125 | **KEY** | P1_STASH_LIFT | **重物抱胸** | 机器抱至胸口，Flork后弓身体对抗重力，双手紧托电机与底座 | `lift_chest`, `heavy_strain` |
| **F09** | 09 | 125 | 补间 | P2_MOVE_DROP | **前移转向** | 身体重心前移，转正面向桌面，双手托运切石机前探 | `carry_forward` |
| **F10** | 10 | 125 | 补间 | P2_MOVE_DROP | **前倾下送** | 身体前倾贴近桌面，双臂向下延伸送机落位 | `lower_machine` |
| **F11** | 11 | 125 | **KEY** | P2_MOVE_DROP | **悬空待落** | 机器悬于台面上方4px，双臂紧绷做好承重落桌准备 | `hover_pre_impact` |
| **F12** | 12 | 125 | 补间 | P2_MOVE_DROP | **触桌前夕** | 底座轻触台面，手臂开始吸收下压动量 | `touch_table` |
| **F13** | 13 | 300 | **KEY** | P2_MOVE_DROP | **砸桌冲击** | 底座重重砸在桌面上！桌子下压1px，小玉石弹跳2px，冲击线绽开 | `table_impact`, `desk_drop_1px`, `pebble_hop_2px` |
| **F14** | 14 | 125 | 补间 | P2_MOVE_DROP | **长桌回弹** | 长桌回弹复位Y=44，玉石下落至Y=59向右位移1px，震波消散 | `desk_rebound`, `pebble_fall` |
| **F15** | 15 | 125 | 补间 | P2_MOVE_DROP | **震颤沉定** | 玉石滚动至最终位(168,60)静止，切石机稳定落桌(114,46)，手臂松劲 | `settle_complete` |
| **F16** | 16 | 125 | 补间 | P3_POSITION_FOCUS | **上手准备** | 左手伸向红色电源开关，右手伸向原石 | `reach_stone_switch` |
| **F17** | 17 | 125 | 补间 | P3_POSITION_FOCUS | **滑石推进** | 右手推动原石沿桌面滑行至(136,54)，贴近切石机工作台 | `slide_stone` |
| **F18** | 18 | 125 | **KEY** | P3_POSITION_FOCUS | **卡入导槽** | 原石顶紧切槽(120,52)，左手搭在开关上，右手紧压石体 | `stone_aligned` |
| **F19** | 19 | 125 | 补间 | P3_POSITION_FOCUS | **对准切线** | 头部前凑细看切槽对齐，右手锁定石头，眼神高度专注 | `inspect_cut_line` |
| **F20** | 20 | 125 | 补间 | P3_POSITION_FOCUS | **神态转换** | 左眼开始眯起，嘴唇微张，舌尖自左嘴角微露，预备切入 | `face_transition` |
| **F21** | 21 | 400 | **KEY** | P3_POSITION_FOCUS | **认真舔唇** | 标志性神态：单眼闭缝紧盯，舌头自左嘴角向斜左上方舔舐左上唇！ | `concentrate_face`, `one_eye_squint`, `lick_upper_left_lip` |
| **F22** | 22 | 125 | 补间 | P4_CUTTING_LOOP | **开机启动** | 按下红色开关！锯片启动旋转，接触点迸射第一粒火花，维持舔唇 | `cutter_on`, `spark_ignition` |
| **F23** | 23 | 125 | 补间 | P4_CUTTING_LOOP | **锯片飞旋** | 电机全速旋转出现圆形虚影，石头推进1px，初起一团灰白石灰粉 | `blade_high_rpm`, `dust_puff` |
| **F24** | 24 | 125 | 补间 | P4_CUTTING_LOOP | **碎屑初起** | 切痕加深，弧形碎屑射流喷发，机器与玉石轻微高频颤动 | `debris_arc_start`, `micro_vibration` |
| **F25** | 25 | 125 | 补间 | P4_CUTTING_LOOP | **深入切割** | 身体下沉1px用力下压，火花与碎屑成弧线飞散，翠绿碎星首次显露 | `deep_cutting`, `green_specks_reveal` |
| **F26** | 26 | 400 | **KEY** | P4_CUTTING_LOOP | **飞屑高潮** | 切割最高潮：高速碎屑射流、明亮火花与翡翠碎屑齐飞，保持舔唇专注神态 | `peak_cutting`, `full_debris_spray` |
| **F27** | 27 | 125 | 补间 | P4_CUTTING_LOOP | **碎屑下落** | 锯片深透，碎屑弧线开始向下弯折坠向桌面，保持专注推石 | `debris_falling` |
| **F28** | 28 | 125 | 补间 | P4_CUTTING_LOOP | **即将切透** | 已切透85%，黑色切痕贯通，碎屑射流减弱收窄 | `cut_near_end` |
| **F29** | 29 | 125 | 补间 | P4_CUTTING_LOOP | **切断断开** | 锯片完全切穿！石头分成两半，细微粉尘飘散，右手停止进给 | `stone_severed` |
| **F30** | 30 | 125 | 补间 | P4_CUTTING_LOOP | **关机收势** | 左手拨回开关关机，眯眼放松，舌头开始收回，锯片减速 | `cutter_off`, `blade_spindown` |
| **F31** | 31 | 125 | 补间 | P4_CUTTING_LOOP | **碎屑沉定** | 电机完全停转，粉尘沉落在桌面上，震颤消失，面部恢复中性神情 | `machine_stopped`, `dust_settled` |
| **F32** | 32 | 125 | 补间 | P5_EXTRACT_INSPECT | **松手机身** | 双手脱离切石机开关，向内侧分开原石伸展 | `release_machine` |
| **F33** | 33 | 125 | **KEY** | P5_EXTRACT_INSPECT | **取出切石** | 双手小心从锯槽中取出切开的翡翠主石，边料留在机器旁 | `stone_extracted` |
| **F34** | 34 | 125 | 补间 | P5_EXTRACT_INSPECT | **惊喜初探** | 石块举高到(128,40)，稍加侧转，眼睛睁大露出惊喜神情 | `inspect_stone`, `eyes_wide` |
| **F35** | 35 | 125 | 补间 | P5_EXTRACT_INSPECT | **翻转朝前** | 将翠绿色切面翻转完全朝向镜头，嘴角露出得意见笑 | `turn_green_face_front` |
| **F36** | 36 | 125 | 补间 | P6_REVEAL_HOLD | **端石至胸** | 昂首挺胸将切面翡翠端至胸前，绿色切面起荧反光 | `present_gem` |
| **F37** | 37 | 125 | 补间 | P6_REVEAL_HOLD | **绿光荧起** | 翠绿切面内部透光荧起，出现第一道十字星芒闪光 | `gem_glow_start`, `glint_appear` |
| **F38** | 38 | 800 | **KEY** | P6_REVEAL_HOLD | **高光闪烁** | 全场最高光：帝王绿切面透光起荧，4角璀璨星芒与伴生辉光大盛，Flork得意微笑！ | `reveal_triumph`, `peak_star_sparkle`, `smug_smile` |
| **F39** | 39 | 125 | 补间 | P6_REVEAL_HOLD | **星芒微烁** | 高光星芒旋转45度缩小为菱形微光，保持自豪展示姿态 | `sparkle_decay` |
| **F40** | 40 | 600 | 补间 | P6_REVEAL_HOLD | **微笑定格** | 翡翠留有柔和恒定高光，Flork温和微笑直视玩家，平稳收尾衔接待机 | `final_hold_stable` |

---

## 二、七大动作阶段分段说明

1. **Phase 1: 探身取机 (F01–F08, 8帧, 1,375ms)**
   - 从桌后待机（F01: 500ms 停留）到侧头回望、后倾下探，在身后 Stash 区摸紧切石机，弓腰提气将机器托出桌后，稳稳抱在胸口（F08 展露承重力学）。
2. **Phase 2: 前移落桌与物理冲击 (F09–F15, 7帧, 1,050ms)**
   - 双臂持机前移送台，在 F13（300ms 冲击停顿）切石机底座重砸在实木桌面上！长木桌与桌布下沉 1px，桌面小玉石受震弹起 2px，随后在 F14~F15 回弹阻尼沉定。
3. **Phase 3: 推石对齐与专注神态 (F16–F21, 6帧, 1,025ms)**
   - 右手推石沿桌面平滑滑行入槽，左手搭在红色电源开关；F20~F21 进入标志性神态：**单眼眯缝平线 + 单眼圆点锁定 + 舌头自左嘴角向斜左上方舔舐左上唇（F21: 400ms 强调）**。
4. **Phase 4: 飞屑切割进行中 (F22–F31, 10帧, 1,525ms)**
   - 刀片高速飞旋圆形虚影，碎屑射流经历【产生(F22-23) → 激增(F24-25) → 峰值喷发(F26: 400ms) → 下落衰减(F27-28) → 切断收势(F29-30) → 沉定(F31)】完整抛物线物理过程，全程维持舔唇专注神态。
5. **Phase 5: 停机取石与翻面 (F32–F35, 4帧, 500ms)**
   - 关机收手，小心将分开的原石从刀槽取出，边料留在机旁，石块抬升并翻转正面，帝王绿切面初露，眼神惊喜。
6. **Phase 6: 举起展示与星芒高光 (F36–F40, 5帧, 1,775ms)**
   - 双手平稳将原石端至胸前，绿色切面起荧透光；F38（800ms 最高光停留）4角璀璨星芒与伴生辉光闪耀，Flork 露出标志性得意微笑（^ ^）；F39 闪光消退收缩为菱形微光；F40（600ms 定格）平稳收尾衔接待机。

---

## 三、Godot 引擎导入与接入指南

### 方式 A：单图 Spritesheet 导入（推荐）
- **纹理文件**：`spritesheets/stone_cutting_sheet.png` (1920 × 700 px, 8 列 × 5 行)
- **节点**：新建 `AnimatedSprite2D`，在 `SpriteFrames` 中选择 **Add Frames from Sprite Sheet**
- **设置**：Horizontal Frames = 8, Vertical Frames = 5, Select All (40 frames)
- **默认帧率**：8 FPS，Loop = Off

### 方式 B：单帧 PNG 序列导入
- **目录**：`frames/frame_01.png` ~ `frames/frame_40.png` (240 × 140 px RGBA)
- **操作**：批量拖入 `SpriteFrames` 编辑器作为 `stone_cutting` 动画序列