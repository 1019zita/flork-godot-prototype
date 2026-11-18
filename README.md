# Flork-Godot-Prototype

Flork 像素桌宠独立 **Godot 4.7.2-stable (GDScript)** Windows 桌面宠物主工程。

本工程为 Flork 桌宠的**唯一正式开发主线**与动画研发平台，已完成数据驱动动画注册系统、像素级鼠标穿透、透明无边框置顶窗口、非均匀帧时长控制、深嘴腔表情体系与完整切石动作链路流转。

> **当前项目状态**
> - **Stone Cutting V3**：`FROZEN / ACCEPTED / MAIN`（已通过 PR #1 合并进入 `main`，合并提交 `0819603`）
> - **下一阶段方向**：`NEXT: NEW ACTION GROUPS`（切石 V3 作为稳定基线冻结保留，后续聚焦全新动作组开发）

---

## 核心规格与角色规范

- **正式角色规格：** **C-strict 160×160 规格，3px 纯黑离散硬描边（#18181B），白色体态填充（#FFFFFF / #E5EAF1），2px 三指手，硬 Alpha `{0, 255}`**。
  - **嘴部与表情逻辑**：严格遵循 `Mouth = Head Opening`（嘴是头部轮廓切出的实体开口；大喊 `yelling` 深达 `inner_tip_x = 70`，与闭嘴口缝左端 `x ≈ 66` 深度呼应）；专注切石状态已采用闭嘴微笑 **`focus_smile`**（替代已弃用的吐舌版本 `focus_lick`）。详见 [`docs/FLORK_FACE_AND_MOUTH_GUIDE.md`](docs/FLORK_FACE_AND_MOUTH_GUIDE.md)。
  - *注：早期 Phase A0 实验过程曾讨论过 144px 备选方案，最终已裁定采用 C-strict 160px 重绘方案作为唯一正式冻结规范，历史 144px 结论不再有效。*

---

## 动画版本状态与冻结基线

| 动作组 / 系列 | 构成与帧数 | 状态 | 备注 |
|---|---|---|---|
| **`idle`** | 10 帧无缝循环待机 | **FROZEN / ACCEPTED** | 原始 G0/G2 冻结基线，禁止修改 |
| **`stone_cutting`（G0/G2 初版）** | `stone_cutting` + `stone_showcase` + `stone_cutting_return` | **FROZEN / ACCEPTED** | 历史冻结基线，禁止修改 |
| **`stone_cutting_v2` 系列** | 32 帧 Base + 5 组 Showcase（各 7 帧）+ 7 帧 Return（共 74 帧） | **FROZEN / ACCEPTED** | 已验收稳定参考版本，禁止修改 |
| **`stone_cutting_v3` 系列** | **56 帧 Base + 10 组 Showcase（各 12 帧，共 120 帧）+ 12 帧 Return，总计 188 帧** | **FROZEN / ACCEPTED / MAIN** | PR #1 已合入 `main`（`0819603`）；Godot 加权随机抽样；自动动作链路 `Base → Showcase → Return → Idle`（单次 80 帧 / 13.07s）；自动化 QA 报告记录 **15/15 PASS** |
| **新动作组（待规划/开发）** | 见 `docs/NEW_SESSION_HANDOFF.md` | **NEXT: NEW ACTION GROUPS** | 尚未开发；必须在独立目录/分支推进，严禁影响现有切石动画 |

> **冻结保护规则**：`stone_cutting_v3` 及其前代基线（V2、G0/G2、`idle`、`assets/characters/locked/`）均已正式冻结。**后续如需升级或调整，只允许通过新版本目录或独立开发分支进行，不得直接覆盖已冻结资产。**

### 核心文档索引

- **冻结基线与 SHA-256 校验手册**：[`docs/animation/FROZEN_ANIMATION_BASELINES.md`](docs/animation/FROZEN_ANIMATION_BASELINES.md)
- **V3 最终视觉验收与 QA 报告**：[`docs/STONE_CUTTING_V3_VISUAL_QA_REPORT.md`](docs/STONE_CUTTING_V3_VISUAL_QA_REPORT.md)
- **V3 总体架构与分支说明**：[`docs/STONE_CUTTING_V3_REPORT.md`](docs/STONE_CUTTING_V3_REPORT.md)
- **面部与嘴部物理逻辑规范**：[`docs/FLORK_FACE_AND_MOUTH_GUIDE.md`](docs/FLORK_FACE_AND_MOUTH_GUIDE.md)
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
