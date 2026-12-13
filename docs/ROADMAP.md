# FlorkPet 开发路线图

> 状态：Phase 0 与 Prototype P 已完成；Prototype Consolidation 已完成；Phase 1 gate 尚有人工 DPI 项，Phase 2 首轮 runtime 实施已完成。
>
> 正式 Phase 1 尚未全部签署；Phase 2 的可重复资源转换 pipeline 与 Phase 3 正式状态机仍未完成。
>
> 原则：每个 Phase 都必须独立验收；“代码已写完”不等于通过。

## 全程约束

1. 每个阶段只做列出的修改范围；发现跨阶段需求时记录，不顺手扩张。
2. 每个阶段先定义可观察证据，再实现。截图、日志、状态快照、性能采样或安装包均可作为证据，按阶段选择。
3. 美术源文件与 runtime 资产分离；不破坏用户原始 SVG。
4. 状态机、动画、物理、窗口壳之间只能通过已定义接口协作。
5. 本地行为不依赖 AI、网络或账号；Phase 10 始终可选。
6. Tauri 只在 Phase 1 的透明/穿透 gate 通过后成为正式基线。
7. 不以 `node --check`、编译成功或单张截图替代真实 Windows 交互验收。
8. Prototype P 是体验验证例外路径；允许最小工程简化，但不改变正式架构、资源边界或 Electron 回退决策。

### 阶段证据模板

每个正式 Phase 的验收记录至少包含：commit、构建版本、Windows/WebView2 版本、显示器与缩放、复现步骤、期望/实际结果、自动测试结果、人工录像或截图、资源采样方法、已知限制和 gate 结论。性能阈值在测试前写入记录；若因环境需要修改，先说明理由，不能看完结果后倒推阈值。Prototype P 使用本文件单列的轻量证据，不承担发布级 QA。

## Phase 0 — 参考项目分析与架构冻结（已完成）

**目标**

- 完整研究 AI-Live-Overflow 当前仓库的 README、docs、example 和 git 边界。
- 区分已实现代码、文档骨架和愿景描述。
- 完成 Windows 技术选型、架构、状态机、资产和物理方案。

**修改范围**

- 克隆 `references/AI-Live-Overflow`。
- 新建 `docs/ARCHITECTURE.md`、`docs/ROADMAP.md`、`docs/ASSET_SPEC.md`、`docs/STATE_MACHINE.md`。
- 只读盘点现有中文素材目录。

**验收条件**

- 四份文档互相一致，记录固定参考提交。
- 明确 Tauri 首选、Electron 回退及 Phase 1 gate。
- 每个后续 Phase 均含目标、范围、验收、不应做、依赖。
- 没有创建 Tauri/Electron 项目，没有修改现有 SVG。

**不应做的事情**

- 不开始桌宠壳、状态机或动画实现。
- 不移动、清洗、重命名或重画任何现有素材。
- 不把 AI-Live-Overflow 的 Android 示例当作可移植产品代码。

**对下一阶段的依赖**

- 用户已确认 ARCHITECTURE、ASSET_SPEC、STATE_MACHINE 的核心方向。
- 用户确认新增 Prototype P 的边界与验收方式。

---

## Prototype P — Physics Feel Vertical Slice（已完成）

> 类型：体验验证例外路径。它位于正式 Phase 之前，可丢弃、可部分收编，不表示正式窗口壳、资源管线、手势系统或状态机已经完成。正式架构仍以其余三份设计文档为准。

**目标**

- 用最短完整链路回答唯一核心问题：实际拿鼠标慢拖、猛甩、急停、反向并松开这只 SVG Flork 时，实时四肢物理是否柔软、像玩偶、好玩。
- 验证 `Windows 透明窗口 → 现有 flork.svg 临时 rig → body pointer 跟随 → 四肢 damped spring → 实时调参`。
- 找到至少一组用户认可的物理参数，或得到“当前模型不足”的明确结论。

**修改范围**

- 在 `prototype/physics-feel/` 建立隔离的 Tauri 2 + TypeScript/Vite 原型。
- 建立最小 `shell / rig / drag-input / limb-physics` 四个边界；`main.ts` 只负责装配。
- 复制现有 `老板本体/flork.svg` 到原型 runtime 目录并建立简化 manifest，映射 `01_BODY`、`02_FACE`、`03_ARM_L`、`04_ARM_R`、`05_LEG_L`、`06_LEG_R`；不回写源 SVG。
- 实现 body pointer 跟随、四肢 damped spring、gravity、inertia lag、反向甩动、松手余摆、阻尼收敛、max length/max speed 和有限数值 guard。
- 实现固定步长更新、静止 sleep/wake 和最小拖拽捕获。
- 加入仅开发环境显示的 tuning panel，实时调整 spring frequency、damping、gravity、max limb stretch、physics time scale/responsiveness；提供 Reset 与 Soft/Medium/Wild 三个预设。
- 只实现足以亲手测试的透明无边框置顶窗口、退出入口和鼠标命中策略；透明区发布级穿透矩阵留给 Phase 1。

**建议文件结构**

```text
prototype/physics-feel/
├─ README.md                       # 运行方式、手感记录、收编/丢弃结论
├─ package.json
├─ vite.config.ts
├─ src-tauri/                      # 最小透明/无边框/置顶/退出 shell
├─ public/runtime/
│  └─ flork.prototype.svg          # 源 SVG 的原型副本，不回写原件
├─ src/
│  ├─ main.ts                      # 仅装配模块
│  ├─ shell/window-shell.ts
│  ├─ rig/flork-rig.ts
│  ├─ rig/prototype-rig-manifest.ts
│  ├─ input/drag-input.ts
│  ├─ physics/limb-physics.ts
│  ├─ physics/fixed-step-loop.ts
│  ├─ physics/physics-guards.ts
│  ├─ tuning/physics-parameters.ts
│  ├─ tuning/physics-presets.ts
│  └─ tuning/tuning-panel.ts
└─ tests/
   └─ limb-physics.guard.test.ts    # length/speed/finite/sleep 最小保护测试
```

**验收条件**

- [x] Windows 窗口透明、无普通边框、置顶，有明确退出方式；当前命中策略足以完成连续拖拽体验。
- [x] 运行时能独立寻址 body、face、左右手和左右腿；源 `老板本体/flork.svg` 的 SHA-256 保持为 `2E9FDFBFF6E96869A2E1BC4700FB71F1B99AE406D882F6B8020BF020FA69B7FA`。
- [x] 慢慢拖动时，四肢只有轻微滞后，不乱飞。
- [x] 快速横向拖动时，四肢明显落后于 body。
- [x] 突然急停时，四肢越过 body 运动方向后回摆。
- [x] 快速左右反向时，四肢出现明显玩偶式甩动，而非切换预制帧。
- [x] 松开时保留已有速度和短暂余摆，随后自然回到 rest pose。
- [x] 长时间静止后 solver 进入 sleep，pointer/参数变化能唤醒，不持续做无意义 step。
- [ ] 至少连续执行 30 次极端快速甩动和 10 分钟混合手测，无无限拉长、NaN/Infinity、永久飞出可操作区域或无法再次抓取。
- [x] tuning panel 的参数、Reset、Soft/Medium/Wild 均立即生效，无需重启。
- [x] 用户亲手确认核心手感合格，Soft 更符合目标体验；加入温和的躯干弹簧后进一步确认。
- [x] [PROTOTYPE_P_CONSOLIDATION.md](PROTOTYPE_P_CONSOLIDATION.md) 记录最终参数与模块处置。

**不应做的事情**

- 不引入完整 XState、behavior registry、tap/double/long/combo、autonomous scheduler 或 idle level。
- 不实现赌石摊、inspect/grind/cut、粒子、AI、installer 或发布级 soak test。
- 不建立完整资源转换 pipeline，不修改或覆盖任何原始 SVG。
- 不使用 dragged 图片帧代替实时肢体物理。
- 不把逻辑集中到 `main.ts`，也不把 prototype 目录直接宣布为正式产品目录。

**对下一阶段的依赖**

- Phase 0 文档与本 Prototype P 路线已获确认。
- 进入正式 Phase 1 不强制要求手感已经完美，但 Prototype P 必须形成明确结论；进入正式 Phase 4 前必须有一组获认可的参数/模型，或先安排物理模型修订。

---

## Prototype Consolidation — 已完成

> 类型：体验验证后的收编步骤，不是 Phase 1–4 的替代验收。

**目标**

- 把人工验证成功的手感、数据和模块边界迁入正式目录，同时删除仅服务原型的一次性入口与命名。

**修改范围与结果**

- Soft 参数、rig mapping、anchors、hit region、fixed-step/sleep/pointer 配置进入正式 JSON manifest 与 schema。
- limb/body solver 进入 `src/physics`，pointer sample/drag capture 进入 `src/input/gesture`，窗口能力进入 `WindowShell`，rig 渲染进入 `src/render/rig`。
- 开发调参面板保留在 `src/devtools`，只由 `import.meta.env.DEV` 装配。
- 删除旧 prototype 入口、TypeScript 临时 manifest、临时 runtime 路径和旧持久化命名。
- 增加 finite guard、最大长度、release 余摆、sleep/wake、不同输入 FPS 轨迹测试。

**验收条件**

- [x] `pnpm test`、`pnpm build` 与 Rust 检查通过。
- [x] 原始 SVG hash 不变，`references/AI-Live-Overflow` 不变。
- [x] 收编结果、临时代码处置和已知边界有独立记录。

**不应做的事情**

- 不建立 XState、idle、walking、stall、cut、particles、AI、installer 或生产级动态穿透。
- 不把已有 shell/rig 文件视为 Phase 1/2 已通过；对应平台矩阵和可重复 asset pipeline 仍按正式路线验收。

**对下一阶段的依赖**

- 下一步仍是 Phase 1；Phase 4 后续只负责状态机接入、正式 fling/落下、工作区边界和同脚本手感回归，不重复发明已收编 solver。

---

## Phase 1 — Windows 透明桌宠壳与技术 gate

**目标**

- 将窗口壳作为正式平台边界，验证 Windows 透明无边框、置顶、隐藏任务栏、移动、退出和外部区域鼠标穿透。
- 解决会阻塞技术选择的平台事实，不承担发布级长期压力测试。

**修改范围**

- 建立 Tauri 2 + TypeScript/Vite 项目骨架。
- 实现单透明窗口、基础 capability、托盘退出或最小退出入口。
- 实现矩形/圆形测试 hit regions、窗口级动态穿透与拖拽捕获。
- 记录 Windows 版本、DPI、GPU/WebView2 版本和资源基线，输出 `docs/decisions/ADR-001-window-shell.md`。
- 必要时实现最小 Win32 hit-test 插件；只限窗口命中。

**验收条件**

- 透明区视觉上无色块，窗口无普通边框、任务栏按钮，保持置顶。
- 鼠标在测试角色区域内可点击/拖动；在透明区可操作下方桌面或应用。
- 穿透后能可靠恢复交互，拖拽过程中不丢捕获。
- 100%、125%、150% 缩放下命中和拖动坐标正确；跨显示器后不跳位。
- 执行至少 50 次交互/穿透切换和 10 分钟混合操作，覆盖最小化/恢复；黑底、桌面黑屏、无法恢复交互、窗口僵死均要求 0 次。该轻量矩阵只用于阻塞性技术选择，500 次与长时压力测试下移到 Phase 11。
- Windows 11 是首发主目标，必须通过。Windows 10 22H2 是候选支持环境；只有在实机或 VM 上通过同一矩阵才写入支持范围，无环境或失败则 ADR 明确标为不支持/未验证。
- 用同一最小页面分别采样 2 分钟 idle 和 2 分钟持续拖动，记录进程数、CPU、private working set；本阶段只识别明显异常，不以猜测的绝对 RAM 数字淘汰技术。

**不应做的事情**

- 不建设正式 rig；可复用 Prototype P 的测试图形或临时 Flork runtime 副本验证窗口命中。
- 不写行为状态机、粒子或赌石逻辑。
- 不为了赶进度忽略透明区点击穿透。

**对下一阶段的依赖**

- Phase 0 已确认，Prototype P 已形成体验结论。
- Gate 结果：Tauri 通过则继续；若小型 Win32 插件仍不能稳定通过，冻结 Tauri 路线并重做 Electron spike。Electron spike 只建立等价透明窗口、hit regions、拖拽捕获、穿透切换和资源采样，执行本 Phase 相同的 50 次/10 分钟轻量矩阵。ADR 必须记录两者版本、失败证据、通过证据、最终唯一选择和统一 `WindowShell` 接口；不保留双壳长期维护。只有一个壳通过并签署 ADR 才进入 Phase 2。

---

## Phase 2 — SVG Character Rig 与资源管线

**目标**

- 把 Flork 从“整张图”变成可独立操纵的 body、face、左右手、左右腿。
- 建立源资产到 runtime SVG/manifest 的可重复转换与校验。

**修改范围**

- 建立 `assets-source/`、`public/assets/` 和 manifest schema。
- 复制并规范化当前 `老板本体/flork.svg`；原文件保留。
- 为各部件定义稳定 ID、pivot、anchor、rest pose 和 hit shape。
- 建立 rig loader、SVG DOM binding、transform layer/channel。
- 对当前走动 4 帧做来源盘点，但不默认采用逐帧动画。

### 首轮 runtime 实施结果（已完成，Phase 2 仍未整体关闭）

- [x] 在现有 Tauri 桌宠窗口中接入统一 viewBox 的 Workshop Scene：灰布桌、老板、原石和基础经营工具。
- [x] 建立 runtime SVG 工作副本的 animation group、joint anchor 和 hand attachment 层；原始 `老板本体/flork.svg` 保持只读。
- [x] 建立 `CharacterRig`、`JointController`、`AnimationDirector`、`AnimationRegistry`、`AttachmentPoints` 和 `WorkshopScene`。
- [x] 建立 GSAP `Idle / Reach / Pickup / Place`、取消、Reset、唯一 active timeline 和开发 Playground。
- [x] 验证原石从桌面到手部绑定、随手部移动、解除绑定后回桌面；验证快速连续触发后无姿态漂移。
- [ ] 建立可重复 SVG/manifest/PNG 转换、schema 校验和 provenance 检查 pipeline。

**验收条件**

- 页面只加载一个 runtime Flork SVG，六个语义部件都可单独变换。
- 修改任一手臂 transform 不改变 body/face/其他肢体。
- rig manifest 与 SVG ID 一一对应；缺失、重复或错误 ID 会在开发时明确失败。
- 角色在 100–200% 缩放下无模糊和裁切。
- owner key `(part, animation|physics)` 在重复申请时会拒绝或先取消旧 owner；组合矩阵固定为 `scene × rootMotion × partSlot × animation × physics × geometry`，自动测试证明两层可叠加且释放后恢复 rest transform。
- 当前 `走动/00.svg` 与 `02.svg` 重复、内部 docname 不一致的问题被记录并在 runtime manifest 中消除歧义。

**不应做的事情**

- 不实现拖拽物理。
- 不把所有部件烘焙成 PNG。
- 不在 SVG 内嵌业务脚本或把行为名硬编码进 path。
- 不直接覆盖用户原始 Inkscape 文件。

**对下一阶段的依赖**

- Phase 1 壳通过。
- 至少有当前 Flork master SVG；缺少道具不阻塞本阶段。
- Prototype P 的简化 manifest 只作锚点与命名参考；Phase 2 必须按 ASSET_SPEC 建立正式 pipeline，不直接把临时副本当正式资产。

---

## Phase 3 — 事件管线与基础动画状态机

**目标**

- 建立 Input Event → Gesture → Intent Arbiter → State → Animation/Effect 的完整闭环。
- 实现 idle、点击、双击、长按、连击反应的最小可测版本。

**修改范围**

- 引入 XState v5，建立类型化事件和 context。
- 实现 gesture actor：tap/double-tap/long-press/drag start 的判定边界。
- 实现 behavior registry、优先级、冷却、打断和 animation director。
- 建立基础 clips：idle、look、tap reaction、double-tap reaction、poke escalation。
- 建立确定性时钟和 seeded RNG 测试设施。

**验收条件**

- 第一击在双击窗口结束前不会错误地先执行不可撤销的单击反应。
- 长按触发后不会再触发 tap；超过移动阈值后不会误判 tap/long-press。
- 2 秒窗口内 3/5/8 次连续戳产生可配置递进反应，并在超时后复位。
- 用户输入可打断低优先级 idle，状态退出会取消旧动画和计时器。
- 状态机单元测试覆盖主要合法/非法转移；没有中央 `main.js` mega-switch。

**不应做的事情**

- 不实现窗口 fling、重力、肢体物理。
- 不实现赌石完整流程。
- 不把 DOM 查询、随机数或计时器散落进状态节点。

**对下一阶段的依赖**

- Phase 2 rig 与 transform channel 可用。

---

## Phase 4 — 物理正式化、状态机接入与 fling 基础运动

**目标**

- 使用已收编并通过手感验收的物理模型和参数，接入 Phase 2 rig、Phase 3 手势/state machine 与正式窗口壳。
- 在保留获认可手感的同时，补齐可复用接口、确定性、坐标边界和自动测试。

**修改范围**

- 复核 Consolidation 中已完成的 manifest、solver、pointer sampler、drag capture/cancel 和 guard，不重复迁移。
- 将当前最小 drag controller 改接 Phase 3 的 gesture actor 事件与状态生命周期。
- 实现窗口/body 位置更新、屏幕工作区边界、release 速度传递。
- 实现基础 fling、重力、落下、碰地、settle；粒子留到 Phase 8。
- 将 tuning panel 保留为开发工具，不进入生产 UI；增加物理确定性和状态机中断测试。

**验收条件**

- 用户用 Prototype P 相同的慢拖、快拖、急停、反向、松手脚本复测，确认正式版本没有丢失已认可的玩偶手感。
- 四肢不是预制 dragged 帧；慢拖、急停、快速反向移动呈现不同实时响应。
- body 紧跟指针且无首帧跳动；肢体延迟可见但不爆炸、不无限拉长。
- 松手保留速度并在阻尼下自然停止；静止后进入 sleep，不持续占用 RAF。
- fling 方向与估算速度一致，窗口不会永久丢到所有显示器工作区之外。
- 30/60/120 Hz 显示器及 frame spike 下结果可控；最大 step 限制有效。
- 高 DPI、多显示器拖拽、取消、快速按下/松开无卡死。

**不应做的事情**

- 不擅自替换 Prototype P 已通过的物理模型；只有 Prototype P 明确失败或用户认可改模时才评估 Verlet/Matter.js/Planck.js，并记录证据。
- 不实现 limb-limb 碰撞、完整刚体 ragdoll 或桌面图标碰撞。
- 不生成石头粒子。

**对下一阶段的依赖**

- Phase 3 事件与状态生命周期稳定。
- Phase 2 rig anchors 完整。
- Prototype P 已有用户认可的参数/模型与收编记录。

---

## Phase 5 — 自主行为与 idle 递进

**目标**

- 让 Flork 在无人交互时会观察、移动、打瞌睡和睡觉，同时保持可打断、可预测和低资源占用。

**修改范围**

- 实现 idle level、activity timestamp、候选行为权重、冷却与近期历史去重。
- 实现 look around、blink、short roam、drowsy、sleep、wake。
- 实现屏幕内自主移动与边缘选择。
- 设置开发时可加速的时间配置，生产默认值独立存放。

**验收条件**

- idle 逐级推进，交互后按规则复位；sleep 前有 drowsy，任何高优先级交互先 wake。
- 连续运行 1 小时不会只重复同一个行为，也不会并发启动冲突行为。
- 自主移动保持在工作区内，不遮挡时可穿透窗口外区域。
- 睡眠状态停止不必要动画/物理循环；同一设备各采样 5 分钟、5 秒一条记录，sleep 的 renderer CPU 中位数应低于持续拖动状态，且无 physics RAF/active particle。
- 使用 fake clock + seeded RNG 的测试可重现行为选择。

**不应做的事情**

- 不引入外部 AI、系统 App 监控或网络。
- 不在 scheduler 中硬编码每个行为的动画细节。
- 不让 idle 行为抢占正在进行的用户拖拽或点击反应。

**对下一阶段的依赖**

- Phase 4 运动系统和 Phase 3 行为注册可用。

---

## Phase 6 — 支摊与摊位模式

**目标**

- 建立 STALL 模式、支摊过渡、摊位 idle 与收纳布局，为赌石流程提供稳定场景。

**修改范围**

- 导入并规范化 `摊位/桌子.svg`。
- 建立 stall scene manifest、z-order、Flork/桌子/石头/工具插槽。
- 实现 `stall.setup → stall.idle` 和必要的退出/打断恢复。
- 将 STALL 作为可注册行为加入 idle 候选。

**验收条件**

- 从自由状态进入支摊，有完整过渡且所有 scene slots 对齐。
- 摊位 idle 可长时间循环，角色、桌子和 hit regions 不漂移。
- 用户拖拽/强制中断时场景按定义暂停、退出或恢复，不残留道具。
- 窗口 bounds 会为摊位扩展，透明空白仍能穿透。

**不应做的事情**

- 不实现 inspect/grind/cut 细节或随机开石结果。
- 不把桌子合并进 Flork master SVG。
- 不为每个赌石动作复制一套全局状态机。

**对下一阶段的依赖**

- Phase 5 scheduler 可调度 STALL。
- Phase 2 的资产 manifest 与 scene slot 规范完成。

---

## Phase 7 — Inspect / Grind / Cut 与开石结果

**目标**

- 实现完整赌石子流程：观察原石、磨石、切石、决定结果、角色反应、回到摊位 idle。

**修改范围**

- 导入 magnifier、grinder、cutter、stone 资产；缺失资源由占位 SVG 只在开发模式标识。
- 每个动作建立独立 behavior actor/clip，不共享不可控计时器。
- 建立可注入 result resolver：普通石、出绿及以后可扩展结果。
- 实现序列完成/中断/恢复与道具清理。

**验收条件**

- 标准路径为 `STALL_IDLE → INSPECT/GRIND/CUT → REVEAL → RESULT_REACTION → STALL_IDLE`。
- fixed seed 下结果与序列可重现；生产权重只在配置中定义。
- BAD_STONE 与 GREEN_STONE 有不同反应，且结果不由动画层决定。
- 每个子行为单独启动和验收；中断后没有悬空道具、未完成 promise 或残留 channel owner。
- 资产缺失时给出明确开发错误，不以空白页面失败。

**不应做的事情**

- 不接真实赌博、货币、支付或概率诱导机制。
- 不把随机判断写进 CSS animation callback。
- 不在一个巨大 CUT 函数中串起所有 DOM 操作。

**对下一阶段的依赖**

- Phase 6 stall 场景和 slots 稳定。
- 用户提供相应 SVG，或接受仅用于开发的明显占位资产。

---

## Phase 8 — 快速晃动、石头粒子与 fling 丰富化

**目标**

- 快速晃动/甩动时按强度从角色或口袋附近掉落小石头，并完善空中/落地效果。

**修改范围**

- 实现 shake energy：根据短窗口内速度、加速度和方向反转累积并衰减。
- 实现带冷却和上限的 pebble emitter。
- 建立 SVG `<use>` 粒子池、简单重力/旋转/寿命/回收。
- 将 fling、碰地、反弹/settle 与 effect 事件连接。

**验收条件**

- 普通慢拖不掉石头；快速往返晃动超过阈值后才掉落。
- 粒子数量、速率和总寿命有硬上限；停止晃动后自然结束并全部回池。
- 小石生成位置跟随 rig socket，初速度受当前运动影响但不导致数值爆炸。
- fling、落地和粒子互不阻塞；60 秒压力测试后 DOM 节点数稳定。
- 粒子纯视觉，不进入行为状态机的组合状态。

**不应做的事情**

- 不为每颗石头创建独立状态机或 WebView。
- 不默认引入完整碰撞库。
- 不让随机粒子改变赌石结果。

**对下一阶段的依赖**

- Phase 4 速度/运动数据稳定。
- 至少有 `pebble_01` 资产；可从现有 `工具/小石.svg` 规范化生成。

---

## Phase 9 — 行为丰富化与内容配置

**目标**

- 在不扩大核心状态复杂度的前提下增加反应、变体、冷却、情绪表达和更多摊位小动作。

**修改范围**

- 增加 behavior packs、animation variants、face/emote 配置。
- 加入近期历史、反重复、情境权重和内容级 cooldown。
- 完善单击/双击/长按/连击的角色性格与赌石老板风格。
- 建立行为目录校验和可视化调试面板。

**验收条件**

- 新行为以新增注册项和资源为主，不改中央 orchestrator。
- 任一行为缺失资源、超时或异常时能清理并回到安全 idle。
- 自动遍历所有注册行为可进入、可完成、可取消。
- 预热 10 分钟后记录 actor、timer、running animation、particle DOM 基线；自动执行至少 500 个随机行为/取消循环并继续 2 小时 soak，结束静置 2 分钟后上述计数必须回到基线，允许差值均为 0。

**不应做的事情**

- 不为了“更随机”取消状态合法性和优先级。
- 不将行为内容写回 native shell。
- 不开始联网 AI 集成。

**对下一阶段的依赖**

- Phase 3–8 的接口冻结。

---

## Phase 10 — 可选 AI / 外部状态联动

**目标**

- 在不替换本地人格和行为引擎的前提下，允许外部大脑发送受约束的高层 intent，并读取经用户同意的事件。

**修改范围**

- 定义版本化 brain adapter 接口和 schema。
- 实现一个本地 mock adapter；真实后端另行选择，不预设 Supabase。
- 加入鉴权、重连、速率限制、去重、过期和权限开关。
- 定义默认关闭的显式 opt-in；按事件类别授权，不使用一次同意永久覆盖未来新类别。
- 明确事件白名单 schema、本地保留期、远端发送目标、撤回后的停止发送与本地删除流程。

**验收条件**

- 无配置、断网、后端错误时 FlorkPet 的 Phase 1–9 功能完全正常。
- 外部消息只能请求白名单 intent，不能执行任意 JS、文件或 shell 命令。
- 重复、乱序、过期消息不会重复触发关键行为。
- 用户可关闭联动并清除凭据；关闭后立即停止新发送，队列被清空，重新启动后仍保持关闭；日志不包含密钥。
- “删除本地联动数据”后，以文件/数据库检查证明事件、队列和凭据均不存在；远端删除能力若后端不支持，UI 与文档必须明确边界。
- 新增事件类别默认未授权；mock adapter 测试证明未授权事件不会离开本机。
- 本地 mock 可稳定复现所有外部 intent。

**不应做的事情**

- 不把 service role key、API key 或聊天历史打包进 renderer。
- 不让外部 AI 直接操作 DOM 或覆盖状态机快照。
- 不把本阶段设为发布阻塞项。

**对下一阶段的依赖**

- Phase 9 接口稳定。
- 需要用户单独确认后端、隐私范围和凭据存放方式。

---

## Phase 11 — 打包、稳定性与发布候选

**目标**

- 产出可安装、可卸载、可恢复设置的普通 Windows 应用，并验证长期运行稳定性。

**修改范围**

- 配置 Tauri MSI/NSIS、图标、版本、WebView2 安装模式和签名流程。
- 完成设置持久化、单实例、崩溃恢复、日志轮转和可选开机启动。
- 完成支持矩阵、升级/卸载、长期 soak、性能和安全检查。
- 执行发布级透明/穿透循环矩阵，覆盖此前从 Phase 1 下移的压力测试。
- 编写用户说明与故障排查。

**验收条件**

- 干净 Windows 环境可安装、启动、退出、升级和卸载；无残留启动项。
- 未安装 WebView2 的场景按选定安装模式有明确行为。
- 自动或半自动执行至少 500 次交互/穿透切换，并连续 30 分钟覆盖最小化/恢复和睡眠/唤醒；黑底、桌面黑屏、无法恢复交互、窗口僵死均要求 0 次，证据为事件日志与录像。
- 8 小时 idle + 2 小时混合交互 soak test 中，黑底、输入锁死或位置丢失要求 0 次。预热 30 分钟后，以 1 分钟采样 private working set；最后 30 分钟中位数相对最初稳定 30 分钟增长不超过 20%，且线性趋势不持续单调上升。超阈值必须调查或在 gate 前预先修订理由。
- 崩溃/强制结束后下次启动回到安全位置，不恢复到屏幕外。
- 安装包来源、版本、hash 和签名状态可核验。
- 支持的 Windows 版本与实际测试证据一致。

**不应做的事情**

- 不在发布阶段临时重构核心行为或物理。
- 不默认开启遥测、联网或开机启动。
- 不声称未测试的平台兼容。

**对下一阶段的依赖**

- 必需依赖：Phase 1–9 全部通过。
- Phase 10 为可选，不阻塞本地版发布；若包含 Phase 10，则其安全和离线验收也必须通过。

## 当前停点

本次用户已明确启动 Phase 2 首轮 Workshop Scene 与 Animation Runtime，已完成的 Idle/Reach/Pickup/Place 不应重复实现。下一次恢复前先读取 `ACTIVE_TASKS.md` 与 `CHECKPOINT.md`；剩余可执行项是 Phase 1 人工 DPI gate、Phase 2 资源转换 pipeline 和后续正式 Phase 3 状态机。未获得新的明确指令时，不自动扩展到 walking、stall、cut、particles 或 AI。
