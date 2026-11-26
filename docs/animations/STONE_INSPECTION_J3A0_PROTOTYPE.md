# STONE_INSPECTION_J3A0_PROTOTYPE — J3-A0 手电开灯 + 像素光束 + 放大镜局部放大试制

- 仓库：`1019zita/flork-godot-prototype`
- 分支：`feat/stone-inspection-j3a0-prototype`（自 PR #5 合并后的 main `a8d118c` 切出；已通过 PR #6 合并进入 `main`，合并提交 `c92e804`）
- 基线：已验收的 `stone_inspection` 12 关键姿态（SI-03/SI-04 冻结版）
- 性质：**试制验证轮（J3-A0，已验收并合入 `main`）**——只验证两个增强效果是否成立，不是整组正式完工，不接 manifest、不接 Godot 状态机（正式 73 帧生产序列见 `docs/animations/STONE_INSPECTION_J3A_PRODUCTION.md`）

## 一、试制内容与目录

| 段 | 目录 | 帧 |
|---|---|---|
| A. 手电筒开灯动作 + 像素光束 | `assets/animations/stone_inspection_prototype/flashlight_toggle_test/` | F01–F06（每帧附独立 `fx/` 与 `arms/` 图层源） |
| B. 放大镜局部 2× 放大 | `assets/animations/stone_inspection_prototype/magnifier_zoom_test/` | M01–M03（每帧附独立 `held/` 图层源） |
| 元数据 | `assets/animations/stone_inspection_prototype/j3a0_frames.json` | 帧状态表 + 光束参数 + 22 项检查结果 |

预览图：

- `docs/animations/previews/stone_inspection_j3a0_flashlight_test.png`（六帧总览，OFF/ON 状态标注）
- `docs/animations/previews/stone_inspection_j3a0_magnifier_test.png`（M01/M02/M03 对比 + 镜内 4× 内容裁切）
- `docs/animations/previews/stone_inspection_j3a0_summary.png`（综合说明图）

生成器：`tools/animation/generate_stone_inspection_j3a0_prototype.py`（独立脚本，只读复用已验收的关键姿态生成器 `generate_stone_inspection_key_poses.py` 的实测锚点与构图原语；**绝不写回 `stone_inspection_preview/`**，输出隔离由 `output_isolation` 检查强制）。

## 二、手电筒试制段（A）：帧语义表

| 帧 | 状态 | 画面语义 | 光束 | 拇指 |
|---|---|---|---|---|
| F01 | `off` | 手电刚拿出，未开灯 | **无**（fx 层 0 光束像素，检查强制） | 无 |
| F02 | `off` | 握柄调整，拇指靠近尾帽按钮 | 无 | 拇指尖距按钮实测 3.6px（接近未接触） |
| F03 | `off` | **拇指按压尾帽按钮** | 无 | 拇指尖距按钮 0.6px（按压接触） |
| F04 | `ignite` | **灯光亮起**（短促点燃闪光） | 短光束（45% 长度、60% 宽度）+ 灯头 3px 点燃火花 | 按住 |
| F05 | `on` | 光束稳定，原石表面被照亮 | 全长梯形光束 + 石面受光亮斑 | 按住 |
| F06 | `on` | 进入稳定照射姿态，观察点确认 | 全长梯形光束 + 亮斑 + 琥珀色观察点标记 | 按住 |

- 基准姿态沿用已验收的 P03 照射手（腕 `(316,116)`，手电旋转至发光端对准原石表面细节目标 `(247.3,133.5)`），表情 `focus_smile`，原石静置于 `(218,110)`。
- **按钮语义**：按钮 = 手电尾帽红色像素簇（`prop_flashlight.png` 实测 `BUTTON_LOCAL`），经旋转矩阵变换到每帧的绝对位置；拇指为石板灰小椭圆 + 黑描边连线（配色同已验收的握持掌）。"关灯→按键→开灯"三态由程序化检查强制（`F01/F02/F03_beam_off`、`F03_thumb_press`、`F04+ beam_present`）。

## 三、光束如何构成（像素梯形光束，透明感版）

> SI 反馈修订：初版实心光束太密、盖住了后面的石头；第二轮把光束整体调淡并改为**稀疏透光填充**——硬 Alpha 下用"留缝"实现透明感，石头纹理与裂纹从光束像素的缝隙里透出。

- **起点**：真实发光端（灯头像素切片质心，`beam_origin_at_emitter` 检查实测偏差 2.5px ≤ 4）；起点前移 2px 让开灯面。
- **几何**：短梯形/微锥形，总长 63px（止于原石表面，不是探照灯），发光端宽 6px，前端宽 30px（前端略宽于后端，`beam_trapezoid_front_wider` 检查强制：前端切片跨度 28px > 尾端 8px）。
- **三层色块**（由外到内，整体调淡）：
  - 外层 `RGB(244,208,120)` 淡琥珀——**只画边界点**（每切片两端），奇数切片整条跳过 = 抖动虚线锥体轮廓；
  - 中层 `RGB(252,228,168)` 淡暖黄——**棋盘格稀疏填充**（沿切片隔一像素画一点，约 50% 覆盖），石面从缝隙透出；
  - 内芯 `RGB(255,244,220)` 近白米色——实心窄条（50% 长度、收窄），表示灯头最近处的亮。
- **透明感量化**：`beam_see_through` 检查强制 光束像素数 / 实心锥面积 = 覆盖率 ≤ 0.55（当前实测 0.47，初版实心为 ~0.92）。
- **边缘衰减**：宽度按 2px 台阶量化（锯齿阶梯），外层虚线 + 中层棋盘 = 稀疏衰减；**无模糊 alpha、无柔焦羽化、无半透明**，全部硬 Alpha `{0,255}`。
- **点燃帧（F04）**：长度 45%、宽度 60% 的短光束 + 灯头 3 像素火花，与 F05 的稳定全光束形成"刚亮 → 稳定"的对比。
- **光束语义**：终点落在**未加工原石的表面裂纹细节区**，F05/F06 在石面绘制受光亮斑（近白+淡黄小椭圆 = 表面被照亮、细节更明显），F06 追加琥珀色观察点标记（沿用已验收语义）。**无任何绿色发光**（`fx_no_jade_green` 检查：六帧 fx 层绿色主导像素 = 0）。

## 四、放大镜局部放大如何实现

- **M01（采用方案）**：与已验收 P08 逐字节一致（`M01_matches_accepted_P08` 检查强制）——透视空心镜（玻璃按颜色规则掏空，锈色镜框 + 黄色框缘高光保留）+ 玻璃圆内 2× NEAREST 放大的原石皮壳贴图（以表面细节目标为中心裁 16×16 → 32×32）。
- **M02（对比方案）**：不透明白镜片（旧观感），用于和 M01 对照"白色圆盘"与"观察细节"的差别。
- **M03（位置跟踪验证）**：镜头与放大内容**同时**右移 6px——镜内内容改为新位置的 2× 放大贴图，证明"镜内内容与镜片实际位置一致"的规则可推广。
- **来源可验证**：`lens_zoom_provenance` / `lens_zoom_tracks_position` 检查把镜内像素与"原石局部裁切的 2× NEAREST 重采样"在玻璃圆内逐像素比对，证明镜内内容**确实来自原石局部**而非随机图案；`lens_zoom_vs_opaque_diff` 检查确认 M01 与 M02 的镜内容差异 ≥120px。
- 放大仅用 NEAREST（无模糊、无半透明渐变）；镜框与高光保留且不遮内容。

## 五、建议保留到正式动画的效果

1. **三层暖色梯形光束 + 2px 台阶边 + 外层抖动**：像素语言成立，颜色分层读得出"灯亮"，建议作为正式 `stone_inspection` 的 fx 帧规则。
2. **"尾帽按钮 + 拇指按压"的开灯语义**：三态（无拇指 / 接近 / 按压）在像素尺度可读，建议正式化时沿用"按钮 = 尾帽红像素锚点"的实测方式。
3. **点燃帧的短光束 + 灯头火花**：与稳定帧形成明确时序差，建议保留为开灯过渡帧。
4. **受光亮斑 + 琥珀观察点**：作为"照亮反馈"语义清晰，无绿色见肉暗示。
5. **镜内 2× NEAREST 皮壳贴图 + 内容跟随镜头位置**：已验证可推广到任意镜头位置。

## 六、仍需研究者拍板的点

1. **光束长度/宽度**：当前 64px 长、前端 30px 宽（止于原石表面）。若希望更短（只在灯前一小段）或更宽（罩住半块石头），只需调 `BEAM_LEN / BEAM_W0 / BEAM_W1`。
2. **光束配色**：当前米黄/暖黄/琥珀三阶；如需更"冷白"或更"橙"，属调色板常量替换。
3. **按钮位置**：当前语义为尾帽按压（真实手电习惯）；若研究者想要"筒身侧按钮"，需重测锚点并调整拇指路径。
4. **拇指尺寸**：当前为缩小版石板灰掌（7×5px）；正式版可考虑专用拇指像素画。
5. **镜内放大倍率**：2× 已可读；3× 颗粒更粗、"放大感"更强，是否升级由研究者定。
6. **点燃帧时长**：正式动画中 F04 短闪帧建议停留 80–120ms，需在整组时序里确认。

## 七、程序化检查结果（22/22 PASS）

```
hard_alpha_and_readable              PASS  all prototype PNGs decode, alpha in {0,255}
output_isolation                     PASS  prototype dir disjoint from the accepted deliverable
F01/F02/F03_beam_off (3 项)          PASS  OFF 帧光束像素 = 0
F04/F05/F06_beam_present (3 项)      PASS  ON 帧光束像素 162/543/529 >= 150
beam_origin_at_emitter               PASS  beam start vs emitter off=2.5px <= 4
beam_trapezoid_front_wider           PASS  front spread 28px > rear spread 8px
beam_short_cone                      PASS  span 63px <= 68
beam_see_through                     PASS  coverage 0.47 <= 0.55（透明感门槛）
F01_thumb_state                      PASS  thumb absent (nearest slate px 17.7px)
F02_thumb_approach                   PASS  thumb tip 3.6px from button (approaching)
F03_thumb_press                      PASS  thumb ON button 0.6px <= 2
F06_marker_on_target                 PASS  amber marker off target 0.6px <= 3
fx_no_jade_green                     PASS  green-dominant px = 0 across all flashlight fx
M01_matches_accepted_P08             PASS  M01 identical to the accepted P08 composition
lens_zoom_provenance                 PASS  lens content == 2x NEAREST stone crop (inside lens disc)
lens_zoom_vs_opaque_diff             PASS  zoom vs opaque lens differing px = 436 >= 120
lens_zoom_tracks_position            PASS  shifted-lens content == 2x crop at shifted target
accepted_deliverable_untouched       PASS  accepted dir 119 PNGs, generator never writes there
checks: 22/22 passed, 0 failed
```

## 八、边界确认

- 未修改冻结 Flork 母版、`build_stone_cutting_v3.py`、`build_flork_expression_atlas.py`、既有 `stone_cutting` 动作组、J2A 素材、已验收的 `stone_inspection_preview/` 交付（生成器不写该目录，`output_isolation` 强制）。
- 未接 manifest、未动 AnimationController / AnimationRegistry / Godot 场景。
- 所有新 PNG 硬 Alpha `{0,255}`；生成无随机源，重复执行逐字节一致（见验收记录）。
