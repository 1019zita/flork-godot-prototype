# Flork 权威资产画风统一与迁移清理计划（`CANONICAL_ASSET_MIGRATION_PLAN`）

> **文档定位**：本文件是 `1019zita/flork-godot-prototype` 从历史多代画风（G0/G2 240×140、V2、早期预览原型）向当前权威画风统一及第二阶段系统清理的**唯一单一事实记录**。后续维护直接沿用并更新本表，不再增设重复审计报告。
> **阶段进展**：
> - **第一阶段（PR #8，`feat/shared-animation-refresh`，已合并至 `origin/main` `d31bc9d`）**：按权威画风原地重制共用 `idle`（480×280，12 帧 / `4400 ms`）。
> - **第二阶段（本分支 `chore/remove-superseded-assets`）**：先解耦鉴石生成器并隔离验证 73/73 成品帧与 584/584 分层源图逐字节一致，再清理 G0/G2、V2、鉴石原型、旧角色图及重复预览，同步清理运行时旧分支、迁移 `--auto-cut` / `--dump-frames=` 至 V3，并提交按 `manifest.json` 完整导出的离线 1× 衔接预览工具与更新 GIF。

---

## 一、权威画风基准（Canonical Style Baseline）

全项目以以下三套**已验收并合入 `main` 的正式成品**为唯一受保护画风与空间标准（共 **14 个**注册动画）：

1. **新版共用待机 `idle`**（`assets/animations/idle/`，12 帧 / 48 层，480×280，PR #8 `d31bc9d`）
2. **切石 V3 全套动作**（`assets/animations/stone_cutting_v3_*`，12 目录 / 188 帧，480×280，PR #1 `0819603` / PR #2 `0188097`）
3. **鉴石 J3-A 正式生产版**（`assets/animations/stone_inspection/`，73 帧 / 584 张分层源图，480×280，PR #7 `cc06841`）

### 统一技术规格

| 维度 | 权威规格 |
|---|---|
| 成品画布与逻辑尺寸 | `canvas_size: [480, 280]`、`logical_size: [480, 280]`（运行时 `sprite.scale = Vector2(1, 1)`，无 2×/1× 缩放跳变） |
| 像素与透明通道 | 纯离散像素风、最近邻采样（`NEAREST`）、硬二值 Alpha `{0, 255}`、Godot `.import` 强制 `compress/mode=0` 与 `mipmaps/generate=false` |
| 角色基准与表情引擎 | C-strict `160×160` 母版（`assets/characters/locked/flork_locked_idle.png`），3px 纯黑描边 `#18181B`、纯白主体 `#FFFFFF`、`Mouth = Head Opening` 深嘴腔与闭嘴口缝规则 |
| 场景空间锚点（480×280） | `TABLE_POS=(152, 88)`（2× 木桌+桌布）、`STOOL_POS=(382, 142)`（2× 矮凳）、`SIGN_POS=(34, 174)`（`BROWSE FREELY!` 立牌）、`FLORK_BASE_X=258`、`FLORK_FEET_Y=212`、`FLORK_SCALE=1.42`、`TORSO_CLIP_Y=160` |
| 图层 Z-Order | 1. 矮凳 → 2. 桌后双腿（`y>=114` 独立层）→ 3. 桌后躯干头（裁切至 `y<160`）→ 4. 桌/桌布/立牌 → 5. 桌面道具 → 6. 前景手臂/特效 |

---

## 二、第二阶段前置解耦与依赖迁移记录

在删除任何历史原型前，已按以下顺序完成全部前置解耦与验证：

1. **鉴石正式生成器解耦**：
   - 将原 `tools/animation/generate_stone_inspection_key_poses.py` 中仍被正式生成器复用的实测锚点、测量函数、手臂/握持绘制及空心放大镜派生逻辑抽入正式公共模块 [`tools/animation/stone_inspection_common.py`](../tools/animation/stone_inspection_common.py)。
   - 将 `"PROMISING?"` 气泡从待删目录迁入正式资产路径 [`assets/dialogue_bubbles/bubble_preliminary_look.png`](../assets/dialogue_bubbles/bubble_preliminary_look.png)（附 Godot 无损 `.import`）。
   - 更新 [`tools/animation/generate_stone_inspection_j3a_production.py`](../tools/animation/generate_stone_inspection_j3a_production.py)：改导 `stone_inspection_common`，支持 `--out-dir` / `--preview-dir` / `--skip-previews`，将 `idle_handoff` 校验改为直接比对 `F073 == F001` 及与正式 `idle/F001.png` 的非原石区域逐像素一致，将隔离校验改为校验不触碰 `idle` / `stone_cutting_v3_*`，并清理 `write_manifest()` 及 `assets/animations/stone_inspection/manifest.json` 中已废弃的 `j3a_prototype_ref` 字段（未改动帧表、时长、事件与触发契约）。
   - **隔离临时目录验证**：删除原型前在隔离临时目录重跑正式生成器，内置 **24/24 PASS**，**73/73 张成品帧**与 **584/584 张分层源图**与本轮起点 SHA-256 逐字节一致。
2. **应用与系统托盘图标替换**：
   - 将 `project.godot`（`config/icon`）与 `scripts/pet_window.gd`（Windows 托盘图标）由旧 Phase A0 `res://assets/characters/char_flork_idle_neutral.png` 替换为当前 C-strict 母版 `res://assets/characters/locked/flork_locked_idle.png`，再删除全部 6 张旧 `char_flork_*.png`（及 `.import`）。
3. **运行时旧分支清理与 CLI 迁移**：
   - 移除 `scripts/animation_controller.gd`、`scripts/animation_registry.gd`、`scripts/interaction_controller.gd`、`scripts/pet_window.gd` 中所有 G0/G2（`stone_cutting` / `stone_showcase` / `stone_cutting_return`）与 V2（`stone_cutting_v2_*`）的抽样、回退、状态映射、穿透特判及旧日志/导出分支，并将默认逻辑画布缩放基线统一为 `480×280`（`1×`）。
   - 将 `scripts/pet_window.gd` 的 `--auto-cut` 迁移为触发正式 `trigger_stone_cutting_v3()`，将 `--dump-frames=` 迁移为导出正式 V3（`base` / `showcase` / `return`）、`stone_inspection` 与 12 帧 `idle` 关键帧，并保持默认左键单击触发切石 V3、热键 `i` 触发鉴石、动态 HUD/菜单、拖拽与轮廓穿透完整正常。

---

## 三、全仓资产与代码清理状态总表

### 3.1 保留（Keep — 受保护权威资产与有效工具链）

| 资源 / 目录 | 类型与用途 | 保护状态与说明 |
|---|---|---|
| `assets/animations/idle/`（12 帧 + 48 层） | 受保护权威成品基线 | PR #8 已合入 `main`；本轮 PNG、分层源图与播放行为零改动 |
| `assets/animations/stone_cutting_v3_*`（12 目录 / 188 帧） | 受保护权威成品基线 | 默认主切石链路；本轮 PNG、manifest 与播放行为零改动 |
| `assets/animations/stone_inspection/`（73 帧 + 584 层） | 受保护权威成品基线 | 手动热键 `i` + HUD/菜单入口；本轮 73 帧与 584 层零改动，`manifest.json` 仅清理 `j3a_prototype_ref` |
| `assets/characters/locked/`（7 姿 `160×160`） | 正式角色母版与图标源 | 只读保护；`flork_locked_idle.png` 同步作为应用与托盘图标 |
| `assets/scene/`、`assets/props/`、`assets/gems/`、`assets/signs/`、`assets/dialogue_bubbles/`（含迁入的 `bubble_preliminary_look.png`）、`assets/effects/`、`assets/fonts/` | 正式静态素材库 | 完整保留，原有文件零改动 |
| `assets/crafting/`（12 件）、`tools/jade_crafting/generate_j2a_assets.py`、`docs/jade_crafting/` | J0/J1/J2-A 玉石加工设计与试点资产 | 完整保留 |
| `references/character/flork/`、`docs/screenshots/v4_mouth_preview/`、`docs/reference_sheets/`、`docs/screenshots/v3/` | 正式角色/表情规范、参考图与 V3 唯一归档预览 | 完整保留（仅剔除 `docs/` 根目录与 `docs/screenshots/v3/FLORK_EXPRESSION_ATLAS.png` 的逐字节重复副本） |
| `tools/animation/generate_idle.py`、`stone_inspection_common.py`、`generate_stone_inspection_j3a_production.py`、`export_transition_previews.py`、`tools/build_flork_expression_atlas.py`、`tools/flork_mouth_v4.py`、`tools/build_stone_cutting_v3.py`、`tools/pixel_font.py` 等活跃工具 | 正式生成器、公共引擎与预览导出脚本 | 完整保留并保证无失效 Python 导入 |
| `tests/test_flork_mouth_v4.py`、`tests/test_stone_cutting_v3_qa.py`、`tests/test_stone_inspection_manifest.py`、`tests/test_idle_refresh.py` | 自动化回归与保护边界测试 | 保留全部有效断言，并新增 14 动作注册数量、鉴石解耦与衔接导出器时序校验 |

### 3.2 已删除（Removed in Phase 2 — 已被正式资产完整替代）

| 已删除资源 | 类别 | 删除依据与前置解除 |
|---|---|---|
| `assets/animations/stone_cutting/`、`stone_showcase/`、`stone_cutting_return/`（3 目录） | G0/G2 旧切石动作 | 已被 V3 替代；已同步清理全部运行时、测试与文档引用 |
| `assets/animations/stone_cutting_v2_base/`、`stone_cutting_v2_return/`、5 组 `stone_cutting_v2_showcase_*`（7 目录 / 74 帧） | V2 旧切石动作 | 已被 V3 替代；已同步清理全部 V2 抽样、权重与状态映射代码 |
| `assets/animations/stone_inspection_preview/`（120 文件）与 `assets/animations/stone_inspection_prototype/`（25 文件） | 鉴石关键姿态与 J3-A0 特效原型 | 已先完成公共模块抽取、气泡迁移与隔离 73/73 + 584/584 逐字节复现验证 |
| `assets/characters/char_flork_*.png`（6 张及 6 个 `.import`） | Phase A0 旧版细线角色静图 | 应用/托盘图标已迁移至 `assets/characters/locked/flork_locked_idle.png` |
| `tools/build_stone_cutting_v2.py`、`tools/animation/generate_stone_inspection_key_poses.py`、`tools/animation/generate_stone_inspection_j3a0_prototype.py`、`tools/sync_baseline_assets.py`、`tools/verify_baseline.py` | 废弃生成器与一次性 G0 基线脚本 | 对应旧动作/原型已删除，经全仓检索无剩余导入依赖 |
| `docs/screenshots/v2/`（9 文件）、`docs/screenshots/` 旧 G0/G2 截图与 GIF（13 文件）、`docs/animations/previews/` 鉴石原型与 J3-A0 预览（10 文件） | 已过时旧预览图 | 已被新版 `idle`、切石 V3 与鉴石 J3-A 正式预览替代 |
| `docs/STONE_CUTTING_V3_BRANCH_OVERVIEW.png(.import)`、`docs/STONE_CUTTING_V3_PREVIEW.gif`、`docs/STONE_CUTTING_V3_STORYBOARD.png(.import)`、`docs/JADE_RESULT_ASSET_CATALOG.png(.import)`、`docs/FLORK_EXPRESSION_ATLAS.png(.import)`、`docs/screenshots/v3/FLORK_EXPRESSION_ATLAS.png` | 逐字节重复预览副本 | 与 `docs/screenshots/v3/` 或 `references/character/flork/FLORK_EXPRESSION_ATLAS.png` SHA-256 完全相同，已同步更新文档链接指向唯一正本 |

---

## 四、动作端点衔接分析与补正后的离线衔接预览

### 4.1 端点像素衔接实测结论（保持不变）

| 衔接路径 | 角色 / 桌椅 / 立牌 / 脚底线偏移 | 道具与肢体变化实测 | 结论 |
|---|---|---|---|
| **启动 → 新 `idle` / `idle` 首尾（`F12 → F01`）** | `0 px` | `sprite.scale` 全程 `(1, 1)`，`F01 == F12` | 100% 平滑 |
| **切石 V3 收尾（`stone_cutting_v3_return/F012`）→ 新 `idle/F001`** | `0 px` | **0 差异像素（逐字节一致）** | 100% 像素级无缝 |
| **新 `idle` → 切石 V3 起播（`stone_cutting_v3_base/F001`）** | 桌椅/立牌/双脚 `0 px`；躯干最多 `±1 px` | 受保护 V3 首帧直接呈抱机姿态 | 保持 V3 受保护基线不变 |
| **新 `idle` ↔ 鉴石首尾（`stone_inspection/F001` & `F073`）** | 角色头身/双臂/双脚/桌椅/立牌 **`0 px` 偏移** | 鉴石首尾桌面含 `raw_medium_block.png`（992 像素），空桌面待机优先对齐默认切石 V3 | 保持空桌面待机与鉴石成品不变 |

### 4.2 可复现完整帧序衔接预览导出（Phase 2 补正）

为解决上一轮预览抽取中段且逐帧四舍五入造成时长漂移的问题，本轮新增可复现脚本 [`tools/animation/export_transition_previews.py`](../tools/animation/export_transition_previews.py)：

- **按 `manifest.json` 完整顺序读取**：不跳过任何动作中段，直接按各动画 `manifest.json` 的 `frames` 与 `duration_ms` 串联导出。
- **重复画面合并与累计时长保留**：同一动画内连续逐字节相同的帧合并为单帧并累加精确毫秒数，顶栏标明合并范围（如 `F004-F008/012`）；跨动画边界不合并，以保留衔接交界帧。
- **累计时间量化（Cumulative Centisecond Quantization）**：按累计毫秒数换算 GIF 厘秒（`10 ms`）延迟，避免逐帧取整导致整体变速（实测误差 `<= 1 ms`）。
- **明确离线合成标注**：每帧顶栏标注 `[OFFLINE 1x]`、源动画 ID、源帧号/合并范围及毫秒时长，明确区分于本机 Windows 可见桌面窗口实录。

| 预览文件 | 完整串联序列（均按完整 manifest 读取） | 源帧数 → 合并后 GIF 帧数 | Manifest 总时长 | GIF 总时长（误差） |
|---|---|---:|---:|---:|
| [`docs/animations/previews/idle_to_v3_transition_demo.gif`](animations/previews/idle_to_v3_transition_demo.gif) | `idle` (12f) → `stone_cutting_v3_base` (56f) → `stone_cutting_v3_showcase_imperial_round` (12f) → `stone_cutting_v3_return` (12f) | `92 → 79` | `17470 ms` | `17470 ms`（`0 ms`） |
| [`docs/animations/previews/idle_to_inspection_transition_demo.gif`](animations/previews/idle_to_inspection_transition_demo.gif) | `idle` (12f) → `stone_inspection` (73f) | `85 → 77` | `16591 ms` | `16590 ms`（`-1 ms`） |

> **验收边界说明**：上述两份 GIF 为基于正式 PNG 与 `manifest.json` 离线 1× 合成的衔接预览，用于辅助审查帧序、节奏与画面衔接；其**不能替代**本机 Windows 可见桌面窗口下的实际交互、穿透、托盘图标与人眼视觉验收。
