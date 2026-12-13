# Flork 动作链可复用控制接口（Phase 3.1 / 3.1B）

> 建立日期：2026-11-07。来源：`TASK-P3-CHAIN-001` 首条连续动作链（waiting_idle → 拿手电 → 翻腕半圈 → 对准原石看料 → 放回手电 → waiting_idle）；`TASK-P3-CHAIN-002` 扩展画切线链与切石链。
> 本文件总结各链沉淀的可复用接口，供后续打磨、展示玉石等动作链调用。遵守 `prop-contact-interaction`、`character-body-mechanics`、`svg-rigging-gsap` 三份 Skill 的契约。

## 0. 现有链清单

| 注册名 | 链 | 时长 | 模块 |
|---|---|---|---|
| `chain_inspect_flashlight` | 等客→拿手电→翻腕→看料→放回 | 7.2s | `chains/inspect-flashlight-chain.ts` |
| `chain_cutting_stone` | 等客→弯肘双手找石推到秤后→桌后抱机落老板正前（颤动）→右手扶机左手持石凑近砂轮→进给切割→左手收回开窗石到秤后→双手归位切石机 | 18.8s | `chains/cutting-stone-chain.ts` |
| `chain_mark_then_cut` | 画切线（石右缘黑虚线随石移动）+ 过渡 + 上表切石全流程 | 26.0s | `chains/chain-mark-cut.ts` + `chains/marking-stone-chain.ts`（段落） |

> 画切线不再是独立链——它是 `chain_mark_then_cut` 的第一段（用户指示合并按钮）。`chains/marking-stone-chain.ts` 保留为段落构建器。

共享原语在 `chains/chain-kit.ts`（`solveArmForHandTarget` / `gripOffsetForRotation` / `rotateOffset` / `WAIT_POSE`），场景特效在 `chains/chain-fx.ts`（渐进画线 `updateMarkLine`、刀盘表现 `updateBladeFx`）。

## 1. 实现位置

- 共享原语：`src/animation/chains/chain-kit.ts`；场景特效：`chains/chain-fx.ts`
- 各链：`chains/inspect-flashlight-chain.ts`、`chains/marking-stone-chain.ts`、`chains/cutting-stone-chain.ts`、`chains/chain-mark-cut.ts`
- 注册：`AnimationRegistry`（`AnimationName`）；导演支持 loop/labels/pause/seekTime（对一切链通用）

## 2. 可复用接口

### 2.1 手臂反解 `solveArmForHandTarget(bendDeg, side, target, opts?)`

- 用途：给定躯干弯曲与手端目标（场景坐标），返回自然 (shoulder, elbow) 姿态。
- 保证：内部调用渲染层同一个 `solveBezierArm`，规划与渲染零分叉；肘部折叠符号按臂锁定（结构上不可反关节）；距离主导评分 + 0.002×折叠角 tie-break + 局部细化；可达域钳制 [12, 29]（含不可达目标的回拉）。
- 搜索范围：右臂 sh ∈ [−90°, 60°]、左臂 sh ∈ [−60°, 90°]（覆盖"上臂抬起+前臂下探"的横跨桌面姿势）。

### 2.2 场景计划 `computeChainPlan(flashlightRest, stoneRest)`

- 用途：从**实时场景 rest 变换**（即用户保存的布局）推导整条链的关键数据：触及点（rest.center + gripAnchor）、触及姿态、举升姿态、翻转角（`flipRot = −180`，头从右向上掠过转到左——俏皮翻腕）、瞄准姿态与道具转角（头部轴对准原石，误差 < 5°）。
- 约定：要求道具静置 rotation=0；触及点 = 静置中心 + 握点锚（零跳变抓取的构造性保证）。**道具旋转必须在 chainUpdate 中逐帧写入场景**（`scene.setObjectTransform(id, { rotation: propRot.value })`）——首版曾漏掉这一步导致"拿反"，旋转代理只在补间里空转。后续链务必包含此写入。

### 2.3 握点旋转偏移 `gripOffsetForRotation(anchor, rotDeg)`

- 用途：道具在拳中旋转时保持握点贴合手心：`prop.center = hand − R(θ)·anchor`。
- 配套：`AttachmentPoints.setBindingOffset(id, offset)`（新增）逐帧更新绑定偏移；`AttachmentPoints.actorPropId()` 返回当前动作道具（bind 追踪 lastActor）。

### 2.4 时间→相位纯函数 `resolveXxxPhase(t)` / `resolveXxxPropState(t)`

- 用途：把 Reach → Contact → Grasp → … → Release → Settle 表达为时间戳上的纯函数。拖动 scrub、循环 repeat、变速全部安全——不需要事件回调参与状态判定。
- 建议每条链导出自己的 `CHAIN_TIMING` + 两个 resolve 函数 + 单测断言相变单调序。
- 组合链：各链导出 `buildXxxSegments(tl, ctx, at, prefix)`（在绝对时间 at 处加段、标签加前缀）并返回自己的 machine 闭包；组合链按时段分发 local time（见 `chain-mark-cut.ts`）。

### 2.5 道具收纳系统（prop-storage + stash 层 + 手臂下潜）

- 用户规则：桌上只留电子秤/原石/记号笔；其余道具（手电、放大镜、蒲扇、托盘、切石机）常驻桌后收纳位（`STOW_SPOTS`），由链"掏出—使用—归位"。
- 图层：`workshop__stash_layer` 位于老板之后、桌子之前——收纳态被桌布遮挡；掏出时道具越过桌沿浮现（衬在老板身上），完全离开桌沿的瞬间切到 held/props 层（无重叠即无跳变）；归位反向。
- `applyStowState(scene, prop)` / `applyPropStorage(scene, props?)`：链 prepareFor 与应用启动时的收纳态。切石机另按用户指示放大 2×（definition scale 2），落桌瞬间触发桌面卡通颤动（`updateTableShake`，阻尼振荡，作用于桌面与其上全部道具）。
- 重物（切石机）不绑定附件：直接补间 + 双手运动学跟踪 + 落桌颤动；轻物仍走附件绑定。
- **手臂下潜**：`setArmBehindTable(scene, arm, behind)` 把整条臂的 animation 组临时移入 stash 层——手真正消失在桌沿下去抓道具，再连道具一起浮出（手电链、切石机抱出、放大镜掏取、新原石摆放都用它）。两个图层都是 SVG 根的直接子层且无自身变换，移位不改 CTM。
- **接力推/滑**：石头的长距离移动按双臂可达域接力（右手推→左手推→右手滑入托盘），绑定在接力点换手。
- **切石机 v4 落位**：机器落在"老板正前方"（原画线石的位置），落位后老板在机器正后方被遮挡（stash→props 层级正确的直接证据）；切割时右手扶机、左手持石。
- **连续性绑定**：推石/拿石的绑定一律用实时连续性偏移（石头当前位置 − 手位置），石头永不闪现到手上；接力换手同样按当时位置计算偏移。
- **颤动基准**：updateTableShake 的被试基准 = 落桌时刻各道具的实际位置（原石以推送后的位置为基准），且仅颤动窗口内写入变换。
- **切割 z-order**：石座位/进给窗口内原石组 re-append 到切石机组之后（石头视觉在机器前方）；开窗石收回后平铺在秤后（props 层，被秤遮挡）。
- **记号笔**：marker_pen.png 按连通域拆为 marker_body（手持）与 marker_cap（新对象 marker_cap 常驻桌面）；画线笔杆固定约 -34°（轴心指向石头中心区）；切线 = 石右缘黑色虚线，**画进石头对象组内（stone-local 坐标）**，推石/滑石/切割全程随石移动。

### 2.6 场景特效（chain-fx）

- `updateMarkLine(scene, pathD, progress, visible)`：渐进画线——SVG path `stroke-dashoffset` 按 progress 揭示；路径由 live 原石位置推导（`markPathPoint/markPathD`），笔尖手位与路径采样同源，线永远出现在笔尖经过处。
- `updateBladeFx(scene, {hub, radius, rotation, visible})`：刀盘旋转高亮环；机器振动与碎屑显示同为纯时间函数（`chainUpdate` 每帧应用，scrub/循环安全）。机器的启动/停止与身体动作解耦但由同一时间轴协调。
- 无 DOM 环境（单测 mock）自动降级为 no-op。

### 2.7 链构建模式 `buildXxxChain(timeline, context)`

固定结构（新链照抄骨架）：

1. `scene.getRestTransform(...)` 读实时布局（绝不硬编码默认位置）；
2. `computeChainPlan(...)` 算关键姿态；
3. `timeline.repeat(-1)` 循环；
4. pose 代理对象 + 分段 tween（sine/power2 缓动，段间首尾值严格相等保证循环无缝）；
5. 道具旋转用独立代理 tween，窗口与 [grasp, release] 严格重合（未握持时道具必为静置变换）；**chainUpdate 每帧把代理旋转写入场景对象**；
6. `eventCallback("onUpdate")` **链式组合**导演回调（先链逻辑后导演 sync）；
7. 绑定/解绑用解析偏移与 rest 快照，scrub 进入任何相位都无跳变。

### 2.8 导演新能力（对一切链通用）

- `seekTime(s)`、`togglePause()`、`setLoop(bool)` / `isLooping()`、`getTimelineLabels()`
- 循环时间线的 scrub：`seek()` 自动改用迭代内时间映射
- `AnimationSnapshot.looping`；`propState` 自动报告当前动作道具（actor 优先级：动作名 → 活动绑定 → raw_stone）

## 3. Playground 调试能力（现有 UI）

- `手电看料链` 按钮播放；`⏸/▶` 暂停继续；`循环：开/关`；`⏮姿势 / 姿势⏭` 按标签单步（wait/reach/contact/grasp/aim/putdown/release）；Speed 0.25×/0.5×/1× 复用；metrics 的 prop + binding 实时显示接触与释放时刻。

## 4. 质量闸（本链已建立，后续链沿用）

- 单测：触及点=rest+anchor（零跳变）、FK 解命中 <0.5、折叠符号自然、钳制生效、相变单调序、director 集成（绑定窗口/释放回 rest/循环/单步/reset 清理）。
- 视觉：逐关键姿势截图（wait/contact/grasp_aim/putdown_mid/released）对照检查——手先于道具移动、头部稳定、无穿模、循环首尾帧一致。

## 5. 后续链的接入清单

1. 量测道具握点锚（PNG alpha + definition 尺寸，同手电方法）；
2. 写 `computeXxxPlan` + `CHAIN_TIMING` + resolve 纯函数；
3. `buildXxxChain` 按 §2.5 骨架；注册 AnimationName；
4. Director.prepareFor/stopCurrent 增加该链的道具清理；
5. Playground 加按钮（data-animation=链名即可，控制行通用）；
6. 单测 + 逐姿势截图验收。
