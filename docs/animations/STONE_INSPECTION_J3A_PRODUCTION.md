# STONE_INSPECTION_J3A_PRODUCTION — J3-A 全量逐帧动画制作

- 仓库：`1019zita/flork-godot-prototype`
- 分支：`feat/stone-inspection-j3a-production`（原自 `main` `a8d118c` / PR #5 切出，现已合入包含 PR #6 的最新 `main` `c92e804`）
- 性质：正式制作阶段（J3-A）——把已验收的关键姿态方案（PR #5）+ 已合入 `main` 的 J3-A0 确认 FX 规则（PR #6），制作成完整 73 帧 `one_shot` 逐帧动画并补齐 Godot `AnimationRegistry` 接入清单
- 状态：**已验收并合入 `main`（PR #7 `cc06841`）；第二阶段（`chore/remove-superseded-assets`）完成生成器解耦与废弃原型引用清理**（73 张完整帧与 584 张分层源图逐字节零改动；公共锚点/绘图辅助已迁入 `tools/animation/stone_inspection_common.py`，`"PROMISING?"` 气泡已迁入 `assets/dialogue_bubbles/bubble_preliminary_look.png`，`manifest.json` 仅移除已废弃的 `j3a_prototype_ref` 字段）

## 一、交付概览

| 项 | 值 |
|---|---|
| 总帧数 | **73 帧**（`F001–F073`；遵循 J3-A1 工具桌下收纳生命周期：桌下→取出→手持→收回桌下，全程不放桌面；手电归位后才取放大镜；保留 6 帧弹跳 `"PROMISING?"` 气泡与手部遮挡握持） |
| 段落划分 | A:10 / B:8 / C:10 / D:9 / E:16 / F:20（合计 73 帧） |
| 播放 | `one_shot`，`base_fps = 6`，单帧 `167 ms`，73 帧实际总时长 **`12191 ms`**（约 **12.19 秒**），`on_complete = "idle"` |
| 输出 | `assets/animations/stone_inspection/frames/F001..F073.png`（480×280，硬 Alpha `{0,255}`，附 73 个 Godot 无损无 Mipmap `.import` 文件） |
| 图层源 | `assets/animations/stone_inspection/layers/F001..F073/`（每帧 8 层：`legs` / `body` / `rear_props` / `scene_table` / `table_props` / `held_props` / `arms_fg` / `fx`，共 **584 张**） |
| Manifest | `assets/animations/stone_inspection/manifest.json`（schema 1.0，含完整 73 条按序 `frames` 数组 `frames/F001.png`..`frames/F073.png`；`trigger: manual hotkey "i"`, `ui_visible: true`, `order: 17`；未改变桌宠默认点击触发切石 V3） |
| 预览 | `stone_inspection_j3a_contact_sheet.png`（73 帧全览）、`stone_inspection_j3a_segment_breakdown.png`（73 帧六段分解）、`stone_inspection_j3a_preview.gif`（6 fps 循环预览） |
| 生成器 | `tools/animation/generate_stone_inspection_j3a_production.py`（只读复用关键姿态生成器的实测锚点；每帧独立参数化构图；内置注册表契约校验） |
| 检查与测试 | 生成器内置 **24/24 PASS**；manifest 定向单元测试 **5/5 PASS**；既有回归 **15/15 PASS**；Godot 4.7.2 无头导入与完整 73 帧播放回位验证 **PASS** |

## 二、段落与帧范围（73 帧）

| Segment | 帧 | 全局帧号 | 内容 | 表情 |
|---|---|---|---|---|
| A 取出手电（未开灯） | A01–A10 | F001–F010 | `idle` → 右手伸向桌后 → 指尖勾住收纳中的手电 → 提出桌沿（出桌沿即呈照射朝向，不在画面内翻转换向）→ 携持上移至照射走廊 → 稳定持握（未开灯，握柄一直在右下侧） | A01–A10 `neutral_closed` |
| B 按键开灯 + 初步照射 | B01–B08 | F011–F018 | 拇指接近尾帽按钮（0.72）→ 按压（1.0）→ 按住蓄势 → **点燃**（45% 短束 + 灯头火花）→ 光束稳定照亮石面 → 光斑沿皮壳扫过两点 → 回锁裂纹细节 + 琥珀观察点 | B01–B08 `focus_smile` |
| C 托石 + 打灯观察 | C01–C10 | F019–F028 | 左手伸向石侧 → 指尖贴住左下翼 → 手指探入石底 → 原石离桌上升（104→96→90）→ 左手托定 → 光束跟随上升的石面 → 微调观察 → 观察点确认 | C01–C10 `focus_smile` |
| D 转石查看另一面 | D01–D09 | F029–F037 | 持石稳定 → **真实 30° 步进旋转**（0→30→60→90→120→150→180，每帧独立 NEAREST 重渲染）→ 光束逐帧跟随旋转后的裂纹目标 → 另一面观察点确认 | D01 `focus_smile`，D02–D09 `skeptical` |
| E 关灯放石 + 收手电回桌下 + 取放大镜 | E01–E16 | F038–F053 | 另一面确认（E01）→ 第二按关灯（E02）→ 关灯稳定（E03）→ 左手放回原石（E04–E06 经 135°→90°→45° 回落，E07 放稳桌面）→ 右手持未开灯手电直接收回桌下（E08–E10 携行 3 帧 + E11 沿桌后沿释放 1 帧 + E12–E13 完全隐没归位）→ 右手从桌下取出放大镜（E14 抓柄提出，E15–E16 携行持握，手柄朝右下） | E01–E02 `skeptical`，E03–E16 `neutral_closed` |
| F 放大镜检查 + 初判 + 收放大镜回桌下 | F01–F20 | F054–F073 | 放大镜横移接近原石（F01–F02 过石前不透明）→ 入石范围后左手扶石、**镜内 2× 放大内容出现且跟随镜位**（F03–F07，其中 F04/F07 落定 P08 检查位、F05/F06 左右扫视）→ F08 转 `happy`（落定 P08）→ F09–F14 **`"PROMISING?"` 气泡停留 6 帧并轻微上下弹跳**（剥离翡翠闪光）→ F15–F16 携放大镜直接移向桌后（不放桌面，手柄始终朝右下）→ F17–F18 桌后沿张手释放 → F19 放大镜完全归位、右手收回 → F20 空手回 Idle（**F073** 与 P01 逐字节一致） | F01–F07 `confused`，F08–F14 `happy`（无翡翠闪光），F15–F20 `neutral_closed` |

## 三、手电开灯逻辑（正式版）

1. Segment A 全程**未开灯**（`fx` 层 0 光束像素，检查强制）。
2. B01 拇指接近尾帽按钮（实测按钮锚点 = 尾帽红色像素簇，经手电旋转矩阵映射到每帧绝对位置），B02 按压（拇指尖距按钮 ≤2px），B03 按住蓄势。
3. B04 **点燃**：45% 长度、60% 宽度的短光束 + 灯头 3 像素火花；B05 起全长稳定。
4. E02 **第二次按压**，E03 起光束关闭（`toggle_semantics` 检查强制 25 个开灯帧与计划完全一致，`B04–E01` / `F014–F038` 之外全部无光束）。

## 四、光束规则（沿用已合入 main 的 J3-A0 方案）

- **起点**：真实发光端（灯头像素切片质心），每帧随手电旋转解算；`beam_origin_at_emitter` 检查 25 个开灯帧最差偏差 `2.8px <= 4`。
- **几何**：`BEAM_LEN = 64` 像素参数生成的短梯形，尾宽 6px → 前端 30px。
- **三层透光**（J3-A0 修订版）：外层淡琥珀 `244,208,120` 抖动虚线轮廓 + 中层淡暖黄 `252,228,168` 棋盘格稀疏填充 + 内芯近白 `255,244,220` 实心窄条；宽度 2px 台阶量化。`beam_see_through` 检查最差覆盖率 `0.52 <= 0.55`（石头从光束缝隙透出）。
- **受光反馈**：光束前端落点绘制近白+淡黄受光亮斑；确认帧追加琥珀色观察点标记。全程无绿色（`fx_no_jade_green`：全部 73 帧 `fx` 层绿色主导像素 = 0）。
- **跟随**：光束目标逐帧绑定“当前被检石面的裂纹目标”——B 段照桌面原石、B06–B07 沿皮壳扫视、C 段跟随上升石面、D 段跟随旋转后的另一面目标。

## 五、放大镜放大规则（正式版）

- 镜片在原石范围外时保持**不透明镜片**（接近与收回途中）；镜片中心进入原石内容包围盒后**透视 + 2× NEAREST 放大内容出现**（`lens_zoom_gate` 检查强制开/关与位置一致）。
- 镜内内容**逐帧跟随镜位**：每帧重新裁切“镜心对应的原石局部”并 2× NEAREST 重采样（`lens_zoom_provenance` 检查全部 **12 个放大帧** `F03–F14` / `F056–F067` 镜内像素与重采样逐像素一致，排除镜框自身像素）。
- `F04`、`F07`、`F08`（全局 `F057`、`F060`、`F061`）落定于已验收 P08 检查位（镜心 `247.8, 129.2`，`P08_settle_exists` 检查强制）；`F05`、`F06`（`F058`、`F059`）为镜内左右扫视帧；`F09–F14`（`F062–F067`）在略微抬高的检查位上展示 6 帧弹跳 `"PROMISING?"` 气泡。

## 六、表情切换时机（实测自 `j3a_production.json`）

| 段落帧 | 全局帧 | 表情 | 触发 |
|---|---|---|---|
| A01–A10 | F001–F010 | `neutral_closed` | 从桌下取出手电 |
| B01–D01 | F011–F029 | `focus_smile` | 按键开灯、打灯照射、托石及转石起始 |
| D02–E02 | F030–F039 | `skeptical` | 转石审视另一面至第二次按压关灯 |
| E03–E16 | F040–F053 | `neutral_closed` | 放回原石、手电收回桌下、取出放大镜 |
| F01–F07 | F054–F060 | `confused` | 放大镜接近并在石面上细查皮壳 |
| F08–F14 | F061–F067 | `happy`（组合期剥离翡翠闪光） | 初判定格与 `"PROMISING?"` 6 帧弹跳气泡（F09–F14） |
| F15–F20 | F068–F073 | `neutral_closed` | 放大镜收回桌下并空手回到平静 |

## 七、工具生命周期（桌下收纳）与 Idle 回接

本版本严格遵循 **J3-A1 工具生命周期规则**：所有工具均遵循 **桌下收纳（`stowed`）→ 取出/释放过渡（`drawing`）→ 手持（`held`）→ 收回过渡（`drawing`）→ 桌下收纳（`stowed`）**，**全程绝不将工具放在桌面**，且**手电完全归位后才取出放大镜**：

- **手电筒生命周期**：`A01`（F001）处于 `stowed` → `A02–A05`（F002–F005）经桌后沿 `drawing` 取出 → `A06–E10`（F006–F047）全程 `held`（含关灯放石后携回桌后沿）→ `E11`（F048）沿桌后沿张手释放（`drawing`）→ `E12`（F049）起进入 `stowed` 完全隐没。
- **放大镜生命周期**：`A01–E13`（F001–F050）保持 `stowed`（确认 `F049 < F051`，手电归位先于放大镜取出）→ `E14`（F051）沿桌后沿抓柄取出（`drawing`）→ `E15–F16`（F052–F069）全程 `held` 且手柄保持朝右下（镜像朝向，无中途翻转）→ `F17–F18`（F070–F071）移至桌后沿张手释放（`drawing`）→ `F19`（F072）完全归位（`stowed`）、右手收回。
- **Idle 回接**：`F20`（**F073**）双工具完全 `stowed`、空手自然站立，`idle_handoff` 检查确认 **F073 与 P01 逐字节一致**，由 `on_complete = "idle"` 直接无缝回接 `idle`。

## 八、逐帧制作方式说明

每一帧由独立的姿态参数（双腕位置、拇指相位、石料位置/旋转角、手电旋转与瞄准目标、光束开关与目标、放大镜镜心与放大开关、表情、气泡）经同一 8 层栈构图管线渲染：

- 手臂/手：V3 同源图元逐帧重绘（腕点变化 → 上臂/前臂/肘部逐帧重解算；握持为石板灰掌，拇指为缩小版石板灰椭圆）；
- 原石：托举位移逐帧重绘；转石为**每帧独立 NEAREST 旋转**（30° 步进），非平移/插值；
- 手电：逐帧按瞄准目标解算旋转（aim 旋转矩阵）或显式携带角度；
- 光束/观察点/受光亮斑：逐帧重绘于 `fx` 层；
- 放大镜：逐帧按镜心解算位置并重采镜内放大内容；
- 无任何帧间像素插值、无位移复用旧帧。

## 九、历史修订沿革（Historical Revisions — 仅作过程归档）

> 以下为 PR #7 评审期间已演进替代的历史中间轮次记录，当前有效资产与规则一律以正文 73 帧版本为准：

1. **历史初版（`b778075`，64 帧）**：初版完成六段逐帧构图，当时曾包含工具放桌面与结尾双手同时收工具的旧流程（F064 回 Idle），**已废弃**。
2. **历史修订轮 1–3（`2fa71f4` / `ed691a4` / `7c79d0c` / `bae656e`，68 帧）**：引入锚点驱动手部、移除手电出槽转向扫动、加入手部遮挡握持、将 `"PROMISING?"` 气泡延长为 6 帧弹跳、统一放大镜手柄朝右下；当时仍沿用旧的桌面中转与 F068 回 Idle，**已被下一轮生命周期修正替代**。
3. **当前动画资产定型轮（`371e0c2`，73 帧 J3-A1）**：彻底废除桌面放工具与结尾双手拾起旧流程，改为“桌下收纳 → 取出 → 手持 → 收回桌下”且手电先归位再取放大镜，末帧 F073 与 P01 逐字节一致。
4. **本轮接入修复与文档统一（PR #7 小修）**：合入包含 PR #6 的最新 `main`（`c92e804`），修复 `write_manifest()` 缺失 `frames` 数组的实际接入缺项（输出 73 条按序帧与 `duration_ms = 167`，总时长 `12191 ms`），补齐 `AnimationRegistry` 契约正/负面检查，完成 Godot 4.7.2 无头导入与完整播放回位验证，并统一所有交付文档与预览图标题（73 张完整帧与 584 张分层源图字节零改动）。

## 十、尚未完成的问题 / 风险点

1. **可见桌面窗口的人眼交互验收仍待研究者确认**：本轮已在 Windows 环境通过 Godot 4.7.2 无头导入及完整 73 帧运行时脚本验证（加载、热键 `i` 触发、完整播放回 `idle`、默认切石 V3 触发均通过），但无头模式不替代可见桌面窗口下的实际视觉观感、穿透体验与右键/HUD 操作手感，需研究者本机目视确认后再决定是否合并 PR #7。
2. **D 段旋转帧的手掌接触**在中间角度按放宽阈值（≥2px）通过；托/转/检查帧的手部与石体重叠部分已按研究者要求被石体遮挡（握持视觉）——旋转中石体轮廓在手掌处变化，个别帧贴合像素较少；如需更强贴合可后续微调腕点。
3. **B06–B07 扫视点**为皮壳上两处固定表面点；如需更多扫视位可后续扩展。
4. **GIF 预览为 6 fps 循环**（loop），实际 Godot 播放为 `one_shot`。

## 十一、检查与测试结果

1. **生成器内置检查：24/24 PASS**（`assets/animations/stone_inspection/j3a_production.json` 的 `checks` 字段）：
   - 视觉与语义（12 项）：`frames_hard_alpha_canvas`、`frame_order_complete`、`toggle_semantics`、`beam_origin_at_emitter`、`beam_see_through`、`fx_no_jade_green`、`thumb_press_semantics`、`stone_support_continuity`、`lens_zoom_provenance`（12 帧）、`lens_zoom_gate`、`P08_settle_exists`、`idle_handoff`（`F073 == P01`）。
   - Manifest 真实注册表契约（4 项）：`manifest_structure`（含 `frames` 非空与 `hotkey='i'`）、`manifest_frames_complete`（有且仅有 73 条按序帧 `frames/F001.png..F073.png`）、`manifest_frames_valid`（全路径可解析、文件存在、尺寸匹配、`duration_ms = 167`、总时长 `12191 ms`）、`manifest_negative_cases`（8/8 非法用例拒绝：缺失/空 `frames`、缺 `file`、零/负/非数值/布尔 `duration_ms`、缺失 PNG）。
   - J3-A1 工具生命周期与隔离（8 项）：`no_table_placement`、`tool_state_valid`、`flashlight_state_continuity`、`magnifier_state_continuity`、`tool_order`（`F049 < F051`）、`tabletop_absence`、`magnifier_flip_continuity`、`accepted_deliverable_untouched`。
2. **Python 单元测试套件：20/20 PASS**（`tests/test_stone_inspection_manifest.py` 5/5 PASS + `tests/test_flork_mouth_v4.py` 7/7 PASS + `tests/test_stone_cutting_v3_qa.py` 8/8 PASS）。
3. **重生成可重复性与原资产未变核验**：两次连续运行生成器，全部 **662 个生成文件**（73 帧 + 584 分层源图 + `manifest.json` + `j3a_production.json` + 3 份预览文件）**662/662 逐字节一致**；与修复前（`371e0c2`）对比，73 张完整帧 **0 变更**、584 张分层源图 **0 变更**、GIF **0 变更**，仅 2 张静态预览图因同步标题/段落注记更新。
4. **Godot 4.7.2 无头导入与运行时验证：PASS**：
   - 导入：`Godot_v4.7.2-stable_win64_console.exe --path . --headless --import --quit` 退出码 `0`，为 73 张生产帧生成无损无 Mipmap `.import` 文件（`compress/mode=0`, `mipmaps/generate=false`）。
   - 运行时脚本验证（加载真实 `res://scenes/main.tscn`）：`AnimationRegistry` `0 errors` 扫描加载 24 个动作含 `stone_inspection`（73 帧 / `12191 ms` / `base_fps=6` / `one_shot` / `on_complete=idle` / `hotkey="i"`）；动态 HUD 按钮 `BtnAnim_stone_inspection` 正常创建；模拟热键 `I` 成功触发并完整播完全部 73 帧（实测耗时 `12061 ms`，遍历全部 73 个唯一帧号），触发 `sequence_completed` 后自动回到 `idle`；随后调用默认主触发 `trigger_primary_action()` 仍正常触发 `stone_cutting_v3_base` 及 V3 随机展示抽样。

## 十二、边界确认

- 未修改：冻结角色母版、`build_stone_cutting_v3.py`、`build_flork_expression_atlas.py`、`stone_cutting` / `stone_cutting_v2` / `stone_cutting_v3` / `idle` 冻结动作组、J2A 资产、已合入 `main` 的 `stone_inspection_preview/`（PR #5）与 `stone_inspection_prototype/`（PR #6）交付、`scripts/`、`scenes/` 与 `project.godot`。
- 保持当前 73 帧与 584 张分层源图零改动；保持默认左键点击触发切石 V3 的行为不变；PR #7 保持待审查状态，未自动合并。
