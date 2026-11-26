# Flork Desktop Pet — Stone Cutting V3 总体架构与最终定稿说明

> **当前正式状态**：`FROZEN / ACCEPTED / MAIN`（PR #1 已合入 `main`，合并提交 `0819603`）  
> **初版交付时间**：2026-11-15 21:20 · **最终视觉收尾与冻结时间**：2026-11-18  
> **正式验收与 QA 报告**：[`docs/STONE_CUTTING_V3_VISUAL_QA_REPORT.md`](STONE_CUTTING_V3_VISUAL_QA_REPORT.md)  
> **冻结基线与 SHA-256 清单**：[`docs/animation/FROZEN_ANIMATION_BASELINES.md`](animation/FROZEN_ANIMATION_BASELINES.md)  
> **下一阶段方向**：`NEXT: NEW ACTION GROUPS`

**执行原则**：在严格保留已有冻结资产、Godot G2 架构及 Stone Cutting V2 的前提下，完成切石动作组 V3 全面升级重绘与视觉收尾。全套资产独立建构，不覆盖旧版，严守硬 Alpha 与像素规范。

---

## 一、交付物核心索引（均采用仓库相对路径）

### 1. 核心验收文档与图谱
- **权威嘴部逻辑镜像**：[`references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png`](../references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png)
- **面部与嘴部规范指南**：[`docs/FLORK_FACE_AND_MOUTH_GUIDE.md`](FLORK_FACE_AND_MOUTH_GUIDE.md)
- **15 大表情高清图谱（含 `focus_smile`）**：[`references/character/flork/FLORK_EXPRESSION_ATLAS.png`](../references/character/flork/FLORK_EXPRESSION_ATLAS.png)
- **嘴部深度等级验收对照图**：[`docs/FLORK_MOUTH_DEPTH_COMPARISON.png`](FLORK_MOUTH_DEPTH_COMPARISON.png)
- **10 大玉石结果资产图谱**：[`docs/screenshots/v3/JADE_RESULT_ASSET_CATALOG.png`](screenshots/v3/JADE_RESULT_ASSET_CATALOG.png)
- **10 大分支资产映射说明**：[`docs/JADE_RESULT_MAPPING.md`](JADE_RESULT_MAPPING.md)
- **Base 56 帧全量故事板**：[`docs/screenshots/v3/stone_cutting_v3_storyboard.png`](screenshots/v3/stone_cutting_v3_storyboard.png)
- **Showcase 10 分支总览图**：[`docs/screenshots/v3/stone_cutting_v3_branch_overview.png`](screenshots/v3/stone_cutting_v3_branch_overview.png)
- **分支状态流转架构图**：[`docs/screenshots/v3/stone_cutting_v3_branch_flow.png`](screenshots/v3/stone_cutting_v3_branch_flow.png)
- **完整 80 帧连贯演示 GIF**：[`docs/screenshots/v3/stone_cutting_v3_preview.gif`](screenshots/v3/stone_cutting_v3_preview.gif)

### 2. 冻结动画资产目录（12 个目录，共计 188 张独立 PNG，严禁直接覆盖）
- **共享主动作 (56 帧 / 8,400 ms)**：[`assets/animations/stone_cutting_v3_base/manifest.json`](../assets/animations/stone_cutting_v3_base/manifest.json) · [`preview.gif`](../assets/animations/stone_cutting_v3_base/preview.gif)
- **10 个独立展示分支 (各 12 帧 / 2,510 ms，共 120 帧)**：
  1. [`stone_cutting_v3_showcase_imperial_round`](../assets/animations/stone_cutting_v3_showcase_imperial_round/manifest.json)（帝王绿精品明料 / `happy`）
  2. [`stone_cutting_v3_showcase_icy_slice`](../assets/animations/stone_cutting_v3_showcase_icy_slice/manifest.json)（高冰飘花薄切片 / `smug`）
  3. [`stone_cutting_v3_showcase_split_pair`](../assets/animations/stone_cutting_v3_showcase_split_pair/manifest.json)（对半满绿双切块 / `laughing`）
  4. [`stone_cutting_v3_showcase_windowed_good`](../assets/animations/stone_cutting_v3_showcase_windowed_good/manifest.json)（开窗见绿俏色石 / `talking`）
  5. [`stone_cutting_v3_showcase_dud_plain`](../assets/animations/stone_cutting_v3_showcase_dud_plain/manifest.json)（白灰普通废石料 / `disappointed`）
  6. [`stone_cutting_v3_showcase_white_mist_jade`](../assets/animations/stone_cutting_v3_showcase_white_mist_jade/manifest.json)（白雾半透温润玉 / `neutral_closed`）
  7. [`stone_cutting_v3_showcase_spring_floating_flower`](../assets/animations/stone_cutting_v3_showcase_spring_floating_flower/manifest.json)（春彩飘花方料 / `happy`）
  8. [`stone_cutting_v3_showcase_deep_oldmine`](../assets/animations/stone_cutting_v3_showcase_deep_oldmine/manifest.json)（深色老坑浓绿料 / `smug`）
  9. [`stone_cutting_v3_showcase_multifacet_prism`](../assets/animations/stone_cutting_v3_showcase_multifacet_prism/manifest.json)（多面几何棱晶料 / `shocked`）
  10. [`stone_cutting_v3_showcase_cracked_mixed`](../assets/animations/stone_cutting_v3_showcase_cracked_mixed/manifest.json)（裂纹杂色瑕疵料 / `worried`）
- **共享归位动作 (12 帧 / 2,160 ms)**：[`assets/animations/stone_cutting_v3_return/manifest.json`](../assets/animations/stone_cutting_v3_return/manifest.json) · [`preview.gif`](../assets/animations/stone_cutting_v3_return/preview.gif)

### 3. Godot 核心控制脚本
- [`scripts/animation_controller.gd`](../scripts/animation_controller.gd)：维护 10 分支权重表 `SHOWCASE_V3_DEFAULT_WEIGHTS`、`trigger_stone_cutting_v3()`、`sample_stone_cutting_v3_showcase()`、`set_debug_fixed_showcase_v3()` 及状态机自动衔接。
- [`scripts/animation_registry.gd`](../scripts/animation_registry.gd)：通用数据驱动注册与 `result_meta` 动态透传。

---

## 二、最终定稿实现与历史初版方案的区别

> **演进说明**：2026-11-15 完成的 V3 初版搭建了 56+12+12 帧框架与 10 分支 Godot 抽样机制，但存在浅 V 嘴型、吐舌表情不自然、四只手重影、桌底躯干底黑线穿帮与 Z-Order 遮挡问题。2026-11-18 通过 PR #1（`0819603`）完成全面视觉重构与正式冻结，最终实现与历史初版的核心区别如下：

| 模块 | 2026-11-15 历史初版方案 | 2026-11-18 最终冻结定稿（当前 `main`） |
|---|---|---|
| **张嘴几何体系** | 各表情散写 3 点尖 V 折线（`yelling` 仅 `x=94`，`talking` 仅 `x=104`） | 统一深嘴腔引擎 `draw_open_mouth_expression()`，平滑 C/U 弧与下颌下沉（`yelling=70`, `shocked=78`, `laughing=83`, `talking=88`, `confused=98`） |
| **切割专注表情** | 使用吐舌舔唇 `focus_lick`（人工验收判定不自然，**已弃用**） | **正式替换为闭嘴微笑 `focus_smile`**（基于 `neutral_closed` 微弯闭合嘴线、零舌头不张口、保持 `tiny` 黑豆眼；代码层保留 `focus_lick` 作为兼容别名但输出完全一致的闭嘴微笑） |
| **渲染分层与姿态** | 整图叠画新手臂导致四只手重影；桌下残留躯干底黑线；手臂被桌/玉石遮挡 | 3 层角色分离（`legs` / `body` / `arms_fg`）+ 6 层物理 Z-Order；精准剥离动态侧旧垂臂；`FLORK_BASE_X=258` 对齐 `idle`；补齐 `arm_r_pose="press_lever"`；气泡与闪光避让表情符号 |
| **生成脚本路径** | 硬编码本机桌面绝对路径 | V3 构建工具改为仓库相对路径，支持 `--targets` 选择性构建 |

---

## 三、核心规格与动作流程（最终定稿）

1. **嘴部与面部物理逻辑正式规范化**：
   - 彻底废除任何在脸上悬浮画独立笑嘴的非标做法，严守 **Mouth = Head Opening** 公理。
   - 建立了 15 种标准与专用表情图集 `FLORK_EXPRESSION_ATLAS.png`（12 种通用标准表情 + 3 种专用表情 **`focus_smile`**、`happy`、`disappointed`）。
   - 切石专注状态统一使用闭嘴微笑 **`focus_smile`**，不张嘴、不露舌头，体现专注且胸有成竹的老板式小得意。

2. **动画时长与帧数统计（单次 80 帧 / 13.07 秒，总计 188 帧）**：
   - V2 冻结规格：Base 32 帧 + Showcase 7 帧 + Return 7 帧 = 单次 46 帧（总计 74 帧）。
   - **V3 冻结规格**：Base 56 帧（8,400 ms）+ Showcase 12 帧（2,510 ms）+ Return 12 帧（2,160 ms）= **单次完整链路 80 帧（13,070 ms / 约 13.07 秒），全套 12 个动画共 188 帧**。
   - 动作流程拆解：
     - `Base F01-F08`：从右侧双手抱起切石机平移上桌（`neutral_closed`）；
     - `Base F09-F16`：落桌受力反弹震动，桌面微沉 2px（`F11-F12` `talking`）；
     - `Base F17-F24`：左手拿取原石推入夹具，右手扶稳操作杆（`F18-F19` `confused`）；
     - `Base F25-F32`：**`focus_smile` 闭嘴微笑启动切割**，电机高频微震；
     - `Base F33-F44`：**`focus_smile` 闭嘴微笑持续下切**，石屑飞溅沉降，金绿火花迸射；
     - `Base F45-F50`：切透停机，抬起手柄，粉尘沉降（`smug` / `talking`）；
     - `Base F51-F56`：松开夹具，双手胸前托举玉石准备展示（`F54-F56` `smug`）；
     - `Showcase F01-F12`（10 组分支各 12 帧）：举起至胸前展示位（不遮挡眼睛与嘴巴），前景双手托举、专属表情与气泡特效停留后平稳放回台面；
     - `Return F01-F12`：双手重拾切石机收纳回右侧后方，双手下垂站直，末帧与 `idle` F001 水平对齐无缝衔接。

3. **10 大差异化展示分支与原石形态演进**：
   - 保留 5 种经典结果并扩充 5 种新结果，共计 10 组展示分支：`imperial_round`、`icy_slice`、`split_pair`、`windowed_good`、`dud_plain`、`white_mist_jade`、`spring_floating_flower`、`deep_oldmine`、`multifacet_prism`、`cracked_mixed`（详细映射见 [`docs/JADE_RESULT_MAPPING.md`](JADE_RESULT_MAPPING.md)）。

---

## 四、Godot 抽样与架构管理

1. **素材绘制与概率解耦**：动画帧与 `manifest.json` 不包含抽样逻辑；`result_meta` 仅描述展示元数据。
2. **Godot Controller 统一维护权重与状态机**：
   - 权威权重表在 [`scripts/animation_controller.gd`](../scripts/animation_controller.gd) 中定义（`SHOWCASE_V3_DEFAULT_WEIGHTS`，共 10 项权重合计 120.0），支持 `sample_stone_cutting_v3_showcase()`、`set_showcase_v3_weights()`、`set_debug_fixed_showcase_v3()` 与 `trigger_stone_cutting_v3()` 自动串联 `Base → Showcase → Return → Idle`。

---

## 五、历史初版与最终定稿验证摘要

1. **2026-11-15 初版 Godot 实机状态机验证（历史记录，控制器代码未改动）**：
   - 注册表总加载动画数量 `23`（旧版 4 + V2 7 + V3 12），`registry_errors = 0`；
   - 500 次加权随机抽样 10 个分支覆盖率 100%（`cracked_mixed` 70、`windowed_good` 70、`split_pair` 67、`icy_slice` 49、`dud_plain` 47、`spring_floating_flower` 47、`white_mist_jade` 45、`imperial_round` 42、`multifacet_prism` 34、`deep_oldmine` 29）；
   - `set_debug_fixed_showcase_v3("deep_oldmine")` 连续 5 次 100% 命中；
   - 单次状态流转 `["stone_cutting_v3_base", "stone_cutting_v3_showcase_*", "stone_cutting_v3_return", "idle"]` 实测严格 56 + 12 + 12 = 80 帧；动态点击穿透凸包有效。
2. **2026-11-18 PR #1 最终定稿自动化 QA 与无头验证（合入 `main` `0819603` 前实测）**：
   - 嘴部与 V3 自动化回归测试 **15 / 15 PASS**（`tests/test_flork_mouth_v4.py` 7/7 + `tests/test_stone_cutting_v3_qa.py` 8/8）；
   - Godot 4.7.2 无头导入（442 项资产 0 errors）及 `AnimationRegistry` 扫描（`total_anims=23`, `v3_anims=12`, `v3_total_frames=188`, `errors=0`）；
   - 全部 188 帧严格 `480×280` 硬 Alpha `{0, 255}`，V2 / G0 / G2 / `idle` / `locked` 资产零改动。
   - 详细分类记录（含当前文档冻结轮未复跑项声明）见 [`docs/STONE_CUTTING_V3_VISUAL_QA_REPORT.md`](STONE_CUTTING_V3_VISUAL_QA_REPORT.md)。

---

## 六、冻结后扩展与后续开发约束

- **Stone Cutting V3 现已正式冻结**，不再直接修改现有 12 个 V3 动画目录或 188 帧资产。
- 未来若需扩充切石版本，**必须新建独立版本目录（如 V4）或独立开发分支**；当前主线下一阶段目标为 **`NEXT: NEW ACTION GROUPS`**（见 [`docs/NEW_SESSION_HANDOFF.md`](NEW_SESSION_HANDOFF.md)）。
