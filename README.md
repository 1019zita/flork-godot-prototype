# Flork-Godot-Prototype

Flork 像素桌宠独立 **Godot 4.7.2-stable (GDScript)** Windows 桌面宠物主工程。

本工程为 Flork 桌宠的**唯一正式开发主线**与动画研发平台，已完成数据驱动动画注册系统、像素级鼠标穿透、透明无边框置顶窗口、非均匀帧时长控制、深嘴腔表情体系与完整切石动作链路流转。

> **当前项目状态**
> - **已合入 `main`（受保护权威画风与已完成阶段，截至 `cc06841`）**：
>   - **Stone Cutting V3**：`FROZEN / ACCEPTED / MAIN`（PR #1 `0819603`、PR #2 `0188097`，12 目录 / 188 帧，480×280）
>   - **玉石加工系统设计（Phase J0/J1）与试点素材（Phase J2A）**：已合入 `main`（PR #3 `58a8a86`、PR #4 `20576f7`）
>   - **鉴石原型（PR #5 / PR #6）与 J3-A 73 帧正式版（PR #7）**：已验收并合入 `main`（PR #5 `a8d118c`、PR #6 `c92e804`、PR #7 `cc06841`；手动快捷键 `i` 与动态 HUD 入口，不改变默认点击触发切石 V3）
> - **当前 PR（`feat/shared-animation-refresh`）已实现（待视觉验收／尚未合入 `main`）**：
>   - **共用 `idle` 待机动画权威画风重制**：按切石 V3 与鉴石正式版统一为 `480×280` 成品画布（12 帧 / `4400 ms`），原地替换运行时 `idle` 并补齐资产迁移清理计划 [`docs/CANONICAL_ASSET_MIGRATION_PLAN.md`](docs/CANONICAL_ASSET_MIGRATION_PLAN.md)。

---

## 核心规格与角色规范

- **正式角色规格：** **C-strict 160×160 规格，3px 纯黑离散硬描边（#18181B），白色体态填充（#FFFFFF / #E5EAF1），2px 三指手，硬 Alpha `{0, 255}`**。
  - **嘴部与表情逻辑**：严格遵循 `Mouth = Head Opening`（嘴是头部轮廓切出的实体开口；大喊 `yelling` 深达 `inner_tip_x = 70`，与闭嘴口缝左端 `x ≈ 66` 深度呼应）；专注切石状态已采用闭嘴微笑 **`focus_smile`**（替代已弃用的吐舌版本 `focus_lick`）。详见 [`docs/FLORK_FACE_AND_MOUTH_GUIDE.md`](docs/FLORK_FACE_AND_MOUTH_GUIDE.md)。
  - *注：早期 Phase A0 实验过程曾讨论过 144px 备选方案，最终已裁定采用 C-strict 160px 重绘方案作为唯一正式冻结规范，历史 144px 结论不再有效。*

---

## 动画版本状态与冻结基线

| 动作组 / 系列 | 构成与帧数 | 状态 | 备注 |
|---|---|---|---|
| **`idle`（权威画风新版）** | **12 帧无缝循环待机（480×280，4400 ms）** | **REFRESHED IN PR（待验收）** | 本轮（`feat/shared-animation-refresh`）按切石 V3 与鉴石正式版重制并原地替换旧 240×140 Idle；`F001` 与 V3 Return `F012` 逐字节一致 |
| **`stone_cutting`（G0/G2 初版）** | `stone_cutting` + `stone_showcase` + `stone_cutting_return` | **DEPRECATED / PENDING CLEANUP** | 已由切石 V3 替代，下一轮解耦清理（见 `docs/CANONICAL_ASSET_MIGRATION_PLAN.md`） |
| **`stone_cutting_v2` 系列** | 32 帧 Base + 5 组 Showcase（各 7 帧）+ 7 帧 Return（共 74 帧） | **DEPRECATED / PENDING CLEANUP** | 已由切石 V3 替代，下一轮解耦清理（见 `docs/CANONICAL_ASSET_MIGRATION_PLAN.md`） |
| **`stone_cutting_v3` 系列** | **56 帧 Base + 10 组 Showcase（各 12 帧，共 120 帧）+ 12 帧 Return，总计 188 帧（480×280）** | **FROZEN / ACCEPTED / MAIN** | PR #1 (`0819603`) / PR #2 (`0188097`) 已合入 `main`；权威主画风基线之一；自动动作链路 `Base → Showcase → Return → Idle` |
| **`stone_inspection`（鉴石 J3-A 正式版）** | **73 帧 / 584 张分层源图（480×280，A10/B8/C10/D9/E16/F20，`6 fps` / `12191 ms`）** | **FROZEN / ACCEPTED / MAIN** | PR #7 (`cc06841`) 已合入 `main`；权威主画风基线之一；手动快捷键 `i` 与动态 HUD 入口，不改动默认切石 V3 触发 |
| **其余新动作组（待规划/开发）** | 见 `docs/NEW_SESSION_HANDOFF.md`（`jade_polishing`、`greet_customer`、`celebrate_sale`、`cleaning_stall`） | **NEXT: NEW ACTION GROUPS** | 尚未开发；必须在独立目录/分支推进，严禁影响现有受保护成品 |

> **保护与迁移规则**：`stone_cutting_v3`、`stone_inspection` 与 `assets/characters/locked/` 为受保护权威基线，严禁原地改动；旧 G0/G2、V2 与历史原型清理顺序见 [`docs/CANONICAL_ASSET_MIGRATION_PLAN.md`](docs/CANONICAL_ASSET_MIGRATION_PLAN.md)。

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

# 3. 启动后自动触发一次完整动作链演示（切石 → 展示 → 归位 → Idle）
godot-console --path . -- --auto-cut

# 4. 依赖全部 manifest.json 重新烘焙 SpriteFrames (.tres) 资源
godot-console --path . --headless -- --bake-frames
```

---

## 交互说明

| 操作方式 | 行为 |
|---|---|
| **左键单击** Flork / 工作台 | 触发主切石动作链路（默认优先 `stone_cutting_v3`），播放期间防重复触发 |
| **左键按住拖动**（位移 > 5px） | 在桌面自由拖拽窗口位置；动作播放中可随时拖动，穿透轮廓实时动态同步 |
| **右键单击** 角色 / 工作台 | 呼出原生上下文菜单（切换动作、切换穿透模式、隐藏到托盘、重置位置等） |
| **系统托盘图标** | 位于任务栏右下角托盘区，支持单击呼出菜单与恢复显示 |

---

## 动画与资产生成工具链 (`tools/` & `tests/`)

- Python 环境要求：Python 3.10+，依赖见 `tools/requirements.txt`（`Pillow`, `numpy`, `scipy`）。
- 自动化 QA 回归入口：
  - `python -m unittest tests/test_flork_mouth_v4.py tests/test_stone_cutting_v3_qa.py -v`（合并前实测 15/15 PASS）。
- **工具路径与冻结提醒：**
  - V3 生成工具（`tools/build_flork_expression_atlas.py`、`tools/build_stone_cutting_v3.py`、`tools/build_v3_branch_flow.py`）已重构为仓库相对路径，并保留系统字体（`Windows 系统字体 msyh.ttc`）回退逻辑；已冻结的历史脚本（如 `tools/build_stone_cutting_v2.py`、`tools/verify_baseline.py`）按冻结原则保持原状。
  - **严禁盲目重跑任何生成脚本去覆盖已冻结的 V2 / V3 / G0 / G2 / Idle 动画帧。**
