# Flork 像素逐帧动画 · Stone Cutting (切石头) 40 帧完整动作组实施报告 (Gate B)

> **任务标识**：`TASK-ANIM-PIXEL-A1`  
> **当前状态**：**Gate B 40 帧完整动作序列制作完成（已就绪，等待最终验收）**  
> **基准约束**：严格继承 Gate A 已通过的 10 张核心关键帧（100% 比特级一致），保持用户核准的“舔左上唇”专注神态，不使用骨骼弯折、不使用静态图平移伪装补帧。  
> **下一步预告**：本轮验收通过后，进入 Phase A2（Godot 4.x 接入验证 AnimatedSprite2D / AnimationPlayer 播放与状态机切换）。

---

## 一、交付物总览清单

| 类别 | 规格 / 属性 | 文件路径 | 说明 |
|---|---|---|---|
| **40 帧连续序列** | 240×140 px RGBA | [`frames/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/animations/stone_cutting/frames/) | `frame_01.png` ~ `frame_40.png`，透明底单帧 |
| **Storyboard 看板 (4X)** | 5088×5752 px RGBA | [`previews/STORYBOARD_40_FRAMES.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/animations/stone_cutting/previews/STORYBOARD_40_FRAMES.png) | 400% 像素级放大，5列×8行完整排版与帧说明 |
| **Storyboard 看板 (1X)** | 1272×1438 px RGBA | [`previews/STORYBOARD_40_FRAMES_1x.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/animations/stone_cutting/previews/STORYBOARD_40_FRAMES_1x.png) | 100% 游戏视距原生排版 |
| **动态预览 GIF** | 480×280 px (2X) | [`previews/STONE_CUTTING_FULL_PREVIEW.gif`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/animations/stone_cutting/previews/STONE_CUTTING_FULL_PREVIEW.gif) | 完整 40 帧叙事节奏循环播放（含冲击/专注/高光时间轴停留） |
| **Godot 精灵大图** | 1920×700 px RGBA | [`spritesheets/stone_cutting_sheet.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/animations/stone_cutting/spritesheets/stone_cutting_sheet.png) | 8列×5行整图，便于 Godot 一键切片导入 |
| **Spritesheet 元数据** | JSON | [`spritesheets/stone_cutting_sheet.json`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/animations/stone_cutting/spritesheets/stone_cutting_sheet.json) | 40 帧坐标 Rect、帧时长与 Godot 动画参数 |
| **时间轴数据** | JSON | [`timeline.json`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/animations/stone_cutting/timeline.json) | 机器状态、石头状态、手部接触与事件标记完整定义 |
| **时间轴说明文档** | Markdown | [`timeline.md`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/animations/stone_cutting/timeline.md) | 逐帧时间分配、阶段语义与 Godot 接入配置指引 |
| **全量生成管线** | Python 脚本 | `pixel_assets/tools/generate_all_40_frames.py` | 确定性再现、分层合成与批处理工具 |

---

## 二、关键帧继承性验证（Bitwise Match）

为确保绝不推翻、回退已通过成果，`frames/` 中对应的 10 个关键帧与 Gate A 原图进行了像素级比对（`ImageChops.difference`）：

| 对应帧号 | Gate A 关键帧源文件 | 像素比对差异 (Difference) | 验收结论 |
|:---:|---|:---:|:---:|
| **Frame 01** | `keyframes/F01_idle.png` | **0 像素 (None)** | 100% 完全一致 |
| **Frame 05** | `keyframes/F05_reach_stash.png` | **0 像素 (None)** | 100% 完全一致 |
| **Frame 08** | `keyframes/F08_lift_machine.png` | **0 像素 (None)** | 100% 完全一致 |
| **Frame 11** | `keyframes/F11_carry_forward.png` | **0 像素 (None)** | 100% 完全一致 |
| **Frame 13** | `keyframes/F13_impact_drop.png` | **0 像素 (None)** | 100% 完全一致 |
| **Frame 18** | `keyframes/F18_align_stone.png` | **0 像素 (None)** | 100% 完全一致 |
| **Frame 21** | `keyframes/F21_concentrate_tongue.png` | **0 像素 (None)** | 100% 完全一致（含舔左上唇基准） |
| **Frame 26** | `keyframes/F26_cutting_debris.png` | **0 像素 (None)** | 100% 完全一致（含舔左上唇基准） |
| **Frame 33** | `keyframes/F33_stone_extracted.png` | **0 像素 (None)** | 100% 完全一致 |
| **Frame 38** | `keyframes/F38_reveal_triumph.png` | **0 像素 (None)** | 100% 完全一致 |

---

## 三、30 张过渡中间帧补全与力学表现

本次补帧全面强化了动作连贯性、重量感、手部接触与特效的完整物理生命周期：

### 1. 取机与搬运力学（F02–F07, F09–F10）
- **下潜探物 (F02–F04)**：Flork 视线先向左后方侧望，随后脊柱弯曲、重心向后下沉，手臂深探入桌后 Stash 储物区；
- **弓腰提气 (F06–F07)**：双手扣紧机身后，膝盖微曲提气发力，机器在桌后逐步显露，双臂肘关节受力外展，真实展现切石机的沉重感；
- **前移下送 (F09–F10)**：身体转正面向工作台，双臂紧抱机器平稳前送，身体前倾迎向台面，杜绝悬浮漂移。

### 2. 落桌冲击与物理因果链（F12–F15）
- **触桌前夕 (F12)**：机器底座初碰台面（Y=45），手臂肌肉紧绷吸收下坠动量；
- **冲击下砸 (F13)**：重力瞬间释放，长木桌与桌布下压 1px（Y=45），桌面右上角小玉石弹跳 2px（Y=58），震波外散；
- **回弹与沉定 (F14–F15)**：实木长桌回弹复位至 Y=44，玉石下落至 Y=59 并向右滚动 1px，随后在 F15 平稳沉定于 `(168, 60)`，桌面恢复绝对静止。

### 3. 滑石进槽与专注舔唇神态（F16–F20）
- **推石对齐 (F16–F17)**：右手推原石在桌面上平滑滑动（(152, 56) → (136, 54) → (120, 52)），左手顺势搭上红色电源开关；
- **神态渐进 (F19–F20)**：头部靠近切槽细看对齐，左眼从微闭过渡到锐利平线，舌尖从左嘴角探出；
- **专注定格 (F21)**：完全进入经核准的**“左眼眯缝平线 + 右眼圆点锁定 + 舌头自左嘴角向斜左上方舔舐左上唇”**神态。

### 4. 切割特效完整生命周期（F22–F31）
- **启动初态 (F22–F23)**：开关按下，锯片高速旋转形成圆形虚影，接触点迸射第一粒火花，升腾起第一团灰白石粉；
- **深切喷发 (F24–F26)**：双手全力下压，机器微颤，碎屑射流呈现饱满抛物线，伴生橙黄火花与帝王绿矿石碎屑；
- **沉降与断开 (F27–F29)**：切痕深入 85% 贯通，碎屑射流随重力向下坠落桌面，并在 F29 彻底切透；
- **关机收尾 (F30–F31)**：左手拨回开关，电机减速，飞扬粉尘缓缓落在桌面上，振动消退，Flork 舌头收回，五官放松。

### 5. 翻转展示与星芒辉光（F34–F37, F39–F40）
- **惊喜翻转 (F34–F35)**：取出原石后，Flork 眼睛睁大露出惊喜神情，双手将石头向镜头方向翻转，帝王绿开窗切面完整正对观众；
- **星芒演变 (F37–F40)**：
  - F37：翠绿切面内部透光荧起，出现十字微弱闪光；
  - F38：璀璨 4 角星芒（13px 宽）爆发，伴生环形光晕与双点细芒，Flork 露出得意微笑（^ ^）；
  - F39：星芒旋转 45 度收缩为菱形微光（5px）；
  - F40：星芒收敛为温润恒定高光，Flork 展露温和欣慰笑容直视玩家，形成稳定收尾姿态，为无缝衔接回 Idle 待机打下完美基础。

---

## 四、Godot 引擎接入规范 (Phase A2 准备)

虽然本阶段尚未编写 Godot 引擎代码，但资产规格已完全满足 Godot 4.x 的标准化导入要求：

1. **SpriteFrames 一键导入**：
   - 使用 `spritesheets/stone_cutting_sheet.png`；
   - 在 Godot 的 `SpriteFrames` 面板选择 **Add Frames from Sprite Sheet**，填入 `Horizontal = 8, Vertical = 5`，点击 **Select All (40)** 即可完成切片；
2. **时间轴配置**：
   - 动画名称：`stone_cutting`
   - 默认帧率：8 FPS
   - 循环模式：`Loop = Off`（Oneshot）
   - 特殊帧停留：可在 AnimationPlayer 中将 F13（砸桌）、F21/F26（专注）、F38（高光）与 F40（收尾）的关键帧时间按 `timeline.json` 中的 `duration_ms` 适当加权。

---

> [!NOTE]
> **已完成 Phase A1 全部 40 帧制作并就绪**。
> 请审阅 [`STORYBOARD_40_FRAMES.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/animations/stone_cutting/previews/STORYBOARD_40_FRAMES.png) 与 [`STONE_CUTTING_FULL_PREVIEW.gif`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/animations/stone_cutting/previews/STONE_CUTTING_FULL_PREVIEW.gif)。
> 验收通过后，我们将按计划进入 **Phase A2：正式接入 Godot 进行动画播放与状态验证**。
