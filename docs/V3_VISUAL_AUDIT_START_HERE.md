# Flork V3 逐帧动画视觉审计与绘制源码审查记录（历史归档）

> **状态标记：** `HISTORICAL ARCHIVE（历史审计记录）` — 当前 V3 状态：`FROZEN / ACCEPTED / MAIN`  
> **醒目状态说明：** **V3 视觉修复已全部完成并通过人工验收（PR #1 已合入 `main`，合并提交 `0819603`）。本文下方记录的缺陷清单属于修复前的历史审计记录，不再代表当前版本状态。当前正式验收依据请以 [`docs/STONE_CUTTING_V3_VISUAL_QA_REPORT.md`](STONE_CUTTING_V3_VISUAL_QA_REPORT.md) 与冻结基线手册 [`docs/animation/FROZEN_ANIMATION_BASELINES.md`](animation/FROZEN_ANIMATION_BASELINES.md) 为准。**

---

## 一、修复前后结果速览（历史审计闭环）

| 审计维度 | 修复前历史缺陷（2026-11-15 初版） | 修复后最终定稿（PR #1 / `0819603`） | 闭环状态 |
|---|---|---|---|
| **嘴部物理结构** | 硬编码浅 V 楔口（`yelling` 仅 `x=94`、`talking` 仅 `x=104`），闭嘴表情无保护，吐舌 `focus_lick` 不自然 | 抽出统一深嘴腔引擎 `draw_open_mouth_expression()`（`yelling=70`, `shocked=78`, `laughing=83`, `talking=88`, `confused=98`）；拆出 `clear_closed_mouth_face()`；**弃用吐舌 `focus_lick`，替换为闭嘴微笑 `focus_smile`**（保留 `focus_lick` 兼容别名） | **已修复并验收** |
| **身体姿态与四只手** | 原版下垂手臂未擦除导致所有动态姿态长出“四只手”；`base F17..F24` 缺失 `arm_r_pose="press_lever"` | 新增 `_strip_original_limbs()` 精确剥离动态侧原垂臂（右侧下限 `x=113` 保护深张嘴下唇）；补齐 `press_lever` 并动态追踪切石机与玉石边缘 | **已修复并验收** |
| **Z-Order 与遮挡** | 手臂画在桌后与玉石后导致玉石悬空；桌裙下残留黑色躯干底线；左脚撞左桌腿；槽内原石 2x 漏出机底；`WOW!!` 气泡遮挡 `!!!` | 重构物理 6 层 Z-Order（前景 `arms_fg` 握持道具）；分离 `legs` 与 `body` 层（`y>=160` 清零）消除桌底黑线；`FLORK_BASE_X=258` 对齐 `idle`；槽内原石 1.35x 卡槽；气泡置 `(324, 18)`、闪光置玉石左上外侧 | **已修复并验收** |
| **脚本路径与验证** | V3 脚本写死本机桌面绝对路径 `<REPO_ROOT>` | V3 相关脚本改为仓库相对路径，新增 `--targets` 选择性构建；建立 15 项自动化 QA 测试（合并前实测 15/15 PASS）与 Godot 4.7.2 无头导入验证 | **已修复并验收** |

---

## 二、历史审查对象索引（保留供审计回溯）

| 审查对象 | 对应源码 / 资源路径 | 帧数 / 规格 | 历史说明 |
|---|---|---|---|
| **V3 生成流水线主干** | [`tools/build_stone_cutting_v3.py`](../tools/build_stone_cutting_v3.py) | 188 帧生成器 | 负责渲染 `v3_base`、10 组展示分支及 `v3_return`（现已冻结，禁止直接覆盖重跑） |
| **V3 表情 Atlas 生成器** | [`tools/build_flork_expression_atlas.py`](../tools/build_flork_expression_atlas.py) | 15 表情引擎 | 负责根据权威表情逻辑生成 160×160 表情层 |
| **权威表情逻辑图** | [`references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png`](../references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png) | 1.43 MB | 官方嘴部与五官逻辑规范 |
| **Flork 矢量母版** | [`references/character/flork/flork.svg`](../references/character/flork/flork.svg) | 4,669 字节 | 原始圆润火柴人母版 |
| **V3 切石主干动作** | `assets/animations/stone_cutting_v3_base/` | 56 帧 | 抬机、落桌、放石、切割（`focus_smile`）、火花、取石序列 |
| **V3 10 组展示分支** | `assets/animations/stone_cutting_v3_showcase_*/` | 各 12 帧（共 120 帧） | 包含 `imperial_round`、`icy_slice`、`split_pair` 等 10 组差异化分支 |
| **V3 回位衔接动作** | `assets/animations/stone_cutting_v3_return/` | 12 帧 | 收机归位序列，衔接 `idle` |
| **V2 稳定参考版本** | [`tools/build_stone_cutting_v2.py`](../tools/build_stone_cutting_v2.py) | 74 帧总计 | 已验收冻结的参考分支，作为动态与层级比对基准 |

---

## 三、原始视觉缺陷与审计方法清单（历史记录，仅供参考）

> 以下内容为 2026-11-15 修复前立项时的原始审计方法与待排查问题清单，保留作为审计档案，**不再代表当前已冻结版本的缺陷状态**。

### 1. 嘴部物理结构与表情逻辑（历史排查项）
- **比对基准：** `references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png`。
- **当时待排查问题：**
  - V3 在张嘴、原专注舔唇（`focus_lick`，现已弃用并由闭嘴微笑 `focus_smile` 替代）及惊讶表情转换时，嘴部连线与黑色硬描边（3px）是否存在像素破损或错位。
  - 原舌头粉红区域（`#FB7185` / `#E11D48`）锚点问题（注：最终方案已全面移除吐舌设计，改为闭嘴微笑 `focus_smile`）。

### 2. 人物比例与身体姿态连续性（历史排查项）
- **规格基准：** **C-strict 160×160 规格，3px 纯黑外轮廓硬描边**。
- **当时待排查问题：**
  - 在第 15~35 帧抱石与下刀过程中，身体的蹲伏（`crouch_y`）和倾角（`tilt_deg`）计算是否存在帧间突变（抖动感）。
  - 双手手部（2px 三指）与原石边缘接触时，是否有手指缺失、四只手重影或漂移现象。

### 3. 空间层级（Z-Order）与遮挡逻辑（历史排查项）
- **当时待排查问题：**
  - 木桌（`scene_table_wood.png`）、桌布、切石机（`prop_stone_cutter.png`）、原石与 Flork 手臂的前后遮挡顺序。
  - 特效层（石粉尘 `fx_stone_dust.png`、绿色火花 `fx_green_sparkle.png`）在下刀瞬间是否正确覆盖在刀刃与石料交界处，是否存在穿模。

### 4. 帧间连续性与时间轴权重（历史排查项）
- **当时待排查问题：**
  - 各帧时长（`duration_ms`）设置是否合理，快慢节奏是否符合真实切石的“蓄力-快速下刀-持续摩擦-收刀展示”物理手感。
  - 展示分支（Showcase）切石完成后的石料与气泡对话框（`dialogue_bubbles`）弹出是否自然、是否遮挡表情符号。

---

## 四、历史环境与冻结准则备忘

- **Python 依赖：** 见 `tools/requirements.txt`（Pillow, numpy, scipy）。
- **历史路径说明：** 初版脚本曾硬编码 `ROOT = Path(r"<REPO_ROOT>")`，V3 相关脚本已在 PR #1 中全部改为仓库相对路径；历史冻结脚本 `tools/build_stone_cutting_v2.py` 保持原状不动。
- **冻结准则：** Stone Cutting V3 现已正式冻结，**严禁未经新版本规划直接重跑脚本覆盖现存 188 帧动画与 12 个 `manifest.json`**。
