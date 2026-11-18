# Stone Cutting V3 视觉收尾与审计 QA 报告

> **分支**：`fix/flork-mouth-geometry-v4`  
> **关联 Draft PR**：`#1`（指向 `main` `89e29a7`，待最终人工视觉验收后再转为 Ready for Review）  
> **审计范围**：`tools/build_stone_cutting_v3.py` 与 `assets/animations/stone_cutting_v3_*`（12 个动画目录 / 188 帧）

---

## 1. 生成脚本影响范围审计（更新前）

1. **硬编码旧路径修复**：
   - `tools/build_stone_cutting_v3.py` 与 `tools/build_v3_branch_flow.py` 原先硬编码了 `C:\Users\ASUS\Desktop\Flork-Godot-Prototype`，已改为基于 `__file__` 动态解析当前正式仓库根目录。
   - 为 `tools/build_stone_cutting_v3.py` 增加 `--targets` 选择性构建参数（支持按 `base` / `showcase` / 单个分支 ID / `return` / `docs` 精确构建）。
2. **新嘴部逻辑直接影响帧（96 / 188 帧）**：
   - `stone_cutting_v3_base`（33 / 56 帧）：
     - `F011..F012`（2 帧 `talking`：`x=104 → 88`）
     - `F018..F019`（2 帧 `confused`：`x=108 → 98`）
     - `F025..F044`（20 帧：原 `focus_lick` 吐舌表情因人工反馈不自然已弃用，现全部替换为闭嘴微笑 `focus_smile`，零舌头不张口）
     - `F045..F050`（4 帧 `smug` + 2 帧 `talking`）
     - `F054..F056`（3 帧 `smug`：`x=105 → 94`）
   - `stone_cutting_v3_showcase_*`（9 个分支 × 7 帧 `F002..F008` = 63 / 120 帧）：
     - `imperial_round` (`happy`)、`icy_slice` (`smug`)、`split_pair` (`laughing`)、`windowed_good` (`talking`)、`dud_plain` (`disappointed`)、`spring_floating_flower` (`happy`)、`deep_oldmine` (`smug`)、`multifacet_prism` (`shocked`)、`cracked_mixed` (`worried`)。
     - `white_mist_jade`（12 帧）与 `stone_cutting_v3_return`（12 帧）全程仅使用 `neutral_closed`。
3. **姿态 / 关节 / Z-Order / 遮挡审计发现的结构性缺陷（影响全套 V3 188 帧）**：
   - **四只手重影**：旧版直接在自带下垂双臂的 160×160 角色图上叠加新手臂，导致所有动态姿态帧肩部分叉长出两对手臂。
   - **桌底躯干底黑线穿帮**：旧版 `TORSO_CLIP_Y = 162` 仅擦白不擦黑，导致 188 帧桌板下方几乎全程横贯一条悬空黑色躯干底线，且旧 `FLORK_BASE_X = 226` 偏左导致左脚被左桌腿截断。
   - **缺失姿态分支**：`base F017..F024` 传入 `arm_r_pose="press_lever"`，旧脚本未实现该分支导致右手缺失动作。
   - **Z-Order 颠倒与穿模**：旧版手臂画在桌子与玉石后方，导致玉石悬空漂浮、操作切石机手臂被桌面截断；原石 2x 尺寸（56×56）放入切石槽时底缘穿出切石机底板；`multifacet_prism` 中 `WOW!!` 气泡遮挡 `shocked` 的 `!!!` 惊叹号，金色闪光星落入嘴腔。
   - 为确保 `base → showcase → return → idle` 帧间位置与双臂无缝连续，修复渲染管线后仅定向重建 V3 的 12 个目录（188 帧）及 V3 文档预览图。

---

## 2. 身体姿态、关节连续性、Z-Order 与遮挡修复详情

| 审计维度 | 修复前问题 | 本轮修复方案 | 复检结论 |
| :--- | :--- | :--- | :--- |
| **原臂剥离与关节连续** | 动态姿态下双肩分叉长出四只手；`arm_r_pose="press_lever"` 缺失 | 在 160×160 原图级实现 `_strip_original_limbs()` 精确剥离动态侧垂臂（右侧下限锁定 `x=113` 完整保护深张嘴下唇）；补齐 `press_lever` 并通过 `_compute_elbow()` 动态追踪切石机两侧与玉石左右缘 | **通过**（单臂清晰、无重影、无虚点断线） |
| **Z-Order 分层** | 手臂画在桌后与玉石后，玉石浮空、手被桌截断 | 重构物理 6 层 Z-Order：`stool → legs → body → table/runner/sign → cutter/stone → arms_fg → fx/bubble` | **通过**（双手真实托举玉石与操作机器） |
| **桌底穿帮与双脚对齐** | 桌裙下残留黑色躯干底线；`FLORK_BASE_X=226` 导致左脚撞左桌腿 | 躯干层仅保留 `y<=110` 并在画布 `y>=160` 彻底清零；双腿层仅保留 `y>=114`；`FLORK_BASE_X=258` 对齐 `idle`（头部中心偏差 ≤ 5px），双脚稳落两前桌腿之间空档 | **通过**（桌下零穿帮黑线，return F012 与 idle 对齐） |
| **道具比例与防遮挡** | 切石机 `y=75` 过高贴脸；原石 2x 底缘漏出机器底座；气泡盖 `!!!`；金星入嘴 | 切石机置桌面右侧 `(274, 86)`；槽内原石 1.35x 严丝合缝卡槽；气泡置右上 `(324, 18)`；闪光星置玉石左上外侧 | **通过**（全元素互不遮挡） |

---

## 3. Godot 导入、Manifest、冻结基线与自动化 QA 验证结果

1. **Godot 4.7.2 无头导入与运行时扫描实测**：
   - 导入命令：`Godot_v4.7.2-stable_win64_console.exe --headless --path . --import --quit` → **exit code 0（442 项资产零错误）**。
   - 运行时 `AnimationRegistry.scan_directory("res://assets/animations")` + `build_sprite_frames()` 实测：
     - `scan_ok=true`, `total_anims=23`, `errors=0`
     - `v3_anims=12`, `v3_total_frames=188` → **`[GODOT_QA] PASSED`**。
2. **自动化回归测试套件（15 / 15 PASS）**：
   - `tests/test_flork_mouth_v4.py`（7/7 PASS）：尺寸与硬 Alpha、嘴腔透空、下颌/颈部与闭嘴右廓连续性、双眼完整性、嘴部深度严格单调递进（`70 < 78 < 83 < 88 < 98`）、以及 `focus_smile` 闭嘴微笑（零舌头、不张口、克制微弧、`focus_lick` 兼容别名逐像素一致）专项断言。
   - `tests/test_stone_cutting_v3_qa.py`（8/8 PASS）：
     - V2（全部 7 目录）、原始 G0/G2 冻结动画（`idle`/`stone_cutting`/`stone_showcase`/`stone_cutting_return`）、`assets/characters/locked/`、静态资产、`scripts/`、`scenes/`、`project.godot` 相对 `origin/main` **零改动**；
     - 12 个 V3 `manifest.json` 校验通过（共 188 帧，`on_complete` 链路完整）；
     - 全部 188 帧 PNG 严格 `480x280` 硬 Alpha `{0, 255}` 且对应 `.png.import` 均保持 `compress/mode=0`、`mipmaps/generate=false`；
     - 分层无四只手残留、桌下无躯干底线穿帮、气泡不遮挡 `!!!`、`return F012` 与 `idle F001` 水平偏差 ≤ 5px；
     - **V3 `base` `F025..F044` 全部 20 帧切割动作零舌头像素残留**（已全面替换为 `focus_smile` 闭嘴微笑）。
3. **表情替换同步修订记录（`focus_lick` → `focus_smile`）**：
   - 用户反馈吐舌版本不自然，已弃用吐舌设计；
   - 新增闭嘴微笑表情 `focus_smile`（基于 `neutral_closed` 改为轻微弯曲的闭合嘴线，保持 `Mouth = Head Opening` 与 `tiny` 双豆眼，零舌头、不张口、不夸张），并保留 `focus_lick` 作为兼容别名指向同一闭嘴微笑实现；
   - 已定向重建 `stone_cutting_v3_base`（`F025..F044` 全部 20 帧更新）及全部 V3/V4 预览图与故事板，未影响任何已验收深张嘴几何及冻结基线资产。
3. **人工目检视觉 QA 抽样**：
   - 已逐帧目检 `base/F001`、`base/F011`、`base/F028`、`base/F036`、`multifacet_prism/F006`、`split_pair/F006`、`dud_plain/F006`、`cracked_mixed/F006`、`return/F012`，以及 `stone_cutting_v3_storyboard.png` 与 `stone_cutting_v3_branch_overview.png`，确认全部画面干净、连贯、无穿帮。
