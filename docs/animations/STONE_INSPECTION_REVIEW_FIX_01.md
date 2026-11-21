# STONE_INSPECTION_REVIEW_FIX_01 — SI-01 鉴石关键姿态接触返修

> **SI-02 取代说明（2026-11-21）**：本文档的接触几何、拆分结构、收纳遮挡与检查框架仍然有效；但被检对象已在后续轮 `STONE_INSPECTION_REVIEW_FIX_02.md` 中从开窗原石 `win_small_peek.png` 切换为未加工原石 `raw_medium_block.png`，"开窗中心 / beam_hits_window / lens_on_window / 绿色火花 / LOOKS GOOD" 等语义均已按"未加工原石鉴石"阶段重写。本文保留作为接触几何轮的返修记录，文中涉及开窗石的描述以 SI-02 文档为准。

- 仓库：`1019zita/flork-godot-prototype`，PR #5，分支 `feat/stone-inspection-key-poses`
- 基线：`f29dcb0`（首轮十个关键姿态原型）
- 返修范围：仅修复首轮视觉验收的六项接触/朝向/收纳问题；不扩展动作组、不开始完整动画
- 生成器：`tools/animation/generate_stone_inspection_key_poses.py`（重写）
- 结果：12 个关键姿态（新增 P07B、P10B 辅助姿态），45/45 程序化检查通过，15/15 回归测试通过
- 状态：接触几何部分已被研究者接受；被检对象语义由 SI-02 修正

## 一、首轮问题与本轮处置总览

| # | 首轮验收问题 | 本轮处置 |
|---|---|---|
| 1 | 手电筒没有可信的手掌握持 | 新增实测 `grip_anchor`（灯管中段质心）与 `hand_contact_region`；持握帧由 `place_rotated_aiming` 解算旋转把掌心钉在握柄上；前景手改为锁定母版同源的石板灰握持掌（黑色线条手指在深色道具上不可读） |
| 2 | 原石没有可信的双手托举 | 新增 `support_left/right` 支承区；P04/P05/P06 双手掌压在石体下侧两翼并与石像素实际交叠（56/65/14/13px），石底悬空于桌面上方 |
| 3 | 手电筒照射方向与持握状态不一致 | 光束起点改为真实发光端（灯头 3 列像素质心），并用像素切片质心反向校验；光束终点钉在开窗质心（偏差 0px） |
| 4 | P06 只是开窗颜色变化，没有真实转向 | P06 改用基础原石 180° NEAREST 旋转变体：轮廓、裂纹、高光、开窗位置全部真实翻转（与基础图像素差异 107%），不是平移/重着色 |
| 5 | 放大镜悬浮，手掌没有握住手柄 | 新增 `handle_grip_anchor`（手柄末端远侧质心）；P08 右手掌心钉在手柄末端（偏差 1.4px），镜片玻璃正对开窗（偏差 3.7px）且远离脸部；持握朝向使用镜像派生（手柄朝右下），源 PNG 不变 |
| 6 | P10 没有真实桌后遮挡和释放过程 | P10 重做为双手在桌后沿同时释放两件工具（张掌手指与工具保持释放接触），低于后沿的道具像素 100% 被桌体遮挡（泄漏 0px）；另加 P10B 空手撤回帧，与 P01 逐字节一致，直接接 Idle |

## 二、接触锚点模型

禁止仅凭 arm_target 坐标摆姿态。三件道具的全部锚点由 `measure_flashlight/measure_magnifier/measure_stone` 从资产像素实测，生成器据此解算道具放置与检查判定：

### Flashlight（2×，56×28）

- `grip_anchor = (25.2, 16.8)`：灯管中段（去掉灯头与尾帽）不透像素质心。持握帧腕点必须落在该点（P03/P05 阈值 2.5px）。
- `beam_origin = (48.0, 15.0)`：右侧灯头 3 列像素质心，即真实发光端。光束多边形顶点钉在该点。
- `hand_contact_region`：灯管包围盒 `x8..42, y10..24`（本地 2×），掌-柄像素交叠判定区。
- 持握朝向：`place_rotated_aiming` 把「握柄→发光端」局部轴旋转到「腕点→目标」方向，先镜像/旋转后按锚点反解贴图位置；P03 约 `-171.7°`，P05 约 `172.7°`（由开窗位置决定）。
- 桌后收纳态（P02/P10）：手电为未旋转收纳朝向，仅上半部露出桌面后沿，指尖从上方扣住可见的握柄顶部。

### Rough Stone（1.35×，49×43）

- `window_center = (25.4, 22.0)`：开窗绿色像素质心；180° 变体实测为 `(22.6, 20.0)`。
- `com = (24.2, 23.0)`；`support_left_box = (5,21)-(23,45)`、`support_right_box = (26,21)-(44,45)`（本地）。
- 托举帧（P04/P05/P06）：左腕 `(222,129)`、右腕 `(258,129)`，掌心石板灰椭圆压住石体下侧两翼；石底 `y≈127` 悬空（阈值 `<140`，不触桌面有效区）。
- P06 朝向变体：`rotate(180, NEAREST, expand)` 作用于基础原石，硬 Alpha 保持 `{0,255}`；开窗随轮廓一起真实翻转。

### Magnifier（2×，52×36）

- `lens_center = (31.7, 15.8)`，玻璃半径约 12px；`handle_grip_anchor = (5.8, 27.8)`（手柄末端远侧三分之一像素质心）。
- 持握朝向：水平镜像派生（`ImageOps.mirror`，NEAREST 硬 Alpha），手柄末端变为 `(45.2, 27.8)`，右手可自然从右下握柄。源 PNG 不变。
- P08 放置：`lens_center` 钉在开窗上方 4px（玻璃完整罩住开窗），右腕 `(269,139)` 扣住手柄末端。
- 桌后收纳/取放（P07B/P10）：镜像朝向，手柄末端露在遮挡线上方供指尖扣握。

## 三、逐姿态前后对比

前后对比总览图：`docs/animations/previews/stone_inspection_review_fix_before_after.png`（左列 f29dcb0 原图，右列本轮新图）。逐姿态说明：

### P02 伸手取手电筒（返修）

- 前：手臂 target `(300,128)` 落在桌面高度，手指与桌后手电的握柄无像素接触，"接触"只靠绿色十字标记。
- 后：右手越过桌后沿，腕点 `(265,116)`，石板灰掌压在露出后沿的握柄顶部上（可见区交叠 152px）；手电下半部 `Y≥124` 全部被桌体遮挡（泄漏 0px）；删除假接触十字标记。
- 遮挡：手电在 `rear_props`（桌后道具层），被 `scene_table`（桌体遮挡层）盖住；手臂除后沿 4px 卷指带外全部在遮挡线上方。

### P03 手持手电筒（返修）

- 前：手电 `(282,94)` 与手 `(304,117)` 分离，光束从灯尾 `(286,108)` 逆向射出。
- 后：手电被右掌真正扣住（腕-握柄 0.4px，掌-柄交叠 309px），工具完全离开收纳位（`held_props` 空中搬运层）；光束从真实发光端 `(293.9,120.8)` 射向桌面原石开窗 `(243.9,131.9)`（终点偏差 0px）。

### P04 双手承托原石（返修）

- 前：右腕 `(272,126)` 落在石体外侧，左手贴近石底但手型不可读，原石贴脸且悬空感弱。
- 后：原石 `(216,90)` 明显离开桌面（石底 y=127，低于桌面后沿 3px、高于静置底边 19px），左手 `(222,129)`/右手 `(258,129)` 两只石板灰掌压住石体下侧两翼（交叠 56/65px）；手电落在桌面 `(300,124)`。

### P05 左手托石右手照窗（返修）

- 前：光束横向扫过石头上方，起点不在发光端，火花偏离开窗。
- 后：左手掌承托原石（交叠 56px），右掌扣握手电（0.6px/306px），光束从发光端 `(292.4,118.1)` 直达托举原石的开窗 `(241.4,112.0)`（偏差 0px），火花以开窗质心为中心。

### P06 真实转向（返修）

- 前：同一张原石 PNG 平移 + 开窗矩形重着色到左上，轮廓完全不变。
- 后：基础原石 180° 旋转变体，轮廓、裂纹走向、高光、开窗位置全部真实改变（像素差异 107%，开窗位移 4.2px）；双手继续承托；删除了"桌上手电向上斜射"的物理错误光束，改为火花标记新开窗位。

### P07 放回原石（拆分）

- 前：一张图同时压着"放下手电、放回原石、取出放大镜"三个动作，读不出任何单一动作。
- 后：P07 只做一件事——左手 `(234,112)` 把原石压回静置锚点 `(218,110)`（与 P01 完全一致，接续 Idle 状态），手电保持桌面 `(300,124)`；掌-石接触 49px。

### P07B 取出放大镜（新增辅助姿态）

- 放大镜以镜像朝向藏在桌后，镜身露出后沿、手柄末端 `(350.8,119.8)` 可握；右腕 `(351,116)` 指尖扣住可见手柄（交叠 96px），桌下像素零泄漏。为 P08 的"右手握柄"提供真实来源。

### P08 放大镜检查开窗（返修）

- 前：放大镜 `(240,89)` 悬浮在脸前，手 `(263,124)` 与手柄无接触，左手未参与。
- 后：右腕 `(269,139)` 扣住手柄末端（1.4px/交叠 100px），左掌 `(224,130)` 稳住原石左翼，镜片玻璃 `(243.8,128.2)` 正对开窗 `(243.4,132.0)`（偏差 3.7px，开窗在玻璃圆内），镜心远离脸部（y=128 ≥ 108）。

### P09 满意表情候选（保持参考）

- 未修改：输出与 f29dcb0 逐字节一致（`baseline_unchanged` 检查）。

### P10 双手释放工具入桌后（返修）

- 前：手电与放大镜直接出现在桌后位置，无释放、无过程、手电还画了错误光束。
- 后：左手 `(265,116)` 释放手电（`(240,112)` 下沉中）、右手 `(351,116)` 释放放大镜（`(306,95)` 下沉中），张掌手指与两件工具保持释放接触（38/66px）；低于后沿的道具像素 100% 被桌体遮挡（泄漏 0px）；手臂无穿桌沿像素。

### P10B 手臂撤回恢复 Idle（新增辅助姿态）

- 空手站姿 + 原石静置，与 P01 逐字节一致（`idle_handoff` 检查），验证 P10→Idle 的最终接续。

## 四、图层与遮挡关系

本轮核对 Authoring Z-order 后，预览层结构扩展为显式五类角色（文件名不变者沿用）：

| 顺序 | 层文件 | 角色 | 说明 |
|---|---|---|---|
| 1 | `legs.png` | 桌后双腿层 | 不变 |
| 2 | `body.png` | 躯干与表情层 | 自定义手臂姿态时原臂按需剥离 |
| 3 | `rear_props.png` | **桌后道具层** | 收纳中/收纳中的手电、放大镜 |
| 4 | `scene_table.png` | **桌体遮挡层** | 木桌+桌布+立牌，绘制在桌后道具之上，天然遮挡 `Y≥124` 的桌后像素 |
| 5 | `table_props.png` | **桌面道具层** | 落桌手电、放大镜、原石 |
| 6 | `held_props.png` | **空中搬运道具层** | 手中原石/手电/放大镜（原 `stone_held` 泛化） |
| 7 | `arms_fg.png` | **前景手臂层** | 石板灰握持掌 + V3 同源手臂图元 |
| 8 | `fx.png` | 光束/火花/气泡层 | 光束起点 = 发光端 |

- 遮挡机制：`rear_props` 排在 `scene_table` 之下，任何低于遮挡线 `Y=124` 的桌后道具像素被桌面盖住（P02/P07B/P10 三处检查 `uncovered_below=0px`）。
- 手臂边界：收纳交互只允许指尖卷入后沿 4px（`arms_above_table_edge` 检查），避免前景手臂画在桌面之前。
- 旧 `stone_held.png` 层源文件保留在原处（不再参与合成），可随时从 f29dcb0 回滚；回滚历史同样覆盖全部被替换的层源与预览图。

## 五、自动化检查结果

生成器内置 45 项像素级检查（`run_checks`），从合成层与道具独立层取样，不读取 metadata 的 contact 坐标；任一失败即退出码 1。本轮输出：

```
ALL hard_alpha_{0,255}       PASS  all PNGs binary alpha
P01 baseline_unchanged       PASS  bytes == f29dcb0
P09 baseline_unchanged       PASS  bytes == f29dcb0
P10B idle_handoff            PASS  P10B == P01 bytes
P02 stow_occlusion           PASS  visible_above=420px, uncovered_below=0px
P02 arms_above_table_edge    PASS  arm px below edge in storage span = 0
P02 stow_grip_distance       PASS  wrist->grip 7.4px <= 10.0
P02 stow_grip_overlap        PASS  152px fingertip-on-visible-grip >= 4
P03 grip_distance            PASS  wrist->grip 0.4px <= 2.5
P03 grip_pixel_overlap       PASS  309px palm-on-grip >= 4
P03 beam_origin_at_emitter   PASS  emitter-slice centroid (293.6,122.5) vs beam origin (294, 121) off=1.8px <= 4
P03 beam_hits_window         PASS  beam target->window 0.0px <= 3
P04 stone_airborne           PASS  stone content bottom y=127 < 140
P04 stone_support_l          PASS  56px hand-on-stone >= 4
P04 stone_support_r          PASS  65px hand-on-stone >= 4
P05 grip_distance            PASS  wrist->grip 0.6px <= 2.5
P05 grip_pixel_overlap       PASS  306px palm-on-grip >= 4
P05 stone_airborne           PASS  stone content bottom y=127 < 140
P05 stone_support_l          PASS  56px hand-on-stone >= 4
P05 beam_origin_at_emitter   PASS  emitter-slice centroid (292.4,118.1) vs beam origin (293, 115) off=3.1px <= 4
P05 beam_hits_window         PASS  beam target->window 0.0px <= 3
P06 stone_airborne           PASS  stone content bottom y=125 < 140
P06 stone_support_l          PASS  14px hand-on-stone >= 4
P06 stone_support_r          PASS  13px hand-on-stone >= 4
P07 stone_rest_continuity    PASS  stone pos (218, 110) == idle anchor (218, 110)
P07 stone_place_contact      PASS  49px hand-on-stone >= 2
P07B stow_grip_distance      PASS  wrist->handle 4.5px <= 10.0
P07B stow_grip_overlap       PASS  96px fingertip-on-visible-handle >= 4
P07B stow_occlusion          PASS  visible_above=928px, uncovered_below=0px
P07B arms_above_table_edge   PASS  arm px below edge in storage span = 0
P08 handle_grip_distance     PASS  wrist->handle 1.4px <= 2.5
P08 handle_grip_overlap      PASS  100px palm-on-handle >= 4
P08 hand_not_on_lens         PASS  wrist->lens 27.4px >= 17.9
P08 lens_on_window           PASS  lens->window 3.7px, window inside glass=True
P08 lens_not_at_face         PASS  lens y 128 >= 108
P10 stow_occlusion           PASS  visible_above=132px, uncovered_below=0px
P10 arms_above_table_edge    PASS  arm px below edge in storage span = 0
P10 stow_grip_distance       PASS  wrist->handle 7.3px <= 10.0
P10 stow_grip_overlap        PASS  66px fingertip-on-visible-handle >= 4
P10 stow_occlusion           PASS  visible_above=812px, uncovered_below=0px
P10 arms_above_table_edge    PASS  arm px below edge in storage span = 0
P02 draw_out_process         PASS  P02 stowed visible=420px -> P03 carried visible=787px
P06 real_orientation_change  PASS  pixel diff 107% of stone, window moved 4.2px
P10 release_contact_l        PASS  38px fingertip-on-tool >= 2
P10 release_contact_r        PASS  66px fingertip-on-tool >= 2
checks: 45/45 passed, 0 failed
```

回归与边界执行记录：

| 项 | 结果 |
|---|---|
| 15 项既有回归测试（`tests/test_stone_cutting_v3_qa.py` 8 项 + `tests/test_flork_mouth_v4.py` 7 项） | **15/15 通过**（`15 passed in 0.72s`） |
| 冻结资产与生成器 | `git diff` 为空：`assets/characters/locked/`、`assets/props/`、`assets/gems/`、`assets/scene/`、`tools/build_stone_cutting_v3.py`、`tools/build_flork_expression_atlas.py`、`stone_cutting_v3_*` 全部未修改 |
| AnimationRegistry / AnimationController / manifest | 未创建、未修改（本轮仍无 `stone_inspection/manifest.json`） |
| 硬 Alpha | 全部新增/重生成 PNG（含旋转、镜像派生）为 `{0,255}` |
| Godot 导入测试 | **未执行**——本机无 Godot 可执行程序（`godot`/`godot4` 均不在 PATH）；如需执行请在具备 Godot 4.x 的环境运行既有导入测试 |

## 六、仍然存在的视觉风险（交研究者复核）

1. **石板灰握持掌的风格**：为了在深色道具上读出手掌，前景手改为锁定母版 `flork_locked_hold_gem.png` 同源的石板灰掌 + 黑描边，与 V3 既有黑色三指线条手不同。若研究者认为应保持纯黑线条手，需要回退 `_draw_grip_hand`（会重新引入"手在深色道具上不可读"的问题）。
2. **P02/P07B/P10 的"半收纳"读法**：道具只露出后沿以上 6–32px，且深色手电在白身上对比有限；放大镜明显（928px 可见），手电较含蓄（420px/132px 可见）。若要更夸张的"从桌后拽出"感，需要把收纳位整体上移或加大露出量。
3. **P06 的 180° 转向是单帧极值**：真实转腕需要 P05→P06 之间的中间角度补帧（本帧只证明朝向确实改变，不表达旋转过程）。
4. **托举石的左右臂展**：右腕 `(258,129)` 距肩约 61px，接近 V3 既有姿态的上限（press_lever 70px）；若研究者觉得右臂偏长，可将原石右移 4–6px 换取更短臂展（会同时微调 P05 光束角）。
5. **放大镜玻璃不透明**：P08 玻璃盖住开窗后开窗本身不可见（源资产玻璃不透明）；如需"透过镜片看到开窗"的表达，需要派生半透明玻璃层——本轮未做，避免引入半透明 Alpha 破坏硬 Alpha 约束。
6. **P07B→P08 的换握**：P07B 从桌后握住手柄末端、P08 握的是同一末端但道具已完全离开桌后；中间的"提起换向"属补帧工作。
7. **手电收纳方位**：为让双手都能在臂展内完成释放，手电收纳位放在身体中轴后方 `(240,106..112)`、放大镜在右侧 `(306,92..95)`；与首轮的"手电偏右收纳"不同，属本轮的主动改动。

## 七、交付物清单

- `tools/animation/generate_stone_inspection_key_poses.py`：重写（接触模型 + 派生朝向解算 + 45 项检查 + 6 张审阅图）
- `assets/animations/stone_inspection_preview/`：P01–P10 姿态图更新、新增 `P07B.png`/`P10B.png`、96 个层源图、`pose_layers.json`（含锚点、放置参数、检查结果）
- `docs/animations/previews/`：五张既有审阅图重生成 + 新增 `stone_inspection_review_fix_before_after.png`
- `docs/animations/STONE_INSPECTION_STORYBOARD.md` / `STONE_INSPECTION_ASSET_SPEC.md`：同步 12 姿态、锚点模型与图层角色
- 本文档：`docs/animations/STONE_INSPECTION_REVIEW_FIX_01.md`

下一步：等待研究者重新视觉验收；通过后再讨论完整动作组的补帧与 manifest 接入。
