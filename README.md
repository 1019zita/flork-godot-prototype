# Flork-Godot-Prototype

Flork 像素桌宠独立 **Godot 4.7.2-stable (GDScript)** Windows 桌面宠物主工程。

本工程为 Flork 桌宠的**唯一正式开发主线**与动画研发平台，已完成数据驱动动画注册系统、像素级鼠标穿透、透明无边框置顶窗口、非均匀帧时长控制、深嘴腔表情体系与完整切石动作链路流转。

> **当前项目状态**
> - **已合入 `main`（受保护权威画风与已完成基线，截至 PR #9 `7549ec0`）**：
>   - **权威画风共用 `idle` 待机动画**：`FROZEN / ACCEPTED / MAIN`（PR #8 `d31bc9d`，12 帧 / 48 层，480×280 / `4400 ms`）
>   - **Stone Cutting V3**：`FROZEN / ACCEPTED / MAIN`（PR #1 `0819603`、PR #2 `0188097`，12 目录 / 188 帧，480×280）
>   - **玉石加工系统设计（Phase J0/J1）与试点素材（Phase J2A）**：已合入 `main`（PR #3 `58a8a86`、PR #4 `20576f7`）
>   - **鉴石 J3-A 73 帧正式版**：`FROZEN / ACCEPTED / MAIN`（PR #7 `cc06841`；手动快捷键 `i` 与动态 HUD 入口，不改变默认点击触发切石 V3）
>   - **第二阶段历史资源清理（PR #9 `7549ec0`）**：解耦鉴石并迁移气泡，移除 G0/G2、V2、鉴石原型与旧角色图，收敛至 14 个受保护动作，新增 [`tools/animation/export_transition_previews.py`](tools/animation/export_transition_previews.py)。详见 [`docs/CANONICAL_ASSET_MIGRATION_PLAN.md`](docs/CANONICAL_ASSET_MIGRATION_PLAN.md)。
> - **当前 PR 分支（`feat/j2b-j3-crafting-vertical-slice`，待合并入 `main`，已通过用户实机验收）**：
>   - **新增 5 个正式动作（总注册数 14 → 19）**：`cleaning_stall`（38 帧 / `5135 ms`）与帝王绿蛋面加工垂直切片 4 动作组（`craft_decrust_trim` 30 帧、`jade_polishing` 34 帧、`craft_product_showcase` 18 帧、`craft_workbench_return` 12 帧）。
>   - **J3 运行时编排与 UI 接入**：新增 `data/jade_crafting/*.json` 静态目录、`scripts/crafting/` 运行时模块、`pet_scene.tscn` 中动态展示节点 `OverlayGemSprite`，以及右键/托盘子菜单「🪨 赌石开料 (入库模式)」与「🎒 玉料仓库与加工」。

> - **当前 4A 分支（`feat/j5a-daily-loop-actions`，待审 PR）**：
>   - **新增 4 个日常循环动作（总注册数 19 → 23）**：`idle_peek_around`（36 帧 / `K`）、`greet_customer`（38 帧 / `G`）、`idle_lean_whistle`（77 帧 / `W`）、`idle_stool_thinker`（80 帧 / `S`），新增全产品线总规划 [`docs/jade_crafting/J4_FULL_PRODUCT_LINE_PLAN.md`](docs/jade_crafting/J4_FULL_PRODUCT_LINE_PLAN.md)。

---

## 核心规格与角色规范

- **正式角色规格：** **C-strict 160×160 规格，3px 纯黑离散硬描边（#18181B），白色体态填充（#FFFFFF / #E5EAF1），2px 三指手，硬 Alpha `{0, 255}`**。
  - **嘴部与表情逻辑**：严格遵循 `Mouth = Head Opening`（嘴是头部轮廓切出的实体开口；大喊 `yelling` 深达 `inner_tip_x = 70`，与闭嘴口缝左端 `x ≈ 66` 深度呼应）；专注切石状态已采用闭嘴微笑 **`focus_smile`**（替代已弃用的吐舌版本 `focus_lick`）。详见 [`docs/FLORK_FACE_AND_MOUTH_GUIDE.md`](docs/FLORK_FACE_AND_MOUTH_GUIDE.md)。
  - *注：早期 Phase A0 实验过程曾讨论过 144px 备选方案，最终已裁定采用 C-strict 160px 重绘方案作为唯一正式冻结规范，历史 144px 结论不再有效。*

---

## 动画版本状态与冻结基线（共 23 个注册动作）

| 动作组 / 系列 | 构成与帧数 | 状态 | 备注 |
|---|---|---|---|
| **`idle`（权威画风正式版）** | **12 帧无缝循环待机（480×280，4400 ms）** | **FROZEN / ACCEPTED / MAIN** | PR #8 (`d31bc9d`) 已合入 `main`；`F001` 与 V3 Return `F012` 逐字节一致 |
| **`stone_cutting_v3` 系列（12 动作）** | **56 帧 Base + 10 组 Showcase（各 12 帧，共 120 帧）+ 12 帧 Return，总计 188 帧（480×280）** | **FROZEN / ACCEPTED / MAIN** | PR #1 (`0819603`) / PR #2 (`0188097`) 已合入 `main`；默认点击主动作链路 `Base → Showcase → Return → Idle` |
| **`stone_inspection`（鉴石 J3-A 正式版）** | **73 帧 / 584 张分层源图（480×280，A10/B8/C10/D9/E16/F20，`6 fps` / `12191 ms`）** | **FROZEN / ACCEPTED / MAIN** | PR #7 (`cc06841`) 已合入 `main`；手动快捷键 `i` 与动态 HUD 入口，不改动默认切石 V3 触发 |
| **`cleaning_stall`（清理切石台废料）** | **38 帧（480×280，`5135 ms`，`F038 == idle/F001`）** | **USER VERIFIED / PR PENDING** | `feat/j2b-j3-crafting-vertical-slice` 新增；戴手套扫除废石与碎渣 |
| **帝王绿蛋面垂直切片（4 动作）** | `craft_decrust_trim` (30 帧 / `4060 ms`)、`jade_polishing` (34 帧 / `4400 ms`)、`craft_product_showcase` (18 帧 / `2965 ms`)、`craft_workbench_return` (12 帧 / `1675 ms`)，共 94 帧 | **USER VERIFIED / PR PENDING** | 配合 `pet_scene.tscn` 中 `OverlayGemSprite` 动态展示成品 |
| **4A 日常循环（4 动作）** | `idle_peek_around` (36 帧 / `K`)、`greet_customer` (38 帧 / `G`)、`idle_lean_whistle` (77 帧 / `W`)、`idle_stool_thinker` (80 帧 / `S`)，共 231 帧 | **IN BRANCH / PENDING REVIEW** | `feat/j5a-daily-loop-actions` 新增；不含买卖与客人交互 |
| **历史 G0/G2、V2 切石与鉴石原型** | 原 `stone_cutting*`、`stone_cutting_v2_*`、`stone_inspection_preview/prototype` | **REMOVED IN PHASE 2** | 已在 PR #9 (`7549ec0`) 解耦并清理（历史版本由 Git 保留，见 `docs/CANONICAL_ASSET_MIGRATION_PLAN.md`） |
| **下一阶段规划** | 见 [`docs/jade_crafting/J4_FULL_PRODUCT_LINE_PLAN.md`](docs/jade_crafting/J4_FULL_PRODUCT_LINE_PLAN.md)（J4 加工分支 P1–P5 → 状态机串联） | **NEXT** | 必须在独立目录/分支推进，严禁影响现有受保护成品 |

> **保护与迁移规则**：`idle`、`stone_cutting_v3_*`、`stone_inspection` 与 `assets/characters/locked/` 为受保护权威基线，严禁原地改动；完整清理与依赖迁移记录见 [`docs/CANONICAL_ASSET_MIGRATION_PLAN.md`](docs/CANONICAL_ASSET_MIGRATION_PLAN.md)。

### 核心文档索引

- **权威资产画风统一与迁移清理计划**：[`docs/CANONICAL_ASSET_MIGRATION_PLAN.md`](docs/CANONICAL_ASSET_MIGRATION_PLAN.md)
- **受保护基线与 SHA-256 校验手册**：[`docs/animation/FROZEN_ANIMATION_BASELINES.md`](docs/animation/FROZEN_ANIMATION_BASELINES.md)
- **V3 最终视觉验收与 QA 报告**：[`docs/STONE_CUTTING_V3_VISUAL_QA_REPORT.md`](docs/STONE_CUTTING_V3_VISUAL_QA_REPORT.md)
- **V3 总体架构与分支说明**：[`docs/STONE_CUTTING_V3_REPORT.md`](docs/STONE_CUTTING_V3_REPORT.md)
- **面部与嘴部物理逻辑规范**：[`docs/FLORK_FACE_AND_MOUTH_GUIDE.md`](docs/FLORK_FACE_AND_MOUTH_GUIDE.md)
- **鉴石 J3-A0 特效原型报告（PR #6 已合入 `main`）**：[`docs/animations/STONE_INSPECTION_J3A0_PROTOTYPE.md`](docs/animations/STONE_INSPECTION_J3A0_PROTOTYPE.md)
- **鉴石 J3-A 73 帧正式生产说明（PR #7 已合入 `main`）**：[`docs/animations/STONE_INSPECTION_J3A_PRODUCTION.md`](docs/animations/STONE_INSPECTION_J3A_PRODUCTION.md)
- **下一阶段新动作组交接指引**：[`docs/NEW_SESSION_HANDOFF.md`](docs/NEW_SESSION_HANDOFF.md)
- **V3 历史视觉审计记录（归档）**：[`docs/V3_VISUAL_AUDIT_START_HERE.md`](docs/V3_VISUAL_AUDIT_START_HERE.md)

---

## 启动与运行方式

使用本地安装的 Godot 4.7.2-stable 运行：

```powershell
# 1. 默认模式（含底部动态可收起测试控制栏）
godot --path .

# 2. 纯净桌宠模式（隐藏底部测试栏，仅保留纯像素场景与右键/托盘菜单）
godot --path . -- --clean-pet

# 3. 启动后自动触发一次完整切石 V3 动作链演示（Base → 随机 Showcase → Return → Idle）
godot-console --path . -- --auto-cut

# 4. 导出运行时关键帧截图与穿透多边形 JSON（V3 Base/Showcase/Return、鉴石与 12 帧 Idle）
godot-console --path . -- --auto-cut --dump-frames=C:/Temp/flork_dump

# 5. 依赖全部 manifest.json 重新烘焙 SpriteFrames (.tres) 资源
godot-console --path . --headless -- --bake-frames
```

---

## 交互说明

| 操作方式 | 行为 |
|---|---|
| **左键单击** Flork / 工作台 | 触发主切石动作链路（`stone_cutting_v3`），播放期间防重复触发 |
| **左键按住拖动**（位移 > 5px） | 在桌面自由拖拽窗口位置；动作播放中可随时拖动，穿透轮廓实时动态同步 |
| **右键单击** 角色 / 工作台 | 呼出原生上下文菜单（含「🪨 赌石开料 (入库模式)」、「🎒 玉料仓库与加工」子菜单、切换动作、切换穿透模式、隐藏到托盘、重置位置等） |
| **系统托盘图标** | 位于任务栏右下角托盘区（已切换为 `flork_locked_idle.png`），支持单击显隐与右键菜单（含同款加工子菜单） |

---

## 动画与资产生成工具链 (`tools/` & `tests/`)

- Python 环境要求：Python 3.10+，依赖见 `tools/requirements.txt`（`Pillow`, `numpy`, `scipy`）。
- 玉石加工数据目录与运行时模块：[`data/jade_crafting/`](data/jade_crafting/)、`[`scripts/crafting/`](scripts/crafting/)`。
- 自动化 QA 回归入口：
  - 全量 Python + Godot 无头测试（40 项）：`python -m unittest discover -s tests -p "test_*.py" -v`
  - Godot 无头编排套件（`TC-01 ~ TC-18`）：`godot-console --headless --path . --script res://tests/gdunit_crafting_suite.gd`
- 离线完整帧序衔接预览导出：
  - `python tools/animation/export_transition_previews.py`
- **工具路径与冻结提醒：**
  - 保留的工具模块均使用仓库相对路径，不再依赖已清理的 G0/G2、V2 与鉴石原型目录；鉴石正式生成器的公共锚点与绘图辅助已抽入 `tools/animation/stone_inspection_common.py`。
  - **严禁盲目重跑生成脚本直接覆写受保护的 `idle` / `stone_cutting_v3_*` / `stone_inspection` 正式资产帧（验证重生成请使用 `--out-dir` 隔离临时目录）。**
