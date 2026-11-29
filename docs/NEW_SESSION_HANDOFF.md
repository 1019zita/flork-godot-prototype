# 新会话无缝交接指引（NEW SESSION HANDOFF）

> **当前正式项目状态**：
> - **已合入 `main`（截至 PR #9 `7549ec0`，受保护权威基线 14 个动作）**：
>   - **权威画风共用 `idle`**：`FROZEN / ACCEPTED / MAIN`（PR #8 `d31bc9d`，12 帧 / 48 层，480×280 / `4400 ms`）
>   - **Stone Cutting V3**：`FROZEN / ACCEPTED / MAIN`（PR #1 `0819603`、PR #2 `0188097`，12 目录 / 188 帧，480×280）
>   - **Phase J0/J1 玉石加工架构设计 & Phase J2A 试点素材**：已合入 `main`（PR #3 `58a8a86`、PR #4 `20576f7`）
>   - **鉴石 J3-A 73 帧正式生产版**：`FROZEN / ACCEPTED / MAIN`（PR #7 `cc06841`）
>   - **第二阶段历史资源清理**：PR #9（`7549ec0`）已合入 `main`，详见 [`docs/CANONICAL_ASSET_MIGRATION_PLAN.md`](CANONICAL_ASSET_MIGRATION_PLAN.md)。
> - **当前 PR 分支（`feat/j2b-j3-crafting-vertical-slice`，待合并入 `main`）**：
>   - 新增 `cleaning_stall`（38 帧）与帝王绿蛋面垂直切片 4 动作（`craft_decrust_trim` 30 帧、`jade_polishing` 34 帧、`craft_product_showcase` 18 帧、`craft_workbench_return` 12 帧），正式注册动作增至 **19 个**；
>   - 落地 `data/jade_crafting/*.json`、`scripts/crafting/`、`OverlayGemSprite` 及右键/托盘加工菜单（通过 36 项 Python 测试 + Godot 无头 `TC-01~TC-18` + 用户 2026-11-29 实机验收）。
> - **当前分支（`feat/j5a-daily-loop-actions`，基于 PR #10 待立项 PR）**：
>   - 新增 **4A 日常经营循环主动作组**（4 个动作，总注册数 **19 → 23**）：`idle_peek_around`（36 帧 / `K`）、`greet_customer`（38 帧 / `G`）、`idle_lean_whistle`（77 帧 / `W`）、`idle_stool_thinker`（80 帧 / `S`），新增静态资源置于 `assets/daily/`；
>   - 新增全产品线补图与分支规划文档 [`docs/jade_crafting/J4_FULL_PRODUCT_LINE_PLAN.md`](jade_crafting/J4_FULL_PRODUCT_LINE_PLAN.md)（暂缓买卖成交与客人交互）。
> - **下一阶段方向**：**J4 加工分支 P1（B 类吊坠线）** → **D 类雕件 / A 类手镯掏芯 / C 类戒指珠串 / P5 新切石入口**（详见 [`docs/jade_crafting/J4_FULL_PRODUCT_LINE_PLAN.md`](jade_crafting/J4_FULL_PRODUCT_LINE_PLAN.md)）→ **状态机与连贯串联调度**。

---

## 一、已完成并合入 `main` 的阶段成果（不再返工）

截至当前 `main`（`c92e804`），以下基础设施、艺术规范、表情体系、动作基线与前期资产**已全部通过验收并合入 `main`**：

1. **桌面运行基座（Phase G0 & G2）**：Godot `4.7.2.stable.official.ed1daf0bf` 透明无边框置顶 Windows 桌宠、像素级轮廓穿透、零代码自动动画注册表 [`scripts/animation_registry.gd`](../scripts/animation_registry.gd)、通用动作状态机 [`scripts/animation_controller.gd`](../scripts/animation_controller.gd)，以及 4 组基准动画（`idle` / `stone_cutting` / `stone_showcase` / `stone_cutting_return`）。
2. **正式主体与表情定稿（Phase A0 / A1.5 / PR #1–#2）**：
   - 角色主体锁定 `C-SVG 160×160 / 3px` 粗线版 Flork（[`assets/characters/locked/`](../assets/characters/locked/) 7 姿，只读冻结）；
   - 嘴部与表情重构为统一深嘴腔引擎（`Mouth = Head Opening`，`yelling inner_tip_x = 70`），并用闭嘴微笑 **`focus_smile`** 正式替代吐舌版 `focus_lick`（详见 [`docs/FLORK_FACE_AND_MOUTH_GUIDE.md`](FLORK_FACE_AND_MOUTH_GUIDE.md)）。
3. **Stone Cutting V2 & V3 全部冻结**：
   - `stone_cutting_v2` 系列（7 目录 / 74 帧）：**FROZEN / ACCEPTED**；
   - **`stone_cutting_v3` 系列（12 目录 / 188 帧：56 帧 Base + 10 组 Showcase 共 120 帧 + 12 帧 Return）**：**FROZEN / ACCEPTED / MAIN**，支持 Godot 加权随机抽样与自动链路 `Base → Showcase → Return → Idle`，自动化 QA 报告记录 15/15 PASS（详见 [`docs/animation/FROZEN_ANIMATION_BASELINES.md`](animation/FROZEN_ANIMATION_BASELINES.md) 与 [`docs/STONE_CUTTING_V3_VISUAL_QA_REPORT.md`](STONE_CUTTING_V3_VISUAL_QA_REPORT.md)）。
4. **玉石、道具与像素文字资产库（Phase A1.5 / J0–J1 / J2A）**：原石/半成品/成品/道具/桌体切片/特效、`tools/pixel_font.py` 双字库、Phase J0/J1 设计文档（PR #3 `58a8a86`）及 J2A 试点材料与工具资产（PR #4 `20576f7`）均已合入 `main`。
5. **鉴石前置原型（PR #5 & PR #6）**：12 关键姿态原型 `assets/animations/stone_inspection_preview/`（PR #5 `a8d118c`）与 J3-A0 手电透光光束 + 放大镜 2× 局部放大试制原型 `assets/animations/stone_inspection_prototype/`（PR #6 `c92e804`，22/22 检查通过）均已验收并合入 `main`。

> **重要工作指令**：**不要重新调研 Godot 方案、不要重新设计 Flork 主体或嘴部几何、不要再回头修改已冻结的 Stone Cutting V2/V3 资产。** 下一阶段核心任务是基于当前冻结基线，在独立分支与新目录中推进 **`NEXT: NEW ACTION GROUPS`**。

---

## 二、开工前必读文档顺序（仓库相对路径）

1. [`docs/animation/FROZEN_ANIMATION_BASELINES.md`](animation/FROZEN_ANIMATION_BASELINES.md) —— 掌握 V3 与前代全部冻结基线范围、SHA-256 校验与冻结红线。
2. [`docs/STONE_CUTTING_V3_VISUAL_QA_REPORT.md`](STONE_CUTTING_V3_VISUAL_QA_REPORT.md) —— 了解 V3 最终验收标准与 6 层 Z-Order / 硬 Alpha 实践经验。
3. [`docs/FLORK_FACE_AND_MOUTH_GUIDE.md`](FLORK_FACE_AND_MOUTH_GUIDE.md) —— 掌握最新深嘴腔与 `focus_smile` 闭嘴微笑规范。
4. [`docs/ACTION_GROUP_AUTHORING_GUIDE.md`](ACTION_GROUP_AUTHORING_GUIDE.md) —— 掌握新动作组生产流程、`manifest.json` 模板与 QA 门禁。
5. [`docs/ANIMATION_ASSET_REFERENCE.md`](ANIMATION_ASSET_REFERENCE.md) 与 [`docs/ANIMATION_MANIFEST_SCHEMA.md`](ANIMATION_MANIFEST_SCHEMA.md) —— 速查可复用静态资产与注册表字段规范。

---

## 三、绝不能触碰的红线约束

1. **禁止修改任何受保护权威资产**：不得篡改 `assets/animations/idle/`（12 帧）、`assets/animations/stone_cutting_v3_*`（12 目录 / 188 帧）、`assets/animations/stone_inspection/`（73 帧与 584 分层源图）、`assets/characters/locked/` 与既有静态公共素材 / J2A 素材。
2. **新动作组隔离开发**：所有新动作组必须使用独立的新目录 `assets/animations/<new_action_id>/` 与独立的 Git 开发分支，严禁影响现有切石 V3 播放链路与权重抽样。
3. **严守最新表情与像素规范**：严守 `Mouth = Head Opening`、3px `#18181B` 硬描边、硬 Alpha `{0, 255}`、`tiny` 豆眼；专注神态优先使用闭嘴微笑 **`focus_smile`**，不要回退吐舌或悬浮笑嘴。
4. **禁止手拼字母像素点**：新增牌面、气泡或角标文本一律调用 [`tools/pixel_font.py`](../tools/pixel_font.py)。

---

## 四、下一阶段待开发动作组路线图（`NEXT: NEW ACTION GROUPS`）

> **状态声明**：以下动作组中，`stone_inspection` 已合入 `main`（PR #7 `cc06841`）；`cleaning_stall` 与 `jade_polishing`（连同 `craft_decrust_trim`、`craft_product_showcase`、`craft_workbench_return`）已在当前分支 `feat/j2b-j3-crafting-vertical-slice` 完成并通过用户 2026-11-29 实机验收；`greet_customer` 与摊位日常待机动作列入下一阶段 **4A 日常循环**，`celebrate_sale` 与客人交互暂缓：

| 推荐批次 | 建议 `action_id` | 动作剧本核心看点 | 推荐核心调用资产 / 表情 | 当前状态 |
| :---: | --- | --- | --- | :---: |
| **1** | `stone_inspection` | 桌下取手电按尾帽开暖色透光像素光束照未加工原石、托起 30° 步进转石、关灯放石收手电回桌下、再取放大镜 2× 局部放大细查皮壳、`PROMISING?` 6 帧初判后收放大镜回桌下接 `idle`（无绿色见肉特效） | `neutral_closed` / `focus_smile` / `skeptical` / `confused` / `happy`（无翡翠闪光）+ `prop_flashlight` + `prop_magnifier` + `raw_medium_block` + 暖色透光光束 + `PROMISING?` 气泡 | **已验收并合入 `main`（PR #7 `cc06841`，受保护基线）** |
| **2** | `cleaning_stall` | 桌后取工作手套戴好、聚拢废石碎渣倒回桌后废料筐、拍灰微笑、手套收回桌后无缝接 `idle` | `neutral_closed` / `focus_smile` / `happy`（无绿点）+ `prop_work_glove` + `split_pair_dud_gray` + `scrap_table_debris` + `fx_stone_dust` | **已完成并实机验收（`feat/j2b-j3-crafting-vertical-slice`）** |
| **3** | `craft_decrust_trim` / `jade_polishing` / `craft_product_showcase` / `craft_workbench_return` | 帝王绿蛋面垂直切片 4 动作组 + `data/jade_crafting/*.json` + `scripts/crafting/*` + `OverlayGemSprite` 动态成品展示 + 右键/托盘菜单 | `focus_smile` + J2-A 磨头笔/抛光轮/抛光垫/红绒托盘 + `OverlayGemSprite` + `CraftingOrchestrator` | **已完成并实机验收（`feat/j2b-j3-crafting-vertical-slice`）** |
| **4A** | `idle_peek_around` / `greet_customer` / `idle_lean_whistle` / `idle_stool_thinker` | 摊位日常循环主动作组：`idle_peek_around`（36 帧 / `5360 ms` / 快捷键 `K`）、`greet_customer`（38 帧 / `4430 ms` / 快捷键 `G`）、`idle_lean_whistle`（77 帧 / `8865 ms` / 快捷键 `W`）、`idle_stool_thinker`（80 帧 / `10565 ms` / 快捷键 `S`） | 新增静态资源放 `assets/daily/`，不含买卖/客人 | **已完成（`feat/j5a-daily-loop-actions`，待 PR）** |
| **4B** | `celebrate_sale` | 收款牌与翡翠成交后双手举宝微笑+亮星庆祝 | `laughing` / `happy` + `prop_payment_sign` + `bubble_sold` + `tag_plus_100` + `fx_green_sparkle` | **暂缓（待客人形象与交互确定）** |

---

## 五、新动作完成后的标准核验清单

每当在独立分支完成一组新动作并放入 `assets/animations/<new_action_id>/` 后，按序确认：
1. 运行全量自动化回归测试：`python -m unittest discover -s tests -p "test_*.py" -v`（确认全部通过，包括既有嘴部规范、V3 188 帧与前代冻结基线）。
2. 运行 Godot 导入、`AnimationRegistry` 扫描及集成测试套件：`Godot_v4.7.2-stable_win64_console.exe --path . --headless --import --quit`（`0 ERROR`）与 `--script res://tests/gdunit_crafting_suite.gd`（`ALL 18 TESTS PASSED`）。
3. 检查热键注册、HUD 动态按钮、全帧 `480×280` 硬 Alpha 与 `on_complete` 平滑回位 `idle`。
