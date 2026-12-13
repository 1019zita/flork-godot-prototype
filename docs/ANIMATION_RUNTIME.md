# Phase 2 & 2.1 Animation Runtime

> 状态：Phase 2.1 Spatial & Motion Reconstruction 已实现；正式业务状态机和资源转换 pipeline 仍未开始。
> 运行方式：Tauri 2 + WebView2 + TypeScript/Vite + inline SVG + GSAP 3.15.0。

## 1. 范围

本阶段重点修复场景空间关系、遮挡层级、手臂肘部真实关节拆分以及 Pickup / Place 动作与道具接触连续性。不包含正式业务状态机、切石/磨石完整流程、随机开石、粒子、Rive Runtime 或复杂物理。

## 2. 场景空间关系与语义锚点

- `WorkshopScene` 与角色 runtime SVG 统一在 `-45 -30 230 205` viewBox 下。
- 所有坐标均由可见轮廓测量推导（`src/animation/spatial-foundation.ts`），拒绝魔法数字平移：
  - `groundAnchorY`: `120.8`（地面接触面，老板双脚与桌腿底端均以此为基准）。
  - `characterFootLeft` / `characterFootRight`: `(51.33, 120.83)` / `(89.55, 120.56)`（误差 ≤ 0.24）。
  - `table`: 宽度 `146.28`，高度 `76.58`，中心 `(70.0, 90.3)`。桌腿底端在 `Y = 120.8`，桌面后沿 `Y = 60.73`，桌面前沿 `Y = 80.00`，桌布下摆 `Y = 108.2`。
  - `workSurface`: 桌面可放置区域 `X ∈ [22.0, 118.0]`, `Y ∈ [60.73, 80.00]`。
  - `raw_stone`: 宽度 `30.27`，高度 `22.93`，静止中心 `(88.0, 65.0)`，底部接触点 `Y = 74.07`（位于桌面工作面内）。
  - `digital_scale`、`marker`、`flashlight`：分别位于桌面左、中右、右侧，底部均贴合桌面工作面。

## 3. 分层与遮挡结构

通过统一 SVG DOM 层级实现精确遮挡，避免跨 SVG 容器 CSS z-index 割裂：

```text
flork__rig (viewBox: -45 -30 230 205)
├─ 1. flork__root (bodyOffset 驱动)
│  └─ flork__animation
│     ├─ flork__leg_right__slot / flork__leg_left__slot (双腿，站在地面上)
│     └─ flork__body__animation (躯干与面部，头部探出桌面上方)
├─ 2. workshop__table_layer (场景静止层)
│  └─ workshop-object-table (灰色桌布长方形桌子，遮挡老板双腿及腰部)
├─ 3. workshop__props_layer (场景静止层)
│  └─ 桌面道具 (电子秤、原石、记号笔、手电筒，陈列在桌面工作区域)
├─ 4. flork__arms_root (bodyOffset 驱动)
│  ├─ flork__arm_left__slot (左臂，探在桌面之上)
│  ├─ flork__arm_right__slot (右臂，探在桌面之上)
│  └─ workshop__held_layer (手部抓取道具层，抓取时原石移入此层，确保位于手部前方)
└─ 5. flork__debug_overlay (开发模式骨骼及锚点辅助线)
```

当老板静止或伸手时：
- 双腿位于桌布后方（被桌布自然遮挡）。
- 头部与上胸部探出桌面后沿（完全可见）。
- 双臂伸出至桌面上方，手部与原石均在桌面上层可见。
- 当老板被用户鼠标拖拽时，`flork__root` 与 `flork__arms_root` 同步随 `bodyOffset` 平移，双腿自然从桌后升起，桌子与桌面道具保持静止。

## 4. 手臂真关节拆分与自然动作

- 原始 `老板本体/flork.svg` 保持只读未改动（SHA-256: `2E9FDFBFF6E96869A2E1BC4700FB71F1B99AE406D882F6B8020BF020FA69B7FA`）。
- 运行副本 `public/assets/rigs/flork.svg` 中将手臂在肩腕共线中点 `(103.46, 58.95)` 拆分为：
  - `flork__arm_right__upper`：上臂，从肩部 `(96.24, 45.71)` 到肘部 `(103.46, 58.95)`。
  - `flork__arm_right__forearm`：前臂与手部，从肘部到腕部 `(110.67, 72.18)` 及手指。
  - 两段采用圆头端点重叠（`stroke-linecap: round; stroke-linejoin: round; stroke-width: 1.5875`），在静止 Rest Pose 下与原始单路径视觉轮廓 100% 吻合，零断裂、零缝隙。
- 运动学：
  - 伸手时上臂前旋、前臂绕肘关节顺时针屈曲（+108°），躯干前倾预备，手部沿自然弧线精准落在原石抓取点。

## 5. 道具接触模型（Pickup / Place）

严格遵循 `prop-contact-interaction` 规范：

### Pickup（抓取）
1. `Anticipation`（0.00s–0.12s）：躯干微向后反倾预备，原石保持桌面静止（`RESTING_ON_SURFACE`）。
2. `Reach`（0.12s–0.70s）：躯干前倾，手臂伸出接近原石，原石仍静止（`APPROACHING`）。
3. `Contact`（0.70s–0.85s）：手部到位贴合原石上方，减速停顿（`CONTACTING`）。
4. `Grasp`（0.85s）：手部抓取原石，计算空间无缝偏移，原石状态切入 `HELD`，层级移入 `workshop__held_layer`（位置突变为 0）。
5. `Lift`（0.85s–1.40s）：手臂提石抬起，躯干轻微后仰平衡重量，原石平滑跟随手部。
6. `Hold`（1.40s–1.65s）：在胸前稳定持握。

### Place（放下）
1. `Move & Lower`（0.00s–0.75s）：躯干前倾，手臂持石向桌面下放，平滑减速接近桌面。
2. `Contact`（0.75s–0.85s）：原石底部接触桌面表面（`Y = 74.07`），手部未脱离（`CONTACTING`）。
3. `Release`（0.85s）：手部解绑释放原石，原石状态切回 `RESTING_ON_SURFACE`，层级切回 `workshop__props_layer`，空间位置无缝保留。
4. `Settle`（0.85s–1.35s）：手部收回，躯干恢复中立直立，原石静止安放在桌面上。

## 6. Enhanced Animation Playground

- **Scrubber**：支持进度条实时拖拽进度与播放时间显示（`0.75s / 1.65s`）。
- **Speed Controls**：支持 `0.25×`、`0.5×`、`1×` 慢速及原速切换。
- **Anchors / Grip Overlay**：勾选后显现骨骼关节锚点（肩、肘、腕、髋）与手部 Attachment 锚点。
- **State Readouts**：实时显示 Action、State、Prop State（`RESTING ON SURFACE` / `APPROACHING` / `CONTACTING` / `HELD`）、Progress、Binding。

## 7. 验收与测试结果

- `pnpm test`：7 个测试文件、25/25 测试全部通过。
  - `spatial-contract.test.ts`：地面接触（误差 ≤ 0.24）、桌面接触（原石底部接触 74.07 位于 [60.73, 80.00]）、工作面范围校验、比例校验。
  - `prop-contact-continuity.test.ts`：抓取与解绑空间位移误差为 0、层级切换及状态流转。
  - `animation-lifecycle.test.ts`：Timeline 标签、0.25x/0.5x/1x 播放速度、Scrub 进度、快速连续触发重置。
- `pnpm build`：TypeScript 编译与 Vite 打包通过。
- `pnpm tauri dev`：实机透明窗口运行正常，老板双腿位于桌布后方、双脚触地，桌面道具与手部交互正常，原石跟随与放置平稳，无漂移。
- 详细用例规格参考 `docs/animation/ACTION_SPEC_PICKUP_PLACE.md`。

## 8. 老板正式状态包（2026-11-05）

已基于用户 Save 捕获母版完成 8 个静态关键姿态：waiting_idle、checking_stone、cutting_stone、marking_stone、polishing_jade、opened_green_success、failed_cut、closing_shop。上节测试数据是 Phase 2.1 历史记录；本轮构建通过，最新测试为 10 个文件、36/36。

- 运行时：`src/animation/boss-states/`；开发 Animation Playground 支持状态选择、独立保存/恢复与完整 JSON 导出。
- 交付：`states/<id>/scene.json`、`preview.png`、`README.md`；总入口 [状态包说明](../states/README.md)，完整证据 [QA](../states/QA.md)。
- 母版：`states/baseline.scene-layout.json`。历史 rig-local 角色偏移仅在读取捕获记录时归一化为绝对枢轴；不修改捕获 JSON、原始美术或用户磁盘 Save。
- 状态与动作互斥：切状态先取消 GSAP Timeline，播放原有动作先退出状态；Reset 和布局编辑器的 Reset 都恢复加载的母版。
- 场景 round-trip 保留真实图层与 prop-local 抓握点；HUD 显示全部活动手持道具，柔性姿态序列化排除 GSAP 缓存。
- 8 个状态在实际 Tauri 中逐个保存、恢复、导出并捕获预览；37/37 PNG 哈希与 qc 一致，原始 SVG 哈希不变。
- 边界：本轮不是完整切割/抛光动画或 Phase 3 状态机；用户人工审美确认、原始资产复核与 Phase 1 DPI gate 不因此自动通过。
