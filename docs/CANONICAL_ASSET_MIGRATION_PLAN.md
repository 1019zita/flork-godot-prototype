# Flork 权威资产画风统一与迁移清理计划（`CANONICAL_ASSET_MIGRATION_PLAN`）

> **文档定位**：本文件是 `1019zita/flork-godot-prototype` 从历史多代画风（G0/G2 240×140、V2、早期预览原型）向当前权威画风统一及后续系统清理的**唯一单一事实记录**。后续清理轮次直接沿用并更新本表，不再增设重复审计报告。
> **基线起点**：`origin/main` `cc06841`（已合并 PR #1–#7，含切石 V3 与鉴石 J3-A 73 帧正式版）。

---

## 一、权威画风基准（Canonical Style Baseline）

本轮起，全项目以以下两套**已验收并合入 `main` 的正式成品**为唯一画风与空间标准：

1. **切石 V3 全套动作**（`assets/animations/stone_cutting_v3_*`，12 目录 / 188 帧，PR #1 `0819603` / PR #2 `0188097`）
2. **鉴石 J3-A 正式生产版**（`assets/animations/stone_inspection/`，73 帧 / 584 张分层源图，PR #7 `cc06841`）

### 统一技术规格

| 维度 | 权威规格 |
|---|---|
| 成品画布与逻辑尺寸 | `canvas_size: [480, 280]`、`logical_size: [480, 280]`（运行时 `sprite.scale = Vector2(1, 1)`，无 2×/1× 缩放跳变） |
| 像素与透明通道 | 纯离散像素风、最近邻采样（`NEAREST`）、硬二值 Alpha `{0, 255}`、Godot `.import` 强制 `compress/mode=0` 与 `mipmaps/generate=false` |
| 角色基准与表情引擎 | C-strict `160×160` 母版（`assets/characters/locked/flork_locked_idle.png`），3px 纯黑描边 `#18181B`、纯白主体 `#FFFFFF`、`Mouth = Head Opening` 深嘴腔与闭嘴口缝规则 |
| 场景空间锚点（480×280） | `TABLE_POS=(152, 88)`（2× 木桌+桌布）、`STOOL_POS=(382, 142)`（2× 矮凳）、`SIGN_POS=(34, 174)`（`BROWSE FREELY!` 立牌）、`FLORK_BASE_X=258`、`FLORK_FEET_Y=212`、`FLORK_SCALE=1.42`、`TORSO_CLIP_Y=160` |
| 图层 Z-Order | 1. 矮凳 → 2. 桌后双腿（`y>=114` 独立层）→ 3. 桌后躯干头（裁切至 `y<160`）→ 4. 桌/桌布/立牌 → 5. 桌面道具 → 6. 前景手臂/特效 |

---

## 二、共用动画审计结论（本轮实施范围）

经全量核查 `scripts/`、`scenes/` 与全部 24 个注册 `manifest.json`（含静态字面量与动态字符串拼接）：

- **真正共用且仍在运行的旧画风动画仅 `idle`（1 组）**：
  - 被启动默认态（`animation_controller.gd:enter_idle()`）、全部 `one_shot` 动作的 `on_complete="idle"` 回接、`stop_animation()` / `return_to_idle()` 回退、`interaction_controller.gd` 穿透回退及 HUD/右键菜单共用。
  - 此前仍停留在 Phase G2 `240×140` 旧画风（角色窄小、旧版 `BROWSE` 立牌、矮凳错位、桌面堆放旧手电/翡翠、运行时缩放从 `2×` 跳变到 `1×`），造成所有正式动作进出待机时出现明显跳变。
  - **本轮处置**：按权威基准原地重做 `assets/animations/idle/`（480×280，12 帧 / `4400 ms`），保留唯一注册动作 ID `idle`。
- **其他已注册动画为何不在本轮重做**：
  - `stone_cutting_v3_return`：仅由切石 V3 内部串联，且已属权威 480×280 新画风（受保护基线）。
  - `stone_cutting`、`stone_showcase`、`stone_cutting_return`、`stone_cutting_v2_*`：属于已由切石 V3 替代的旧代切石动作，计划在下一轮系统清理，无需重绘。

---

## 三、全仓资产与代码四分类迁移表

### 3.1 保留（Keep — 当前正式使用或具备明确后续用途）

| 资源 / 目录 | 类型与用途 | 关键引用与保留理由 |
|---|---|---|
| `assets/animations/stone_cutting_v3_*`（12 目录 / 188 帧） | 受保护权威成品基线 | 默认点击/主切石链路（`animation_controller.gd:trigger_stone_cutting_v3()`）；本轮及后续禁止改动 |
| `assets/animations/stone_inspection/`（73 帧 + 584 层） | 受保护权威成品基线 | PR #7 鉴石正式版（手动热键 `i` + HUD/右键菜单）；本轮及后续禁止改动 |
| `assets/characters/locked/`（7 姿 `160×160`） | 正式角色母版 | `build_flork_expression_atlas.py`、`generate_j2a_assets.py`、`generate_idle.py` 直接读取 `flork_locked_idle.png` 等母版 |
| `assets/scene/`、`assets/props/`、`assets/gems/`（49 件）、`assets/signs/`、`assets/dialogue_bubbles/`、`assets/effects/`、`assets/fonts/` | 正式静态素材库 | 切石 V3、鉴石、新 Idle 及后续加工动作的公共输入源 |
| `assets/crafting/`（12 件）与 `tools/jade_crafting/generate_j2a_assets.py` | J2-A 玉石加工试点素材 | 尚未接入运行时，但属 PR #4 已验收的后续玉石加工有效资产，严禁误删 |
| `scripts/*.gd`、`scenes/*.tscn`、`project.godot` | 运行时引擎与控制器 | 当前桌面运行基座（本轮保持默认左键触发切石 V3、鉴石热键 `i` 及拖拽/穿透/HUD/菜单不变） |
| `tools/build_flork_expression_atlas.py`、`tools/flork_mouth_v4.py`、`tools/build_stone_cutting_v3.py`、`tools/pixel_font.py` | 公共表情、角色分层与像素字库模块 | 被 `generate_stone_inspection_key_poses.py`、`generate_idle.py` 与回归测试直接导入复用 |
| `tools/animation/generate_stone_inspection_j3a_production.py` | 鉴石正式生成器 | 正式生产资产的可复现生成入口 |
| `tools/animation/generate_idle.py`（本轮新增） | 新 Idle 正式生成器 | 480×280 权威画风待机循环的可复现生成入口与内置校验 |
| `tests/test_flork_mouth_v4.py`、`tests/test_stone_cutting_v3_qa.py`、`tests/test_stone_inspection_manifest.py`、`tests/test_idle_refresh.py` | 自动化回归与接入校验 | 保障表情几何、V3 受保护基线、鉴石 manifest 与新 Idle 接入/衔接完整性 |

### 3.2 重做（Refresh — 本轮原地替换完成）

| 资源 / 目录 | 变更前 | 本轮变更后 |
|---|---|---|
| `assets/animations/idle/`（动作 ID：`idle`） | Phase G2 旧画风 `240×140`（运行时 `2×` 缩放），10 帧 / `3100 ms`，旧比例、旧 `BROWSE` 立牌、旧矮凳位置与桌面杂物 | 权威画风 `480×280`（运行时 `1×`），12 帧 / `4400 ms` + 分层源图 `layers/F001..F012/` + 12 个无损无 Mipmap `.import` + 预览图/GIF；由 `tools/animation/generate_idle.py` 可复现生成；历史旧版由 Git 保留，不新建归档副本或 `idle_v2` |

### 3.3 待删除（Candidate for Next Cleanup Round — 本轮不删，须先解除所列前置依赖）

| 待清理资源 | 弃用理由 | 下一轮删除前必须解除的代码 / 生成器 / 测试依赖 |
|---|---|---|
| `assets/animations/stone_cutting/`、`stone_showcase/`、`stone_cutting_return/` | 原始 G0/G2 240×140 旧切石动作，已由切石 V3 完整替代 | 1. `scripts/animation_controller.gd`：`CUTTING_END_INDEX`、`TOTAL_CUTTING_FRAMES`、`trigger_stone_cutting()`、`trigger_primary_action()` 回退、`_map_state_from_anim`、`get_current_global_frame()`、`get_frame_meta()`、日志分支；<br>2. `scripts/animation_registry.gd:235`：`anim_id == "stone_cutting"`；<br>3. `scripts/interaction_controller.gd:230`：`stone_cutting` 联合凸包分支；<br>4. `scripts/pet_window.gd:352-357`：`--dump-frames` 分支；<br>5. `tests/test_stone_cutting_v3_qa.py`：`protected` 列表；<br>6. `tools/sync_baseline_assets.py`、`tools/verify_baseline.py`、`tools/build_stone_cutting_v2.py` |
| `assets/animations/stone_cutting_v2_*`（7 目录 / 74 帧）与 `tools/build_stone_cutting_v2.py` | 旧 V2 切石动作，已由切石 V3 完整替代 | 1. `scripts/animation_controller.gd`：`SHOWCASE_V2_DEFAULT_WEIGHTS`、`trigger_stone_cutting_v2()`、`get_showcase_v2_pool()`、`sample_stone_cutting_v2_showcase()`、`_get_showcase_v2_followup()`、`L639-647` 兜底、`_map_state_from_anim`、`get_short_state_name()`；<br>2. `tests/test_stone_cutting_v3_qa.py`：`protected` 列表 |
| `assets/animations/stone_inspection_preview/`（119 PNG）与 `tools/animation/generate_stone_inspection_key_poses.py` | PR #5 鉴石关键姿态原型，已由 PR #7 正式版替代 | **强依赖警告（未解耦前严禁删除！）**：<br>`tools/animation/generate_stone_inspection_j3a_production.py` 直接 `import generate_stone_inspection_key_poses`（复用 `STONE`/`FLASH`/`MAG` 实测锚点与绘图辅助函数），并直接读取 `stone_inspection_preview/bubble_preliminary_look.png`（合成进正式帧 F062–F067）及 `stone_inspection_preview/P01.png`（`idle_handoff` 字节对照基准）。必须先将公共绘图/锚点抽取为正式模块、把 `bubble_preliminary_look.png` 迁入正式气泡资产并将 `idle_handoff` 改为对比规范基准，方可清理此目录 |
| `assets/animations/stone_inspection_prototype/`（24 PNG）与 `tools/animation/generate_stone_inspection_j3a0_prototype.py` | PR #6 J3-A0 特效试制原型，规则已吸收进 PR #7 正式版 | 无运行时或生成器代码依赖；清理前需更新 `assets/animations/stone_inspection/manifest.json` 的 `j3a_prototype_ref` 字段及相关文档索引 |
| `assets/characters/char_flork_arms_down.png`、`char_flork_front_aux.png`、`char_flork_idle_smile.png`、`char_flork_reach_arm.png`、`char_flork_with_apron.png` | Phase A0 旧版细线角色静图，已由 `assets/characters/locked/` C-strict 160×160 替代 | 仅被历史脚本/文档提及，无运行时加载；清理前需确认无历史参考工具需要它们 |
| `tools/sync_baseline_assets.py`、`tools/verify_baseline.py`、`tools/build_mouth_depth_comparison.py`、`tools/build_v4_mouth_showcase.py`、`tools/build_v3_branch_flow.py`、`tools/build_jade_catalog.py` | 一次性历史验证/展示图生成脚本 | 无运行时依赖；清理前确认对应历史报告不再需要重跑它们 |

### 3.4 待确认（Needs Confirmation — 暂保留并说明疑点）

| 资源 / 问题 | 当前状态与疑点说明 |
|---|---|
| `assets/characters/char_flork_idle_neutral.png` | 属于 Phase A0 旧画风，但**当前仍在运行时被加载**：`project.godot:14`（应用图标）与 `scripts/pet_window.gd:178`（Windows 系统托盘图标）。建议在下一轮替换为基于 `flork_locked_idle.png` 的新版图标后再删除旧图 |
| `docs/screenshots/v2/`、`docs/screenshots/v4_mouth_preview/`、`docs/screenshots/idle_storyboard_4x.png`、`return_storyboard_4x.png`、`references/character/flork/` | 历史阶段视觉归档与设计参考；请研究者确认是长期保留作审计溯源，还是在下一轮清理旧动画时同步精简 |
| 桌面静置原石端点约定（见第四节） | 切石 V3 收尾（`stone_cutting_v3_return/F012.png`）为**空桌面**，而鉴石首尾（`stone_inspection/F001.png`、`F073.png`）桌面左中放置了一块未加工原石 `raw_medium_block.png`；两者互斥，需研究者在审阅 PR 画面对照后确认是否保留空桌面待机并在后续给鉴石补 2 帧放石/收石过渡 |

---

## 四、与已验收动作端点的衔接分析与最小修正建议

基于逐像素比对真实 480×280 成品帧：

| 衔接路径 | 角色 / 桌椅 / 立牌 / 脚底线偏移 | 道具与肢体变化实测 | 结论与最小修正建议 |
|---|---|---|---|
| **启动 → 新 `idle`** | `0 px`（全 12 帧桌/布/凳/牌/双脚 0 像素漂移） | `sprite.scale` 全程 `(1, 1)`，无缩放跳变 | 完全平滑 |
| **新 `idle` 循环首尾（`F12 → F01`）** | `0 px` | `F12` 回归标准静止态，与 `F01` 逐像素无缝衔接 | 完全平滑 |
| **切石 V3 收尾（`stone_cutting_v3_return/F012`）→ 新 `idle/F001`** | `0 px` | **0 差异像素（逐字节一致）** | 100% 像素级无缝 |
| **新 `idle`（任意帧）→ 切石 V3 起播（`stone_cutting_v3_base/F001`）** | 桌椅/立牌/双脚 `0 px`；角色躯干最多 `±1 px`（呼吸位） | **受保护成品既定端点差异**：`stone_cutting_v3_base/F001` 首帧即呈双手抱出切石机于 `(310, 72)` 姿态（无空手起手过渡帧） | 本轮不重画 V3；如后续希望消除抱机起手瞬切，最小修正为在独立 V3.1/V4 版本前补 2 帧“双手伸向桌后抱出切石机”的过渡 |
| **新 `idle`（任意帧）↔ 鉴石首尾（`stone_inspection/F001` & `F073`）** | 角色头身、双臂、双脚、桌椅、立牌 **`0 px` 偏移**（`idle/F001` 除单块原石外与 `stone_inspection/F001/F073` 100% 像素重合） | **两套已验收动作之间的固有桌面道具差异**：`stone_inspection/F001` 与 `F073` 桌面固定摆放 `raw_medium_block.png`（992 像素，`bbox=(223,117)..(262,147)`），而默认主动作 `stone_cutting_v3_return/F012` 与 `stone_cutting_v3_base/F001` 均为**空桌面**。单一待机动画无法同时与“空桌面”和“有原石桌面”零道具差 | 本轮优先对齐默认主动作（切石 V3）采用**空桌面待机**，保证默认点击链路归位 0 像素跳变；同时在 `tools/animation/generate_idle.py` 保留明确参数，并在 PR 附上真实 Godot 画面对照。最小修正建议：后续若需彻底消除鉴石进出的单石出现/消失，可在鉴石独立润色轮次首尾各补 2 帧“从桌下取放原石”过渡，而非把原石焊死在空桌面待机中 |
