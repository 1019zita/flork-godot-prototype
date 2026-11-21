# STONE_INSPECTION_REVIEW_FIX_03 — SI-03 最终验收收尾

- 仓库：`1019zita/flork-godot-prototype`，PR #5，分支 `feat/stone-inspection-key-poses`
- 基线：`c4dd6ac`（SI-02）
- 范围：三项验收收尾（P09 绿色十字排查、P10/P10B 收纳语义核对、PR 与文档数字同步）；不重新设计动作组
- 结果：51/51 像素检查通过，15/15 回归测试通过，两次确定性重生成 126 张 PNG 逐字节一致，冻结资产零修改
- 状态：**关键姿态设计冻结，等待研究者最终合并决定**；未合并

## 一、本轮发现的问题

| # | 问题 | 定性 |
|---|---|---|
| 1 | P09 头部右侧仍有绿色十字闪光 | **真实问题，已修正**。来源不是旧火花素材、不是生成器遗留特效，而是冻结表情库 `build_flork_expression_atlas.py` 第 558-559 行：`happy` 表情自带 `COLOR_JADE (16,185,129)` 翡翠闪光十字装饰（表情条目注释"Happy [专用] 欣喜口 / 翡翠闪光"，为切石展示的"看到翡翠"时刻设计）。它绘制在 body 层（P09 实测 36px，x324..331 / y59..67），因此 SI-02 的 fx 层绿色检查抓不到它 |
| 2 | P10 预览中工具仍部分可见 | **非问题**。这是收纳交接态的预期表现（详见下文契约）；仅文档表述不够明确，已补充 |
| 3 | PR #5 描述仍是 SI-01 数据（10 姿态 / 80 图层 / 5 预览图 / 无检查套件） | **真实问题，已更新** |

## 二、P09 绿色十字的最终处理

- 处理方式：**生成逻辑移除，非 PNG 手工擦除**。生成器新增 `_strip_jade_accent()`：当姿态表情为 `happy` 时，在组合期把 body 层中绿色主导像素（绿通道明显高于红蓝，覆盖 `COLOR_JADE` 及其同族色）清零，再走常规硬 Alpha 管线。冻结的表情库文件零修改——这是鉴石生成器对锁定母版的组合期取舍，理由是：该翡翠闪光的叙事用途是切石展示的"见肉"瞬间，与本动作组"切石前初判"语义直接冲突。
- 保留：琥珀色观察点标记、`PROMISING?` 派生气泡、`happy` 表情的开心口型全部不变。
- 新增检查（3 项）：
  - `fx_no_jade_green`（P05/P06/P09）：**完整 FX 图层**扫描绿色主导像素（绿通道高出红蓝 ≥15 且 ≥60），手电光束调色板（`(214,251,232)`、`(130,220,185)`，文档中声明的合法光束色）白名单放行；实测三姿全部 0 违规。
  - `happy_expression_jade_accent_stripped`（P09）：body 层绿色主导像素 = 0。
  - `frame_green_only_scene_sign`（P09）：**整帧**绿色主导像素只允许出现在场景立牌区域（`SIGN_POS (34,174)` 起 84×56 内的绿钻装饰，合法场景素材），实测立牌外 0 像素。
- 检查总数 48 → **51**；SI-02 的旧 `preliminary_verdict_semantics`/`neutral_inspection_marker` 被上述更强检查取代（`preliminary_verdict_bubble` 保留气泡存在性断言）。

## 三、P10 / P10B 收纳状态契约（核对结论：几何正确，仅补文档）

对 `P10.png`、`P10B.png`、`layers/P10/*`、`layers/P10B/*`、`pose_layers.json` 与生成器逻辑的核对结果：

| 契约项 | 核对结果 |
|---|---|
| P10 双工具进入桌后收纳层 | ✅ 手电 `(240,112)`、放大镜 `(306,95)` 均在 `rear_props`（桌后道具层）；`table_props` 只有静置原石（992px），`held_props` 为空（0px），无道具残留在桌面层或空中持握层 |
| 工具上部允许露出、下部必须被遮挡 | ✅ 后沿 `Y=124` 以上可见 944px（手电 132px + 放大镜 812px 的露出顶部）；以下 828px **全部**被 `scene_table`（桌体遮挡层）盖住，泄漏 0px（`stow_occlusion` 检查强制） |
| 释放接触、无悬空握持 | ✅ 张掌手指（开合 0.62 rad）腕点 `(265,116)`/`(351,116)`，指尖与可见工具顶部接触 38/66px（`release_contact_*` 检查强制）；手臂无低于后沿 4px 卷指带的像素（`arms_above_table_edge` 强制） |
| P10B 恢复空手 Idle | ✅ `rear_props`/`held_props`/`arms_fg` 全部 0px（工具完全归位、手臂撤回），整帧与 `P01.png` **逐字节一致**（`idle_handoff` 检查） |
| 几何调整 | **无需**——契约已满足，未为"让工具完全消失"而改动任何摆放；仅修订 Storyboard / Asset Spec / Review Fix 02 的表述 |

状态定义（已写入 `STONE_INSPECTION_STORYBOARD.md` 专节"P10 / P10B 收纳状态契约（SI-03 明确）"）：

- **P10 = 收纳交接态**：双手仍处于释放过程中，工具上部允许在桌后沿以上露出，下部被桌体遮挡，指尖保持释放接触。
- **P10B = 最终收纳态**：工具完全归位、空手撤回，逐字节回到 Idle 起点。

## 四、PR #5 描述与文档数字同步

- PR #5 描述已从 SI-01 数据更新为当前事实：12 关键姿态（P01–P10 含 P07B/P10B）、96 张当前层源图（另有 10 张 SI-01 旧 `stone_held.png` 层原地保留、不参与合成）、7 张审阅预览图、51 项像素检查、15 项回归测试、派生资产清单（旋转原石/透视空心镜/PROMISING? 气泡/琥珀观察点）、冻结资产未动、未创建 manifest、Godot 导入未执行。
- 文档数字核对：`STONE_INSPECTION_STORYBOARD.md`、`STONE_INSPECTION_ASSET_SPEC.md` 已更新至 51 项检查；`STONE_INSPECTION_REVIEW_FIX_01.md`（45/45）与 `REVIEW_FIX_02.md`（48/48）为各轮历史快照，分别带有 SI-02 / SI-03 取代说明，保留不改写。仓库其他位置（README、集成报告）无 stone_inspection 过时数字。

## 五、自动化检查与回归结果

生成器检查 **51/51 PASS**（完整清单见 `pose_layers.json` 的 `checks` 字段）：

```
ALL hard_alpha_{0,255}                     PASS  all PNGs binary alpha
ALL raw_material_no_window_green           PASS  raw block green-window pixels = 0 == 0
P10B idle_handoff                          PASS  P10B == P01 bytes
P02/P07B/P10 stow_occlusion + arms_above_table_edge + stow_grip_*   PASS（收纳遮挡零泄漏）
P03/P05 grip + beam_origin_at_emitter + beam_hits_surface           PASS（握持与光束）
P04/P05/P06 stone_airborne + stone_support_l/r                      PASS（托举）
P07 stone_rest_continuity + stone_place_contact                     PASS（放回）
P08 handle_grip + hand_not_on_lens + lens_covers_surface_detail + lens_see_through  PASS（透视镜）
P06 real_orientation_change              PASS  pixel diff 105%, target moved 11.8px
P10 release_contact_l/r                  PASS  38/66px
P05/P06/P09 fx_no_jade_green             PASS  full-fx scan, beam palette allowlisted
P09 happy_expression_jade_accent_stripped PASS  body green px=0
P09 frame_green_only_scene_sign          PASS  outside sign box=0
P09 preliminary_verdict_bubble           PASS
checks: 51/51 passed, 0 failed
```

验收要求的其余各项：

| 项 | 结果 |
|---|---|
| 确定性重复生成 | **PASS**：连续两次生成，126 张 PNG（12 姿态 + 96 层源 + 10 保留旧层 + 派生气泡 + 7 审阅图）SHA-256 逐字节一致 |
| `python -m unittest tests/test_flork_mouth_v4.py tests/test_stone_cutting_v3_qa.py -q` | **15/15 OK**（0.604s） |
| PNG 尺寸/透明度/完整性 | **PASS**：12 姿态 + 96 当前层源全部 480×280、Alpha ⊆ {0,255}、全部可完整解码；派生气泡可解码 |
| P10B == P01 字节一致 | **PASS** |
| 冻结资产 | **PASS**：`git diff` 对 `assets/characters|props|gems|scene|dialogue_bubbles|effects|signs`、`build_stone_cutting_v3.py`、`build_flork_expression_atlas.py`、`stone_cutting_v3_*`、`project.godot` 为空 |
| `git diff --check` | **PASS**（无空白错误） |
| 逐帧目检 | **PASS**：P03/P05/P06/P08/P09/P10/P10B 最终预览逐帧查看确认（P09 无绿色十字、P10 收纳交接态、P10B 空手 Idle） |
| Godot 导入测试 | **未执行**：环境中仍无 Godot 可执行文件（与 SI-01/SI-02 一致，如实报告） |

## 六、冻结资产保护

- 未修改：角色母版、手电筒/放大镜/原石/桌子等全部 PNG 素材、`build_stone_cutting_v3.py`、`build_flork_expression_atlas.py`、既有 `stone_cutting` 动作组、`project.godot`。
- 未新建 manifest、未接入 AnimationRegistry、未改控制器或 UI、未新增动作组。
- `happy` 表情的翡翠闪光在**生成器组合期**剥离，冻结表情库文件未动（见第二节）。
- 全部派生图像（旋转原石、透视空心镜、放大贴图、PROMISING? 气泡、琥珀观察点）继续由生成器产生，硬 Alpha `{0,255}`。
- 未放宽任何既有检查阈值；本轮只新增检查。

## 七、实际修改的文件清单

- `tools/animation/generate_stone_inspection_key_poses.py`：新增 `_strip_jade_accent()` / `_is_green_dominant()` / `BEAM_COLOURS`、happy 组合期剥离、fx/帧级绿色检查、P09 契约检查（48 → 51 项）
- `assets/animations/stone_inspection_preview/P09.png` 及 `layers/P09/body.png`：绿色十字消失（其余 P09 资产不变）
- `assets/animations/stone_inspection_preview/pose_layers.json`：51 项检查结果
- `docs/animations/STONE_INSPECTION_STORYBOARD.md`：51 项数字、P10/P10B 行明确状态、新增"P10/P10B 收纳状态契约"专节
- `docs/animations/STONE_INSPECTION_ASSET_SPEC.md`：51 项数字、`_strip_jade_accent()` 派生说明
- `docs/animations/STONE_INSPECTION_REVIEW_FIX_02.md`：SI-03 后记
- 新增：`docs/animations/STONE_INSPECTION_REVIEW_FIX_03.md`（本文档）
- PR #5 描述：更新为当前交付事实（见第四节）

## 八、最终验收结论

三轮返修（SI-01 接触几何、SI-02 未加工原石语义、SI-03 收尾）后，`stone_inspection` 关键姿态组达到可冻结状态：

- 12 个关键姿态的叙事完整成立：未加工原石 → 桌后取手电 → 照皮壳裂纹 → 双手托石 → 转石看另一面 → 放回 → 取放大镜 → 透视镜看皮壳细节 → "PROMISING?" 初判 → 双手收纳交接（P10）→ 空手回 Idle（P10B）。
- 接触、遮挡、收纳、语义四类契约全部由 51 项程序化检查强制，确定性重生成可复现。
- 遗留问题清单（详见 REVIEW_FIX_02 第九节）：均不阻塞关键姿态冻结——Godot 导入测试未执行（环境无 Godot）、P05→P06 转腕中间帧待补、放大倍率/裂纹显著性等属后续逐帧阶段的调优项。

**stone_inspection 关键姿态设计就此冻结，可进入下一阶段完整逐帧动画制作。**

> **SI-04 后记（元数据收尾）**：生成器与 `pose_layers.json` 的版本标识由 SI-02 快照同步为 **SI-03**，六张当前状态预览图标题统一为 "SI-03 FINAL"（`stone_inspection_review_fix_before_after.png` 保留 SI-01→SI-02 历史对比语义，未改动）；Storyboard / Asset Spec 的交付表述同步为 SI-03 冻结版。验收复核：51/51 检查、15/15 回归、两次确定性重生成 119 张预览目录 PNG 逐字节一致、全部关键姿态/图层源/历史层/派生气泡 SHA-256 与 SI-03 基线完全一致（本轮 diff 仅含生成器版本字符串、6 张预览图、pose_layers.json 版本字段与文档表述）。
