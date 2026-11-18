# Stone Cutting V3 最终视觉验收与审计 QA 报告

> **最终状态**：`FROZEN / ACCEPTED / MAIN`  
> **合入记录**：PR #1（`fix/flork-mouth-geometry-v4` → `main`）已于 **2026-11-18 14:31:57 +08:00** 正式合并进入 `main`  
> **当前 `main` 合并基线**：`0819603342cbcdbc47790a90368fe0f4805c9ac5`（合并提交 `0819603`；来源分支末端提交 `b7424bf`；合入前原 `main` 基线 `89e29a7`）  
> **验收范围**：`tools/build_stone_cutting_v3.py`、`tools/build_flork_expression_atlas.py` 与 `assets/animations/stone_cutting_v3_*`（12 个动画目录 / 188 帧）  
> **后续方向**：`NEXT: NEW ACTION GROUPS`（详见 [`docs/animation/FROZEN_ANIMATION_BASELINES.md`](animation/FROZEN_ANIMATION_BASELINES.md)）

---

## 1. 生成脚本影响范围审计（修复前定位）

1. **硬编码旧路径修复**：
   - `tools/build_stone_cutting_v3.py` 与 `tools/build_v3_branch_flow.py` 原先硬编码了 `<REPO_ROOT>`，已改为基于 `__file__` 动态解析仓库根目录。
   - 为 `tools/build_stone_cutting_v3.py` 增加 `--targets` 选择性构建参数（支持按 `base` / `showcase` / 单个分支 ID / `return` / `docs` 精确构建）。
2. **新嘴部与表情逻辑直接影响帧（96 / 188 帧）**：
   - `stone_cutting_v3_base`（33 / 56 帧）：
     - `F011..F012`（2 帧 `talking`：`x=104 → 88`）
     - `F018..F019`（2 帧 `confused`：`x=108 → 98`）
     - `F025..F044`（20 帧：原 `focus_lick` 吐舌表情因人工反馈不自然已弃用，现全部替换为闭嘴微笑 `focus_smile`，零舌头、不张口）
     - `F045..F050`（4 帧 `smug` + 2 帧 `talking`）
     - `F054..F056`（3 帧 `smug`：`x=105 → 94`）
   - `stone_cutting_v3_showcase_*`（9 个分支 × 7 帧 `F002..F008` = 63 / 120 帧）：
     - `imperial_round` (`happy`)、`icy_slice` (`smug`)、`split_pair` (`laughing`)、`windowed_good` (`talking`)、`dud_plain` (`disappointed`)、`spring_floating_flower` (`happy`)、`deep_oldmine` (`smug`)、`multifacet_prism` (`shocked`)、`cracked_mixed` (`worried`)。
     - `white_mist_jade`（12 帧）与 `stone_cutting_v3_return`（12 帧）全程仅使用 `neutral_closed`。
3. **姿态 / 关节 / Z-Order / 遮挡审计发现的结构性缺陷（影响全套 V3 188 帧）**：
   - **四只手重影**：初版直接在自带下垂双臂的 160×160 角色图上叠加新手臂，导致动态姿态帧双肩分叉长出两对手臂。
   - **桌底躯干底黑线穿帮**：初版 `TORSO_CLIP_Y = 162` 仅擦白不擦黑，导致 188 帧桌板下方几乎全程横贯一条悬空黑色躯干底线，且初版 `FLORK_BASE_X = 226` 偏左导致左脚被左桌腿截断。
   - **缺失姿态分支**：`base F017..F024` 传入 `arm_r_pose="press_lever"`，初版未实现该分支导致右手缺失动作。
   - **Z-Order 颠倒与穿模**：初版手臂画在桌子与玉石后方，导致玉石悬空漂浮、操作切石机手臂被桌面截断；原石 2x 尺寸（56×56）放入切石槽时底缘穿出切石机底板；`multifacet_prism` 中 `WOW!!` 气泡遮挡 `shocked` 的 `!!!` 惊叹号，金色闪光星落入嘴腔。
   - 为确保 `base → showcase → return → idle` 帧间位置与双臂无缝连续，修复渲染管线后定向重建 V3 的 12 个目录（188 帧）及 V3 文档预览图，随后在表情替换修订中仅定向更新 `base F025..F044` 共 20 帧。

---

## 2. 身体姿态、关节连续性、Z-Order 与遮挡修复摘要

| 审计维度 | 修复前历史问题 | 最终修复方案（合入 `0819603`） | 验收状态 |
| :--- | :--- | :--- | :--- |
| **原臂剥离与关节连续** | 动态姿态下双肩分叉长出四只手；`arm_r_pose="press_lever"` 缺失 | 在 160×160 原图级实现 `_strip_original_limbs()` 精确剥离动态侧垂臂（右侧下限锁定 `x=113` 完整保护深张嘴下唇）；补齐 `press_lever` 并通过 `_compute_elbow()` 动态追踪切石机两侧与玉石左右缘 | **已通过** |
| **Z-Order 分层** | 手臂画在桌后与玉石后，玉石浮空、手被桌截断 | 重构物理 6 层 Z-Order：`stool → legs → body → table/runner/sign → cutter/stone → arms_fg → fx/bubble` | **已通过** |
| **桌底穿帮与双脚对齐** | 桌裙下残留黑色躯干底线；`FLORK_BASE_X=226` 导致左脚撞左桌腿 | 躯干层仅保留 `y<=110` 并在画布 `y>=160` 彻底清零；双腿层仅保留 `y>=114`；`FLORK_BASE_X=258` 对齐 `idle`（头部中心偏差 ≤ 5px），双脚稳落两前桌腿之间空档 | **已通过** |
| **道具比例与防遮挡** | 切石机 `y=75` 过高贴脸；原石 2x 底缘漏出机器底座；气泡盖 `!!!`；金星入嘴 | 切石机置桌面右侧 `(274, 86)`；槽内原石 1.35x 严丝合缝卡槽；气泡置右上 `(324, 18)`；闪光星置玉石左上外侧 | **已通过** |
| **专注表情替换** | 原 `focus_lick` 吐舌版本经人工反馈不自然 | 弃用吐舌设计，新增闭嘴微笑 **`focus_smile`**（基于 `neutral_closed` 微弯闭合嘴线、零舌头不张口、保持 `tiny` 豆眼，保留 `focus_lick` 兼容别名输出相同闭嘴微笑），替换 `base F025..F044` 全部 20 帧 | **已通过** |

---

## 3. 验证记录分类说明（严格区分实测时间点与复跑边界）

> **重要透明度说明**：以下第 3.1 节与第 3.2 节均为 **PR #1 合并前（2026-11-18，代码与资产树处于 `b7424bf`，与合并后 `main` `0819603` 的代码/资产内容完全一致）执行的实际验收记录**；第 3.3 节如实列出**本轮文档冻结收尾阶段未独立复跑的项目**，不将历史测试结果冒充为本轮刚刚重新执行的测试。

### 3.1 合并前自动化测试与 Godot 无头验证记录（执行于 `b7424bf` / PR #1 合并前）

1. **自动化嘴部几何回归测试 — `tests/test_flork_mouth_v4.py`（7 / 7 PASS）**：
   - 命令：`python -m unittest tests/test_flork_mouth_v4.py -v`
   - 覆盖项：160×160 尺寸与硬 Alpha `{0, 255}`、开口嘴腔透空、下颌/颈部与闭嘴右廓（含 `focus_smile`）连续性、双眼完整性、深张嘴深度严格单调递进（`yelling 70 < shocked 78 < laughing 83 < talking 88 < confused 98`）、以及 `focus_smile` 零舌头/闭嘴微弧/`focus_lick` 兼容别名逐像素一致断言。
2. **自动化 V3 QA 与冻结基线保护测试 — `tests/test_stone_cutting_v3_qa.py`（8 / 8 PASS）**：
   - 命令：`python -m unittest tests/test_stone_cutting_v3_qa.py -v`
   - 覆盖项：
     - V2（全部 7 目录）、原始 G0/G2 冻结动画（`idle` / `stone_cutting` / `stone_showcase` / `stone_cutting_return`）、`assets/characters/locked/`、静态资产、`scripts/`、`scenes/`、`project.godot` 相对原 `main` (`89e29a7`) **零改动**；
     - 12 个 V3 `manifest.json` 校验通过（共 188 帧，`on_complete` 链路完整）；
     - 全部 188 帧 PNG 严格 `480x280` 硬 Alpha `{0, 255}`，对应 `.png.import` 保持 `compress/mode=0`、`mipmaps/generate=false`；
     - 角色分层零四只手残留、桌下零躯干底线穿帮、气泡不遮挡 `!!!`、`return F012` 与 `idle F001` 水平偏差 ≤ 5px；
     - V3 `base F025..F044` 全部 20 帧切割动作零舌头像素残留。
   - **自动化回归合计：15 / 15 PASS**（7/7 嘴部测试 + 8/8 V3 QA 测试）。
3. **Godot 4.7.2 无头导入与运行时注册表扫描记录**：
   - 无头导入（于 `9c48550` 阶段执行）：`Godot_v4.7.2-stable_win64_console.exe --headless --path . --import --quit` → **Exit 0（442 项资产零错误）**（随后已还原全部非 V3 冻结资产的 `.import` sidecar）。
   - 无头运行时 `AnimationRegistry` 扫描（于 `b7424bf` `focus_smile` 更新后再次实测）：`scan_directory("res://assets/animations")` + `build_sprite_frames()` → **`scan_ok=true`, `total_anims=23`, `errors=0`, `v3_anims=12`, `v3_total_frames=188` → `[GODOT_QA] PASSED`**。

### 3.2 合并前历史人工抽样目检与用户最终验收记录

- **逐帧抽样目检（执行于 PR #1 合并前）**：
  - 嘴部专项：`FLORK_MOUTH_DEPTH_COMPARISON.png`、`FLORK_EXPRESSION_ATLAS.png`、`focus_smile_4x.png`、`FLORK_MOUTH_V4_SHOWCASE.png`；
  - V3 关键帧：`base/F001`、`base/F011`、`base/F028`、`base/F036`、`multifacet_prism/F006`、`split_pair/F006`、`dud_plain/F006`、`cracked_mixed/F006`、`return/F012`，以及 `STONE_CUTTING_V3_STORYBOARD.png` 与 `STONE_CUTTING_V3_BRANCH_OVERVIEW.png`。
- **人工验收结果**：用户已先后确认深嘴腔几何、V3 视觉收尾及 `focus_smile` 闭嘴微笑替换全部符合预期，并于 2026-11-18 批准 PR #1 合并进入 `main`（`0819603`）。

### 3.3 当前文档冻结收尾阶段未独立复跑项（如实记录）

- 本轮任务严格限定为**仅修改 Markdown 文档与建立冻结规则**，未改动任何代码、PNG、`.import` 或 `manifest.json`，因此**本轮未独立重新执行以下项目**：
  1. 未重新运行 `python -m unittest tests/test_flork_mouth_v4.py tests/test_stone_cutting_v3_qa.py -v`；
  2. 未重新运行 Godot 4.7.2 无头导入与图形界面交互实机演示（`--auto-cut` / 500 次抽样统计）；
  3. 未重新执行逐帧人工视觉审计或重新生成故事板、GIF、预览图。
- 如后续需要在新环境复核本冻结基线，可直接运行上述 3.1 节测试命令并对照 [`docs/animation/FROZEN_ANIMATION_BASELINES.md`](animation/FROZEN_ANIMATION_BASELINES.md) 中的 SHA-256 清单进行零漂移核验。
