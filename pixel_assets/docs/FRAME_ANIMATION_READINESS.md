# Flork 赌石摊桌宠 · 像素逐帧动画准入评估与后续实施指南 (Frame Animation Readiness)

> 文档路径：`pixel_assets/docs/FRAME_ANIMATION_READINESS.md`  
> 生成时间：2026-11-11  
> 状态：**已就绪（READY FOR SPRITE ANIMATION）**

---

## 1. 逐帧动画准入评估结论 (Readiness Verdict)

经过全套 44 项静态像素风资产的重绘、图层解耦与规格统一测试，结论如下：

> **评估结果：完全适合（100% READY）无缝进入逐帧动画制作阶段。**

### 核心论据与支撑条件：
1. **统一网格与锚点基线**：
   - 角色统一基于 **96×96 px** 标准精灵网格，底部站立锚点统一锁死在 `(48, 88)`，角色在任何帧切换、翻转或位移时不会产生“脚底打滑”或瞬移抖动。
   - 摊位长桌桌面高度严格固定在 `Y=32`（角色腰部），角色立于桌后时露出的胸部、头部和双臂与桌面所有道具在空间纵深上完美吻合。
2. **结构合理拆解（No Merged Layers）**：
   - 围裙已解耦出独立道具 `prop_apron.png` 与合体版 `char_flork_with_apron.png`。
   - 记号笔已拆分为 `marker_pen`（整笔）、`marker_body`（笔身）与 `marker_cap`（笔帽），完美支持“拔帽 → 画线 → 盖帽”动作。
   - 原石拆分为“完整灰皮”与“切开露绿”，两者的外轮廓底座坐标逐像素重合，切割转变瞬间无位移跳跃。
3. **极简线条优势**：
   - Flork 面部仅有极简黑点眼与单线嘴，在进行眨眼、张嘴、惊讶、沮丧等表情逐帧绘制时，每帧仅需微调 2~4 个像素即可传达极致戏剧感。
   - 2px 软面条手臂完全摆脱了骨骼反折痛点，每一帧手绘姿态都极具弹性与卡通质感（Squash & Stretch）。

---

## 2. 规划的六大核心动作序列与分帧拆解 (Animation Breakdown)

### 序列 1：佛系待机与呼吸循环 (Idle Breathing Loop)
- **基准帧数**：6~8 帧（循环播放，100ms/帧，单次循环 0.8s）
- **动作设计**：
  - Frame 1-2：正常站立（`char_flork_idle_neutral`），双肩平静。
  - Frame 3-4：吸气胸部微抬 1 px（身体 Y 轴向上拉伸 1 px，双眼随之上浮 1 px）。
  - Frame 5-6：呼气缓缓沉落 1 px，手臂末端微垂。
  - Frame 7-8：若处于等客状态，可左手持蒲扇（`prop_hand_fan`）微幅摇动 15°。

### 序列 2：手电强光看料动画 (Flashlight Inspection)
- **基准帧数**：12~14 帧
- **动作设计**：
  - Frame 1-3（掏出工具）：右手从桌下（或腰间）探出，手持 `prop_flashlight`。
  - Frame 4-6（瞄准对位）：手电筒角度由 45° 缓缓下压对准原石（`gem_raw_stone_gray`）。
  - Frame 7-9（开灯照料）：手电透镜发出白色晶亮强光，原石表面产生青绿色微弱透光投影。
  - Frame 10-12（仔细端详）：Flork 头部前倾 2 px，眨眼两次，左手摸下巴或点赞。

### 序列 3：记号笔拔帽与切线绘制 (Marker Pen & Line Marking)
- **基准帧数**：14~16 帧
- **动作设计**：
  - Frame 1-3：左手持 `prop_marker_body`，右手拔下 `prop_marker_cap` 并“啪”的一声放在桌面。
  - Frame 4-8：右手握笔尖对准原石顶部，自左向右缓慢滑动，原石上逐像素浮现出一条黑色虚线/实线记号。
  - Frame 9-12：画完收笔，满意地晃动身躯。

### 序列 4：切石机高速切割与飞屑 (Cutting Machine & Sparks)
- **基准帧数**：16~20 帧（高动态感）
- **动作设计**：
  - Frame 1-4：双手将原石推入切石机（`prop_stone_cutter`）刀盘前方。
  - Frame 5-12（剧烈震颤）：
    - 切石机锯片高速轮转（高光点以 3 帧为周期循环）。
    - 伴随 `fx_stone_dust`（碎石尘雾在左右膨胀消散）。
    - Flork 身体产生上下 1 px 的高频剧烈震颤（Screen Shake / Vibration）。
  - Frame 13-16：刀盘停转，尘埃落定。

### 序列 5：大涨出绿大喜庆祝 (Jackpot: Opened Green!)
- **基准帧数**：10~12 帧
- **动作设计**：
  - 原石瞬间转变为 `gem_raw_stone_open_green`！
  - 原石上方弹出 3 组 `fx_green_sparkle` 连续放大闪烁。
  - 头顶弹出气泡 `bubble_opened_green`。
  - Flork 双眼变为 `^ ^` 开心眯眼弧线，双手高高举起欢呼！

### 序列 6：切垮碎裂沮丧反应 (Broke: Oops Cut Failed)
- **基准帧数**：10~12 帧
- **动作设计**：
  - 原石裂开为两块灰白废料，伴随 `fx_sweat_drop`（额头汗滴滑落）。
  - 头顶浮现 `fx_dark_cloud` 并伴随淅淅沥沥的雨丝向下流动。
  - Flork 嘴巴变为向下弯曲的撇嘴，双肩垂落。
  - 气泡 `bubble_oops` 浮现。

---

## 3. 图层遮挡与深度排序规则 (Layer Z-Ordering)

在后续动画精灵组装（Sprite Assembly）或渲染引擎中，推荐严格遵循以下 6 层深度排序（由远及近）：

```
[Layer 0 - 远景背景]   : 桌面后方小板凳 (prop_small_stool)、环境背板
[Layer 1 - 角色主体]   : Flork 身体 (char_flork_*)、双腿、头部五官
[Layer 2 - 身体饰品]   : 工作围裙 (char_flork_with_apron / prop_apron)
[Layer 3 - 场景工作台] : 长桌与桌布 (scene_table_complete) —— 彻底遮挡角色下半身
[Layer 4 - 桌面物品]   : 招牌 (sign_*)、原石 (gem_*)、电子秤、切石机、托盘
[Layer 5 - 手臂与手持] : 从桌前探出的手臂 (held layers)、手电筒、记号笔、蒲扇
[Layer 6 - 前景交互层] : 对话气泡 (bubble_*)、闪光粒子 (fx_green_sparkle)、汗滴
```

---

## 4. 后续工作流实施建议 (Next Steps Workflow)

1. **第一阶段（当前交付）**：审阅本套 44 项静态像素风 PNG、总览预览板与风格规范，确认像素形象与配色满意度。
2. **第二阶段（逐帧关键帧绘制）**：
   - 优先绘制“待机呼吸”与“手电看料”两个核心动作的 6~12 帧 Sprite Strip。
   - 导出为标准水平横向拼图（Spritesheet Strip，例如 `char_flork_idle_strip_8f.png`）。
3. **第三阶段（接入引擎/轻量桌宠运行时）**：
   - 既可采用极轻量的 HTML5 Canvas / CSS Steps 帧动画方案，也可接入现有 Tauri/PixiJS 渲染管线，性能极度轻盈（单帧仅几百字节，整套动画内存占用 < 2MB）。
