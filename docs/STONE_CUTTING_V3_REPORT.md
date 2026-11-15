# Flork Desktop Pet — Stone Cutting V3 全面升级交付验收报告

**交付时间**：2026-11-15 21:20  
**执行原则**：在严格保留已有冻结资产、Godot G2 架构及 Stone Cutting V2 的前提下，完成切石动作组 V3 全面升级重绘。全套资产独立建构，不覆盖旧版，严守硬 Alpha 与像素规范。

---

## 一、交付物核心索引

### 1. 核心验收文件与高精度图谱
- **权威嘴部逻辑镜像**：[`references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png)（SHA256 字节一致镜像）
- **面部与嘴部规范指南**：[`docs/FLORK_FACE_AND_MOUTH_GUIDE.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/FLORK_FACE_AND_MOUTH_GUIDE.md)
- **15 大表情高清图谱**：[`docs/FLORK_EXPRESSION_ATLAS.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/FLORK_EXPRESSION_ATLAS.png)
- **10 大玉石结果资产图谱**：[`docs/JADE_RESULT_ASSET_CATALOG.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/JADE_RESULT_ASSET_CATALOG.png)
- **10 大分支资产映射说明**：[`docs/JADE_RESULT_MAPPING.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/JADE_RESULT_MAPPING.md)
- **Base 56 帧全量故事板**：[`docs/STONE_CUTTING_V3_STORYBOARD.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/STONE_CUTTING_V3_STORYBOARD.png)
- **Showcase 10 分支总览图**：[`docs/STONE_CUTTING_V3_BRANCH_OVERVIEW.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/STONE_CUTTING_V3_BRANCH_OVERVIEW.png)
- **分支状态流转架构图**：[`docs/screenshots/v3/stone_cutting_v3_branch_flow.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/v3/stone_cutting_v3_branch_flow.png)
- **完整 80 帧连贯演示 GIF**：[`docs/STONE_CUTTING_V3_PREVIEW.gif`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/STONE_CUTTING_V3_PREVIEW.gif)

### 2. 动画资产目录（共计 188 张独立绘制 PNG，0 压缩失真）
- **共享主动作 (56 帧)**：[`assets/animations/stone_cutting_v3_base/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_base/manifest.json) · [preview.gif](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_base/preview.gif)
- **10 个独立展示分支 (各 12 帧，共 120 帧)**：
  1. [`stone_cutting_v3_showcase_imperial_round`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_showcase_imperial_round/manifest.json)
  2. [`stone_cutting_v3_showcase_icy_slice`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_showcase_icy_slice/manifest.json)
  3. [`stone_cutting_v3_showcase_split_pair`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_showcase_split_pair/manifest.json)
  4. [`stone_cutting_v3_showcase_windowed_good`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_showcase_windowed_good/manifest.json)
  5. [`stone_cutting_v3_showcase_dud_plain`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_showcase_dud_plain/manifest.json)
  6. [`stone_cutting_v3_showcase_white_mist_jade`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_showcase_white_mist_jade/manifest.json)
  7. [`stone_cutting_v3_showcase_spring_floating_flower`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_showcase_spring_floating_flower/manifest.json)
  8. [`stone_cutting_v3_showcase_deep_oldmine`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_showcase_deep_oldmine/manifest.json)
  9. [`stone_cutting_v3_showcase_multifacet_prism`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_showcase_multifacet_prism/manifest.json)
  10. [`stone_cutting_v3_showcase_cracked_mixed`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_showcase_cracked_mixed/manifest.json)
- **共享归位动作 (12 帧)**：[`assets/animations/stone_cutting_v3_return/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_return/manifest.json) · [preview.gif](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_v3_return/preview.gif)

### 3. Godot 核心控制脚本
- [`scripts/animation_controller.gd`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_controller.gd#L160-L290)：维护 10 分支权重表 `SHOWCASE_V3_DEFAULT_WEIGHTS`、`trigger_stone_cutting_v3()`、`sample_stone_cutting_v3_showcase()`、`set_debug_fixed_showcase_v3()` 及状态机自动衔接。
- [`scripts/animation_registry.gd`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_registry.gd#L240-L260)：通用数据驱动注册与 `result_meta` 动态透传。

---

## 二、与旧版相比的核心升级点

1. **嘴部与面部物理逻辑正式规范化（权威落地）**：
   - 彻底废除任何在脸上悬浮画独立笑嘴的非标做法。
   - 严格落实用户最新权威手稿核心硬约束：**Mouth = Head Opening**（嘴是头部右前方外轮廓切入的缺口 Notch / Cut-out）。
   - 建立了包含 12 种标准表情与 3 种专用表情（`focus_lick`、`happy`、`disappointed`）的高精度图集 `FLORK_EXPRESSION_ATLAS.png`。
   - 实现了专注舔唇（`focus_lick`）的正确结构：舌头自头部开口内部自然向外/向上探出，与缺口轮廓一体融合，彻底杜绝悬空浮贴。

2. **动画时长与帧数翻倍扩充（单次 80 帧，总帧数 188 帧）**：
   - V2 规格：Base 32 帧 + Showcase 7 帧 + Return 7 帧 = 单次 46 帧（约 7.06 秒）。
   - **V3 目标严格达成**：Base 56 帧 + Showcase 12 帧 + Return 12 帧 = **单次严格 80 帧（约 14.0 秒）**！
   - 全套逐帧重绘，绝无重复帧凑数：
     - F01-F08：从身后双手环抱切石机平移上桌；
     - F09-F16：落桌受力反弹震动，桌面微沉 2px；
     - F17-F24：拿取原石，推入夹具锁紧；
     - F25-F32：`focus_lick` 表情启动，电机微震；
     - F33-F44：剧烈下切，石屑呈抛物线飞溅沉降，金绿火花迸射；
     - F45-F50：切透停机，抬起手柄，好奇期待；
     - F51-F56：松开夹具，胸前托举玉石准备展示；
     - Showcase 各 12 帧：举起至胸口黄金展示区（确保绝不遮挡眼睛与嘴巴！），专属特写停留后平缓收手；
     - Return 12 帧：拾起切石机收纳回身后，双手下垂，身体站直，末帧与 `idle` 的 F001 像素级完全重合。

3. **展示分支扩充至 10 大差异化结果**：
   - 保留原有 5 种，扩充 5 种新结果，全部具备真实的几何形态、切口结构与材质差异：
     1. `imperial_round`（帝王绿精品）：高饱和纯正艳阳绿，规整圆切面，莹光高亮。
     2. `icy_slice`（高冰薄切片）：半透明清亮底色，天然翠绿飘花，薄切片晶莹。
     3. `split_pair`（对半双切块）：一刀剖开两半同时举起展示，满绿芯肉。
     4. `windowed_good`（开窗见绿）：厚重皮壳斜向开大窗，探出鲜艳内质。
     5. `dud_plain`（普通废料）：干白粗粝，裂纹无肉，赌垮废石，带乌云冷汗。
     6. `white_mist_jade`（白雾翡翠）：白雾浓郁细腻，半透柔润如脂。
     7. `spring_floating_flower`（春彩飘花）：淡紫春底融晕翠绿，方正牌料胚。
     8. `deep_oldmine`（深色老坑料）：老坑深墨绿浓郁厚重，胶感强烈油性足。
     9. `multifacet_prism`（多面棱体）：多切面几何立体研磨，折射强烈高光。
     10. `cracked_mixed`（裂纹杂色料）：局部有翠但深裂横贯，黑癣混杂，惋惜之作。

4. **原石到成品的连续形态逻辑**：
   - 卵石原石切出圆润明料/白雾；扁长原石切出薄切片/春彩；块状原石切出双切块/多面棱晶；皮壳深重石切出开窗/老坑/裂纹石，形态演进前后统一。

---

## 三、Godot 抽样与架构管理

1. **素材绘制与概率完全解耦**：
   - 动画帧与 manifest 不包含任何抽样逻辑或硬编码概率。
   - manifest 的 `result_meta` 仅作为展示属性字典（包含 `result_id`、`display_name`、`result_tier`、`material_type`、`cut_type`、`suggested_weight` 等）。

2. **Godot Controller 统一维护权重与状态机**：
   - 权威权重表在 [`animation_controller.gd`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_controller.gd) 中定义：
     ```gdscript
     const SHOWCASE_V3_DEFAULT_WEIGHTS: Dictionary = {
         "stone_cutting_v3_showcase_imperial_round": 10.0,
         "stone_cutting_v3_showcase_icy_slice": 14.0,
         "stone_cutting_v3_showcase_split_pair": 14.0,
         "stone_cutting_v3_showcase_windowed_good": 16.0,
         "stone_cutting_v3_showcase_dud_plain": 12.0,
         "stone_cutting_v3_showcase_white_mist_jade": 12.0,
         "stone_cutting_v3_showcase_spring_floating_flower": 10.0,
         "stone_cutting_v3_showcase_deep_oldmine": 8.0,
         "stone_cutting_v3_showcase_multifacet_prism": 8.0,
         "stone_cutting_v3_showcase_cracked_mixed": 16.0,
     }
     ```
   - 支持动态接口：
     - `sample_stone_cutting_v3_showcase() -> String`：执行加权随机抽取。
     - `set_showcase_v3_weights(weights: Dictionary)`：支持运行时动态改权。
     - `set_debug_fixed_showcase_v3(target_id: String)`：支持固定指定分支调试。
     - `trigger_stone_cutting_v3() -> bool`：自动编排 `[base, sampled_showcase, return]` 队列。
   - 当 Base 动画在无预排队列时播放完成，状态机会在 `_on_sprite_animation_finished` 自动触发 V3 抽样无缝续接。

---

## 四、Godot 实机验证与验收结果数据

通过 Godot 4.7.2 控制台无头运行实机校验，全部指标 100% 通过：

1. **动画注册表**：
   - 总加载动画数量：**`23`**（旧版 4 + V2 7 + V3 12）。
   - 校验报错数：**`registry_errors = 0`**。
2. **抽样池与 500 次覆盖率**：
   - V3 变体池数量：严格为 **10**。
   - 500 次加权随机抽样统计：
     - `cracked_mixed`: 70 次 (14.0%)
     - `windowed_good`: 70 次 (14.0%)
     - `split_pair`: 67 次 (13.4%)
     - `icy_slice`: 49 次 (9.8%)
     - `dud_plain`: 47 次 (9.4%)
     - `spring_floating_flower`: 47 次 (9.4%)
     - `white_mist_jade`: 45 次 (9.0%)
     - `imperial_round`: 42 次 (8.4%)
     - `multifacet_prism`: 34 次 (6.8%)
     - `deep_oldmine`: 29 次 (5.8%)
     - **10 个分支覆盖率 100%！**
3. **固定调试分支测试**：
   - 调用 `set_debug_fixed_showcase_v3("deep_oldmine")`，连续 5 次抽样 100% 命中该分支。
4. **运行时时序与帧数跑通测试**：
   - 触发 `trigger_stone_cutting_v3()` 实机状态流转：
     `["stone_cutting_v3_base", "stone_cutting_v3_showcase_cracked_mixed", "stone_cutting_v3_return", "idle"]`
   - 实测实机推进帧数：
     - `stone_cutting_v3_base`：**56 帧**
     - `stone_cutting_v3_showcase_*`：**12 帧**
     - `stone_cutting_v3_return`：**12 帧**
     - **单次完整执行严格为 56 + 12 + 12 = 80 帧！**
5. **动态点击穿透凸包 (Convex Hull)**：
   - 12 个 V3 动画全部生成有效凸包（顶点数 15~22），水平跨度精确适配演员区域（`x ∈ [32, 450], y ∈ [19, 235]`），点击交互无裁切。
6. **硬 Alpha 与导出规则**：
   - 188 帧新 PNG 经逐像素检查，`bad_alpha_frames = 0`（所有像素 `alpha ∈ {0, 255}`）。
   - 188 个 `.import` 均为 `compress/mode=0`、`mipmaps/generate=false`。
7. **向后兼容性**：
   - 旧版 `stone_cutting` 及 `stone_cutting_v2` 动画目录、清单与帧文件保持原样，零修改，零覆盖。

---

## 五、后续增加新结果变体的接入指南

若未来需要扩充至第 11、12 个结果，仅需执行以下两步：
1. **美术层**：在 `assets/animations/` 下新建 `stone_cutting_v3_showcase_<new_id>/` 目录，放置 12 帧 `[480, 280]` 序列帧（末尾收敛至双手落回桌面姿态）与 `manifest.json`（设置 `"on_complete": "stone_cutting_v3_return"` 并填写 `result_meta`）。
2. **Godot 层**：Godot 控制器的 `get_showcase_v3_pool()` 会自动按 `stone_cutting_v3_showcase_` 前缀检索新动画；在 `SHOWCASE_V3_DEFAULT_WEIGHTS` 字典中添加对应的默认权重，即可完成接入，无需修改底层状态机。
