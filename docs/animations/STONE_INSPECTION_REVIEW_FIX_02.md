# STONE_INSPECTION_REVIEW_FIX_02 — SI-02 阶段语义修正（未加工原石版）

- 仓库：`1019zita/flork-godot-prototype`，PR #5，分支 `feat/stone-inspection-key-poses`
- 基线：`89bd771`（SI-01 返修后的关键姿态）
- 修正范围：仅 stone_inspection 的阶段语义（被检对象、检查目标、打灯/放大镜表达、P09 结果表达）；不扩展动作组、不开始完整动画
- 生成器：`tools/animation/generate_stone_inspection_key_poses.py`（SI-02 修订）
- 结果：12 姿态全部改用未加工原石，48/48 程序化检查通过，15/15 回归测试通过
- 状态：**等待研究者重新视觉验收**，未合并

## 一、为什么原版语义不对

`stone_inspection` 是切石/磨石**之前**的鉴石环节：老板对**未加工原石**打灯、用放大镜看皮壳和裂纹，做"值不值得切"的前置判断。而 SI-01 及之前实现把被检对象设成了 `win_small_peek.png`（已经开窗、露出翠肉的原石），整套模型围绕"绿色开窗中心"建立：

- `measure_stone()` 用绿色像素求 `window_center`；
- 光束"命中开窗"、放大镜"对准开窗"、火花以开窗为中心；
- P09 用绿色钻石 + "LOOKS GOOD" 表达"已确认好料"。

这在叙事上是"开窗料复查"，不是"鉴石"。本轮把整个检查对象和目标语义迁移到未加工原石，同时**完整保留 SI-01 的握持、托举、拆分、收纳遮挡与检查框架**。

## 二、本轮选择的未加工原石

**选用 `assets/gems/rough_stones/raw_medium_block.png`（首选候选，直接采用）。**

| 候选 | 画布 | 内容 bbox | 评估结论 |
|---|---|---|---|
| `raw_medium_block.png` | 36×32 | x4..32, y5..27 | **采用**。与原 `win_small_peek.png` 画布和内容包围盒完全一致，SI-01 的静置锚点 `(218,110)`、托举位 `(216,90)`、左右支承区、双手腕点全部原样沿用，零几何回归；轮廓为圆钝块状，皮壳带裂纹与明暗带，桌面/手持状态清晰可读，适合打灯与放大镜检查，且与后续切石（同一石头进刀）叙事衔接最自然 |
| `raw_angular_crest.png` | 38×34 | x4..34, y3..30 | 备选未用：画布不同，需要重新推导全部支承/托举几何，且尖脊轮廓在托举姿态下与手掌读法冲突 |
| `raw_round_egg.png` | 36×32 | x4..32, y4..28 | 备选未用：蛋形轮廓缺乏明显裂纹特征，"表面细节观察"的可读性弱于 medium_block |

选择依据按评审优先原则逐条成立：尺寸兼容（同画布同 bbox）、轮廓可读、适合打灯/放大、切石叙事衔接。

## 三、inspection target 的定义方式

旧 `window_center`（绿色像素质心）整体删除，替换为 **`surface_detail_target`（表面细节观察区）**，由 `measure_stone()` 从原石像素稳定计算，规则如下：

1. 取不透明像素（alpha ≥ 128）并剔除黑色轮廓（RGB 均 < 70）得到"皮壳像素"；
2. 从内容包围盒四边内收 2px，只保留内部像素（去掉轮廓环干扰）；
3. 剔除底部 5 行（接地阴影带，不是表面细节）；
4. 在内部皮壳像素的亮度（0.299R+0.587G+0.114B）分布中取 **最暗 12% 分位以下** 的像素簇 = 裂纹/阴影细节簇；
5. 该簇的质心即 `surface_detail_target`，簇包围盒即 `detail_zone`。

实测（1.35× 工作尺度）：`surface_detail_target = (29.3, 23.5)`，`detail_zone = (10,12)-(41,31)`（77 像素的裂纹簇，对应原石皮壳上贯穿的裂纹线）。规则完全是像素分析，无手写坐标；对三个候选原石均能稳定求出结果（见生成器内同一函数）。180° 旋转变体的目标随 `xform_point` 精确变换（SI-01 已验证的映射）。

## 四、打灯与放大镜目标的改变

### 打灯（P03 / P05）

- 光束仍然从**真实发光端**射出（SI-01 的 `beam_origin_at_emitter` 检查保留），终点改为 `surface_detail_target`：P03 命中桌面原石裂纹 `(247.3,133.5)`，P05 命中托举原石裂纹 `(245.3,113.5)`，偏差均 0.0px（检查改名 `beam_hits_surface`）。
- 旧绿色 `fx_green_sparkle` 火花全部移除，替换为**琥珀色菱形观察点标记**（`draw_inspection_marker`，亮琥珀 `245,158,11` + 暗琥珀芯），语义为"受手电照亮的皮壳细节/裂纹可疑点"。检查 `neutral_inspection_marker` 强制 P05/P06 石区绿色火花像素为 0 且琥珀标记存在。
- 光束本身仍是细光线（硬 Alpha 下无大面积光晕），无"绿色透光=见肉"的暗示。

### 放大镜（P08）

- 镜片对准 `surface_detail_target`（检查改名 `lens_covers_surface_detail`：镜心-目标 4.3px，目标在玻璃圆内）。
- **镜片可读性改进（派生 hollow 镜）**：`derive_hollow_magnifier()` 把翻转持握镜的玻璃按**颜色规则**掏空——玻璃填充为淡蓝/白（蓝通道 ≥ 红通道且亮度 >500）置 alpha 0，金属镜框（锈色）与框缘黄高光（红 > 蓝）保持不透明。半径规则不可行（玻璃非正圆，实测半径法会残留玻璃），颜色规则一次掏净。
- 玻璃下方粘贴 `magnified_surface_patch()`：以目标为中心裁原石 16×16 区域、2× NEAREST 放大、按玻璃圆裁剪——镜片内呈现**放大的原石皮壳纹理**，明确"镜下仍是这块原石的表面"，像素风、硬 Alpha、无模糊。
- `prop_magnifier.png` 源文件未动；派生只发生在生成器内。检查 `lens_see_through` 强制玻璃中心区开放且贴图存在。
- 右手腕点改为**吸附实测手柄锚点**（`snap_hand`），道具定义握点而非硬编码腕点（`handle_grip_distance` 0.4px）。

## 五、P06 转石语义

保留 180° 旋转派生（真实几何朝向变化，检查 `real_orientation_change`：像素差异 105%、表面目标位移 11.8px），叙事改为"**查看原石另一面 / 另一角度的皮壳**"：观察点标记落在旋转变换后的另一侧裂纹位置。这是关键姿态级别的方向变化，不是完整三维转腕动画；中间角度属后续补帧工作。

## 六、P09 结果表达

- 表情保留 `happy`（"有兴趣、觉得有戏"），删除结论性表达：
- 绿色钻石 + "LOOKS GOOD" 气泡 → **派生预览气泡 `bubble_preliminary_look.png`**："PROMISING?"（暗琥珀 5×7 像素字）+ 琥珀钻石图标。框体/尾巴结构逐像素取自冻结的 `bubble_looks_good.png`（只复制不修改），图标为绿钻同形重着色。文件放在 `assets/animations/stone_inspection_preview/`（预览期派生物），不进冻结的 `assets/dialogue_bubbles/`。
- 绿色火花 → 琥珀观察点标记（落在原石裂纹上）。
- 语义 = "初步看好、值得切一刀试试"，不是"已确认好料"。检查 `preliminary_verdict_semantics` 强制 fx 层无旧绿色火花、有琥珀标记、派生气泡存在。

## 七、新旧前后对比

对比图：`docs/animations/previews/stone_inspection_review_fix_before_after.png`（左列 `89bd771` = SI-01 开窗语义，右列本轮未加工原石语义；覆盖 P03/P05/P06/P08/P09 五个语义变化姿态）。P02/P04/P07/P07B/P10/P10B 仅随石料替换自动更新（握持/托举/收纳几何不变）。

材料语义说明图（新增）：`stone_inspection_material_semantics.png` — 三联板：被弃用的开窗石、在用的未加工原石（含 detail zone 框与目标标记）、镜内 2× 放大内容。

## 八、自动化检查结果

检查从 45 项调整到 **48 项**（删除随开窗语义失效的 f29dcb0 字节比对，新增材料语义检查），全部通过：

```
ALL hard_alpha_{0,255}             PASS  all PNGs binary alpha
ALL raw_material_no_window_green   PASS  raw block green-window pixels = 0 == 0, src=assets/gems/rough_stones/raw_medium_block.png
P10B idle_handoff                  PASS  P10B == P01 bytes
P02 stow_occlusion                 PASS  visible_above=420px, uncovered_below=0px
P02 arms_above_table_edge          PASS  arm px below edge in storage span = 0
P02 stow_grip_distance             PASS  wrist->grip 7.4px <= 10.0
P02 stow_grip_overlap              PASS  152px fingertip-on-visible-grip >= 4
P03 grip_distance                  PASS  wrist->grip 0.3px <= 2.5
P03 grip_pixel_overlap             PASS  309px palm-on-grip >= 4
P03 beam_origin_at_emitter         PASS  emitter-slice centroid (293.7,123.1) vs beam origin (294, 122) off=1.6px <= 4
P03 beam_hits_surface              PASS  beam target->surface detail 0.0px <= 3
P04 stone_airborne                 PASS  stone content bottom y=127 < 140
P04 stone_support_l                PASS  56px hand-on-stone >= 4
P04 stone_support_r                PASS  65px hand-on-stone >= 4
P05 grip_distance                  PASS  wrist->grip 0.2px <= 2.5
P05 grip_pixel_overlap             PASS  307px palm-on-grip >= 4
P05 stone_airborne                 PASS  stone content bottom y=127 < 140
P05 stone_support_l                PASS  56px hand-on-stone >= 4
P05 beam_origin_at_emitter         PASS  emitter-slice centroid (292.5,116.9) vs beam origin (293, 115) off=1.9px <= 4
P05 beam_hits_surface              PASS  beam target->surface detail 0.0px <= 3
P06 stone_airborne                 PASS  stone content bottom y=125 < 140
P06 stone_support_l                PASS  14px hand-on-stone >= 4
P06 stone_support_r                PASS  13px hand-on-stone >= 4
P07 stone_rest_continuity          PASS  stone pos (218, 110) == idle anchor (218, 110)
P07 stone_place_contact            PASS  49px hand-on-stone >= 2
P07B stow_grip_distance            PASS  wrist->handle 4.5px <= 10.0
P07B stow_grip_overlap             PASS  96px fingertip-on-visible-handle >= 4
P07B stow_occlusion                PASS  visible_above=928px, uncovered_below=0px
P07B arms_above_table_edge         PASS  arm px below edge in storage span = 0
P08 handle_grip_distance           PASS  wrist->handle 0.4px <= 2.5
P08 handle_grip_overlap            PASS  92px palm-on-handle >= 4
P08 hand_not_on_lens               PASS  wrist->lens 27.9px >= 17.9
P08 lens_covers_surface_detail     PASS  lens->surface detail 4.3px, detail inside glass=True
P08 lens_not_at_face               PASS  lens y 129 >= 108
P08 lens_see_through               PASS  hollow glass open px in centre 11x10=110, zoom patch=on
P10 stow_occlusion                 PASS  visible_above=132px, uncovered_below=0px
P10 arms_above_table_edge          PASS  arm px below edge in storage span = 0
P10 stow_grip_distance             PASS  wrist->handle 7.3px <= 10.0
P10 stow_grip_overlap              PASS  66px fingertip-on-visible-handle >= 4
P10 stow_occlusion                 PASS  visible_above=812px, uncovered_below=0px
P10 arms_above_table_edge          PASS  arm px below edge in storage span = 0
P02 draw_out_process               PASS  P02 stowed visible=420px -> P03 carried visible=787px
P06 real_orientation_change        PASS  pixel diff 105% of stone, surface target moved 11.8px
P10 release_contact_l              PASS  38px fingertip-on-tool >= 2
P10 release_contact_r              PASS  66px fingertip-on-tool >= 2
P09 preliminary_verdict_semantics  PASS  jade-green sparkle px=0 (must be 0), amber marker px=16 (>=1), derived bubble=on
P05 neutral_inspection_marker      PASS  green sparkle px on stone area=0 (must be 0), amber marker px=16 (>=1)
P06 neutral_inspection_marker      PASS  green sparkle px on stone area=0 (must be 0), amber marker px=16 (>=1)
checks: 48/48 passed, 0 failed
```

检查项变更对照：

| SI-01 | SI-02 | 说明 |
|---|---|---|
| `beam_hits_window` | `beam_hits_surface` | 目标从开窗中心改为表面裂纹细节 |
| `lens_on_window` | `lens_covers_surface_detail` | 同上 |
| `baseline_unchanged`（P01/P09 vs f29dcb0） | 移除 | 被检石料本身是本轮变更对象；P01 的 Idle 构图保留但石料正确地换成原石 |
| — | `raw_material_no_window_green` | 被检原石含 0 个开窗绿色签名像素（新增，直接编码本轮语义） |
| — | `lens_see_through` | 玻璃中心开放 ≥80px 且放大贴图存在（新增） |
| — | `preliminary_verdict_semantics` / `neutral_inspection_marker` | P05/P06/P09 无绿色火花、有琥珀观察点、派生气泡存在（新增） |
| `idle_handoff`（P10B == P01） | 保留 | Idle 接续设计不变，字节级验证继续成立 |

回归执行：`tests/test_stone_cutting_v3_qa.py` + `tests/test_flork_mouth_v4.py` = **15/15 通过**。冻结资产（角色母版、全部 props/gems/scene/bubbles 源 PNG、`build_stone_cutting_v3.py`、`stone_cutting_v3_*`）经 `git diff` 验证零修改。Godot 导入测试仍未执行（本机无 Godot，与 SI-01 相同）。

## 九、仍然存在的视觉风险（交研究者复核）

1. **放大倍率的表达强度**：镜内是 2× NEAREST 像素放大，倍率感偏温和；如需更强的"放大"暗示可提高 zoom（会放大到 3×，颗粒更粗）。
2. **裂纹目标的视觉显著性**：`surface_detail_target` 落在裂纹簇质心，但裂纹线本身在 1.35× 下较细；若研究者希望打灯点更"有戏"，可把目标规则改为明暗对比最强的局部（当前是最暗簇，语义是"找裂"）。
3. **P09 气泡为预览期派生资产**：`bubble_preliminary_look.png` 的像素字与既有气泡字体同源同风格但为程序重绘；若后续进入正式资产管线，需要美工确认或重绘该气泡。
4. **P01 石料外观变化**：Idle 起始帧的石料从开窗石换成原石（本轮的应有之义），SI-01 的"逐字节一致"检查随之退役；若 downstream 有依赖旧 P01 外观的地方需知悉。
5. **P02/P10 的手电收纳位不变**：石料替换后，手电在身体中轴后方 `(240,106..112)` 的收纳位与原石静置位 `(218,110)` 的间距仍然较近（两物左缘相距约 22px），不重叠但视觉偏挤；如需调整收纳位要同步 P02/P07B/P10 的手部吸附逻辑。
6. **180° 转向仍是极值帧**：P05→P06 之间缺少转腕中间帧（本轮明确不补）。

## 十、交付物清单

- `tools/animation/generate_stone_inspection_key_poses.py`：SI-02 修订（石料切换、surface_detail_target 规则、hollow 镜 + 放大贴图、琥珀观察点、派生气泡、48 项检查、7 张审阅图）
- `assets/animations/stone_inspection_preview/`：12 姿态图全部重生成（改用原石）、96 层源图、`pose_layers.json`（含新目标定义与检查结果）、新增派生气泡 `bubble_preliminary_look.png`
- `docs/animations/previews/`：六张既有审阅图重生成 + 新增 `stone_inspection_material_semantics.png`
- `docs/animations/STONE_INSPECTION_ASSET_SPEC.md` / `STONE_INSPECTION_STORYBOARD.md`：同步未加工原石语义
- `docs/animations/STONE_INSPECTION_REVIEW_FIX_01.md`：加注 SI-02 取代开窗语义
- 本文档：`docs/animations/STONE_INSPECTION_REVIEW_FIX_02.md`

下一步：等待研究者重新视觉验收；通过后再讨论补帧与 manifest 接入。仍未开始 J3 或任何加工状态机工作。

> **SI-03 后记（2026-11-21）**：验收收尾轮 `STONE_INSPECTION_REVIEW_FIX_03.md` 追加了三项修正——P09 `happy` 表情自带的翡翠闪光十字在组合期剥离（冻结表情库不动）、P05/P06/P09 的全 FX 层翡翠绿扫描检查（手电光束调色板白名单）、P10/P10B 收纳交接态与最终收纳态契约的文档明确；检查由 48 项增至 51 项，全部通过。本文的检查数字 48 项为 SI-02 当时快照。
