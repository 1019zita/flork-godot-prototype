# FlorkPet Active Tasks

> 唯一未完成任务队列
> 更新日期：2026-12-15
> 项目已封存（2026-12-15）：用户暂不继续开发。下列未完成任务保留原状态，作为将来恢复时的起点；恢复方法见 `CHECKPOINT.md` 顶部。
> 封存前的项目阶段：Living Rig 改为全屏透明窗口（拎起可满屏甩、抛，摊位可左右拖动），加了坐凳等客，修了切割机掏出时的图层（ADR-004）；呈现改为按画面变化节拍，坐着时常驻 CPU 约减半（ADR-005）；已单独发布为公开仓库 `1019zita/flork-jade-stall`（v0.1.0）；赌石摊营业循环已经用户目检认可；Phase 1 人工 DPI gate 与 Phase 2 资源 pipeline 尚未关闭

## 当前队列

| ID | 优先级 | 状态 | 任务 | 依赖 / 阻塞 | 下一步 |
|---|---:|---|---|---|---|
| `TASK-MGMT-001` | P0 | `[x] DONE` | 建立根目录项目管理文档和恢复约定 | 无 | 已完成；本文件为唯一任务队列 |
| `TASK-WORKTREE-001` | P0 | `[x] DONE` | 处理工作区已有的窗口穿透实验改动 | 无 | 已按用户决定回退；实验保存在 `spike/window-passthrough`（提交 `86da320`） |
| `TASK-P1-WINDOW-001` | P1 | `[~] IN_PROGRESS` | Phase 1 Windows 透明窗口、命中区域、鼠标穿透、退出和 DPI gate | 只剩人工项 | 按 [ADR-001](docs/decisions/ADR-001-window-shell.md) §5.4 执行人工项后回填 |
| `TASK-P1-CURSOR-001` | P1 | `[x] DONE` | 后端全局光标喂给前端，替代 `pointermove` 驱动的穿透切换 | 无 | 已实现并实机验证（ADR-001 §5.1/§5.5） |
| `TASK-P1-TRAY-001` | P1 | `[x] DONE` | 系统托盘退出（E-01/E-02） | 无 | 已实现；键盘 + UIA 路径验证进程归零，物理鼠标复核已由用户确认（见 CHECKPOINT） |
| `TASK-P1-GATE-001` | P1 | `[~] IN_PROGRESS` | 实机执行 ADR-001 验收矩阵并回填 §5 | 可自动执行项已完成；剩 D-02/D-03 | 用户在本机执行125%/150% DPI人工项后回填；10分钟混合操作与物理鼠标托盘退出已确认 |
| `TASK-P2-RIG-001` | P2 | `[ ] TODO` | 建立可重复的 SVG/manifest 资源转换与校验 pipeline | 依赖 Phase 1 gate；当前 runtime rig 只是收编结果 | 设计转换命令、schema 校验和资源 provenance 检查 |
| `TASK-ASSET-ANCHOR-001` | P2 | `[x] DONE` | 生成“赌石摊老板”主题第一批风格锚点素材 | 无 | 已交付9个独立透明PNG及对应SVG/manifest；当前进入风格清稿返工 |
| `TASK-ASSET-CLEANUP-001` | P2 | `[~] IN_PROGRESS` | 对第一批资产进行 style correction + vector cleanup | 用户要求先验证锚点；其余3个暂不改动 | 已完成6/9；`flashlight`、`imperial_green_cut_stone`、`sign_browse` 保持原文件 |
| `TASK-ASSET-EXPANSION-001` | P2 | `[x] DONE` | 按STYLE ANCHOR扩展第二批首轮样稿 | 依赖第一批风格确认 | 已交付10个独立透明PNG及SVG；等待用户确认后再生成其余扩展项 |
| `TASK-ASSET-HANDDRAWN-002` | P2 | `[x] DONE` | 仅从四张新增手绘原图逐物提取37项透明PNG与可复用独立装饰，保留原图与旧资产 | 无；用户本次明确授权，不依赖运行时 gate | 已完成；37项RGBA PNG、棋盘格总览、CSV/MD清单、提取报告已交付；3项人工复核提示已记录 |
| `TASK-ASSET-PIXEL-001` | P2 | `[x] DONE` | Flork 赌石摊老板全套像素风静态资产转绘、45°角色重绘与第一批组件空间物理重构 | 无；用户明确指令，不修改现有桌面端运行逻辑 | 已完成；Flork 45°角色、第一批10大类重构组件、COMPONENT_AUDIT.md、PIXEL_COMPONENT_SPACE_GUIDE.md、COMPONENT_SHOWCASE与空间组装测试已交付 |
| `TASK-ANIM-PIXEL-V3` | P1 | `[x] DONE` | Stone Cutting V3 全面升级（Mouth=Head Opening 权威规范、单次严格 80 帧/总计 188 帧、10 大展示分支全量覆盖、Godot 动态加权抽样与实机全绿通过） | 依赖正式锁定角色与玉石资产体系 | 已完成；188 帧独立 PNG、Atlas、Catalog、Base 56 帧故事板、10 分支总览图、80 帧演示 GIF、Godot 无头测试（23 动画/500 次覆盖/固定分支/凸包全过）已交付 |
| `TASK-ANIM-PIXEL-A1` | P2 | `[x] DONE` | Flork 像素桌宠 Phase A1：切石头逐帧动画（全套 40 帧动作组） | 依赖 `TASK-ASSET-PIXEL-001` | Gate B 40 帧完整动作序列已补齐交付（含 40 帧 PNG、4X/1X Storyboard、GIF、Godot Spritesheet 及时间轴文档）；等待用户验收后进入 Phase A2 |
| `TASK-ANIM-TOOLCHAIN-001` | P2 | `[x] DONE` | 第一阶段动画工具链准备（SVG+GSAP+TS定案、Rive资产审计与保留、安装GSAP） | 无 | 已完成；Rive桌面端保留，GSAP 3.15.0已安装，构建与12/12测试通过 |
| `TASK-P2-WORKSHOP-001` | P1 | `[x] DONE` | Phase 2 Workshop Scene 与 Animation Runtime 首轮工程实施 | 依赖现有 Phase 1 窗口壳；不修改原始素材 | 已完成；场景、rig 工作副本、GSAP Idle/Reach/Pickup/Place、绑定和开发 Playground 已接入现有 Tauri 窗口 |
| `TASK-P2-ANIMATION-001` | P1 | `[x] DONE` | Phase 2 验收与工程文档回填 | 依赖 `TASK-P2-WORKSHOP-001` | 已完成；Tauri/renderer smoke、production preview、12/12 回归测试、build、原始 SVG hash 和文档证据已回填 |
| `TASK-ANIM-SKILLS-001` | P1 | `[x] DONE` | 建立 Flork 动画专业 Skill、空间知识体系和视觉 QA 工作流 | 依赖 OMP/项目级发现审计；本轮禁止修改动画 runtime | 已完成；5个 Flork Skill、5个官方 GSAP Skill、`docs/animation/`、来源/License、项目路由、只读 animation-director 和 OMP fresh-launch 发现证据均已交付；等待用户检查后再进入 Phase 2.1 |
| `TASK-P2-SPATIAL-001` | P1 | `[x] DONE` | Phase 2.1 Spatial & Motion Reconstruction（场景空间关系、遮挡层级、手臂真关节拆分、Pickup/Place 连续接触与增强 Playground） | 依赖专业动画 Skill 体系；保持原始素材与窗口物理兼容 | 已完成；分层遮挡、真关节拆分、连续接触与增强 Playground 已落地，7个测试文件25/25全过，Tauri实测截图已获取 |
| `TASK-P2-REFINEMENT-001` | P1 | `[x] DONE` | Phase 2.2 Character Refinement & Layout Editor（单实例窗口、交互式场景布局编辑器、连续三次贝塞尔柔性曲线 Rig、打磨动作与增强 Playground） | 依赖 Phase 2.1 基线；保持原始素材与窗口物理兼容 | 已完成；Tauri单实例聚焦已验证，布局编辑器支持拖拽/缩放/输入/撤销重做/持久化，连续三次贝塞尔曲线消除了关节三角形阴影，36/36测试全过，实机桌面截图已就绪 |
| `TASK-P2-BOSS-STATES-001` | P1 | `[x] DONE` | 从用户已保存母版派生8个正式老板状态，独立预览、保存与可复用场景文件 | 依赖 Phase 2.2；不改原始 SVG/PNG，不启动 Phase 3 业务状态机 | 已交付8组 scene.json、原生预览与说明；保存恢复/40次切换/母版恢复通过，build与36/36测试通过，详见 states/QA.md |
| `TASK-P2-POSE-FIX-001` | P1 | `[x] DONE` | 用户已确认8状态后的一轮动作学修正：肘关节自然弯曲方向（禁止反折）+ 头部稳定（身体弯、头轻跟随） | 依赖用户已确认8状态；不重置布局、不改资产、不重做状态语义 | 已完成：头部刚性跟随（NECK_WEIGHT_H 0.6）+ 面部 0.3× 衰减落地；6个反折状态手臂路线重排；scene.json/preview.png 8份再生成；守卫测试46/46、build、哈希不变均通过；证据见 states/QA.md §6 |
| `TASK-P2-STATE-FIX-002` | P1 | `[x] DONE` | 用户验收反馈轮：素材缺角/缺边线修复（前置）+ 看料放大镜贴脸、汗滴朝头顶、切垮改碎石、收摊托腮肘撑桌 | 依赖用户对8状态的验收反馈；不改布局母版与语义骨架 | 已完成：6素材（5气泡+jade_tray）从原图重提取，画布足迹不变，qc.json 已更新（见 ASSET_REPAIR_REPORT.md）；4项状态修正见 states/QA.md §7；46/46 测试 + build 通过，8预览重截目检通过 |
| `TASK-P3-STATE-001` | P2 | `[ ] TODO` | 建立正式 gesture / event / state machine / actor 边界 | 依赖 Phase 1 与 Phase 2 | 以 [STATE_MACHINE.md](docs/STATE_MACHINE.md) 为设计基线 |
| `TASK-P3-CHAIN-001` | P1 | `[x] DONE` | Phase 3.1 首条连续动作链：waiting_idle → 拿手电 → 翻腕半圈 → 对准原石看料 → 放回（可循环） | 用户明确指令；复用 GSAP/SVG Rig/附件点；不重置用户场景布局；不做其他动作与状态机 | 已完成：链式主时间线（repeat −1）+ 时间→相位纯函数绑定状态机 + FK 反解；按用户反馈加入翻腕半圈（back.out 过冲）并修复旋转未写入场景的缺陷；61/61 测试 + build 通过；翻腕中/瞄准/回翻三帧实拍验收通过；接口见 docs/animation/CHAIN_INTERFACE.md |
| `TASK-P3-CHAIN-006` | P1 | `[x] DONE` | Phase 3.1F 二轮验收修正：笔尖再左倾 15°（-19°）、画线随石移动确认、推石连续性绑定（石头不闪现）、原石推到秤后（底部在灰桌布、图层在秤下）、切割时石头在机器上方、颤动基准修复（消除石头闪现）、开窗石单手收回 + 机器归位顺序确认 | 用户二轮五项反馈；不覆盖手电链与已确认部分；布局文件不动 | 已完成：70/70 测试 + build；落桌/收回/结束三帧实拍 + 笔角度与标记 DOM 断言；见 CHAIN_INTERFACE.md |
| `TASK-P3-CHAIN-005` | P1 | `[x] DONE` | Phase 3.1E 用户验收修正：记号笔拆体/帽、切线右缘黑虚线随石移动、手臂下潜深度、推石到秤后、切石机正前方落位、右手扶机左手持石、左手单收开窗石、顺序归位、合并画线按钮 | 用户五项反馈；不覆盖手电链验收结果；布局文件不动 | 已完成：70/70 测试全绿 + build；推石/落位/切割/收回/归位五帧实拍 + 标记 DOM 断言（组内随石移动）；见 CHAIN_INTERFACE.md |
| `TASK-P3-CHAIN-004` | P1 | `[x] DONE` | Phase 3.1D：记号笔拆分笔体/笔帽、切线改右侧黑虚线、切石编排 v3（推石让位→桌后抱机→接力滑石→举石+放大镜验石→依次归位→摆新原石）、手臂下潜（整臂 z-order 入 stash）、合并画线按钮 | 用户四项反馈；不覆盖已验收节奏；布局文件不动 | 已完成：marker_body/cap 资产拆分 + marker_cap 对象注册（scene.json 24 对象重导出）；71→70 测试全绿 + build；六帧实拍验收（推石/抱机/落桌/切割/举石验石/新石归位）；组合链 30.7s |
| `TASK-P3-CHAIN-003` | P1 | `[x] DONE` | Phase 3.1C 道具收纳系统：stash 层（老板前/桌后遮挡）+ STOW_SPOTS 收纳位 + 手电/切石链改为掏出—使用—归位（真实图层切换）+ 切石机 2× + 落桌卡通颤动；桌上只留秤/石/笔 | 用户明确指令；不覆盖已验收链的既有节奏；静态状态与保存布局不动 | 已完成：71/71 测试 + build；掏出浮现/归位沉没/举机过顶/落桌四帧实拍验收；见 prop-storage.ts 与 CHAIN_INTERFACE.md §2.5 |
| `TASK-P3-CHAIN-002` | P1 | `[x] DONE` | Phase 3.1B：marking_stone 画切线链 + cutting_stone 切石链 + 组合预览；复用 chain-kit，渐进画线标记，切割含刀盘表现/碎屑/开窗转换（底对齐连续、预留随机品质接口） | 用户明确指令；不覆盖手电链与用户场景布局；不做打磨/销售/品质系统/营业状态机 | 已完成：chain-kit 抽取 + chain-fx（渐进画线/刀盘旋转/振动）+ 三新链注册 + Playground 三入口；77/77 测试 + build 通过；画线中/画完/搬运/切割/开窗/放回六帧实拍验收；详见 docs/animation/CHAIN_INTERFACE.md 与本轮实施报告 |
| `TASK-P4-PHYSICS-001` | P2 | `[ ] TODO` | 将已收编 physics 接入正式状态机、fling、落下和窗口边界 | 依赖 Phase 1–3；Prototype physics 不需要重做 | 复用 `src/physics`，补齐正式生命周期和回归 gate |
| `TASK-P5-BEHAVIOR-001` | P3 | `[ ] TODO` | idle、walking、sleep 和自主调度 | 依赖 Phase 4 | 暂不执行 |
| `TASK-P6-GAMBLING-001` | P3 | `[ ] TODO` | stall、inspect、grind、cut 和结果反应 | 依赖 Phase 2–5 | 暂不执行 |
| `TASK-P8-EFFECTS-001` | P3 | `[ ] TODO` | fling 丰富化、石头粒子和视觉效果 | 依赖 Phase 4 与资源 pipeline | 暂不执行 |
| `TASK-P10-AI-001` | P4 | `[ ] TODO` | 可选 AI / 外部状态联动 | 依赖本地行为稳定且用户明确启用 | 暂不执行 |
| `TASK-P11-RELEASE-001` | P1 | `[ ] TODO` | 打包、稳定性、长时 soak 和发布候选 | 依赖 Phase 1–10 中纳入发布范围的任务 | 暂不执行 |
| `TASK-ARCH-LIVING-001` | P1 | `[x] DONE` | 表现力架构重构：从“逐帧拼接/手写坐标时间轴”改为参数化程序动画（Living Rig：姿态向量 + 二阶动力学 + 约束求解 + 协程动作 + 行为调度），交付可运行纵切 | 用户 2026-12-13 明确指令“整个修整、可改 2D/3D/整体设计”；未改原始美术目录、未覆盖既有未提交代码、未动 Godot 工作树 | 已完成：`src/living/` 纵切 + `living.html` 入口 + `tests/living/` 16 项不变量测试；tsc、86/86 测试、多入口 build 通过；浏览器逐段截图验收；见 [ADR-002](docs/decisions/ADR-002-living-rig.md) |
| `TASK-ARCH-LIVING-002` | P1 | `[ ] TODO` | Living Rig 桌面实机验收（全屏窗口版，ADR-004）：真实鼠标下的穿透命中、拎起满屏甩/抛、拖桌子或凳子平移摊位、坐凳等客与切割机图层目检、125%/150% DPI、多显示器 | 依赖 `TASK-ARCH-LIVING-001`、`TASK-LIVING-SCREEN-001`；需要用户本机操作 | 用户运行 `pnpm tauri dev` 后反馈。调试版实机已核对工作区铺满、穿透、画布跟随、控制台无错误；资源占用已实测（ADR-004 §4） |
| `TASK-ARCH-LIVING-003` | P2 | `[?] DECISION_REQUIRED` | 旧管线去留与迁移范围：`index.html` SVG/GSAP 动作链、Godot 逐帧谱系是否冻结为参考；切石/画线/称重等摊位动作是否迁移为协程脚本 | 需用户决定；本轮未删除或修改任何旧管线文件 | 用户确认后再登记具体迁移任务 |
| `TASK-LIVING-JADE-001` | P1 | `[x] DONE` | 玉料模型与结果分支：按正式仓库 `JADE_RESULT_MAPPING` 的 10 个切石分支 + J4 规划的 3 个新分支建参数化玉料（皮壳/种水/绿色分布/雾/裂/癣），单次抽样；J1 配方目录；程序化绘制原石、开窗、切面、半成品与成品；`living.html?jade` 图鉴 | 用户 2026-12-13 明确指令“看石-磨石-切石-加工成品依次做出来，按玉质分支”；不改正式仓库与原始素材 | 已完成：`src/living/jade/`；材质不变量测试见 `tests/living/jade-business.test.ts`；见 [ADR-003](docs/decisions/ADR-003-jade-business.md) |
| `TASK-LIVING-JADE-002` | P1 | `[x] DONE` | 看石：打灯透光颜色与强度、放大镜看皮壳表现（松花/蟒带/裂）都由玉料推出，老板据此给出判断与反应 | 依赖 `TASK-LIVING-JADE-001` | 已完成：拿起翻看、举高透光、手电扫照、按把握给出 4 档反应；浏览器逐段核对 |
| `TASK-LIVING-JADE-003` | P1 | `[x] DONE` | 磨石：取出角磨机擦皮开窗、喷水看色，窗口所见按玉料分支（见绿/见雾/干灰/见裂）并给出反应 | 依赖 `TASK-LIVING-JADE-001` | 已完成：磨头笔开窗 → 喷水 → 读窗（7 种读数），雾/干时可能再往深磨；任意时刻打断后可恢复 |
| `TASK-LIVING-JADE-004` | P1 | `[x] DONE` | 切石：画线、上切石机切开、翻面亮出切面，13 个结果分支各有切面、气泡与表情（涨/垮的戏剧反转） | 依赖 `TASK-LIVING-JADE-001` | 已完成：对开/切片/斜切开窗/多面 4 种切法，切面放大气泡 + 分档反应；劈开后被打断由 `settleCut` 收尾 |
| `TASK-LIVING-JADE-005` | P1 | `[x] DONE` | 加工成品：按材料从 J1 配方中选成品，画线/掏芯/切形/雕刻/打孔/抛光/清洗/穿绳等工序程序化推进，成品上托盘展示；废料与裂料走清扫/挑拣闭环 | 依赖 `TASK-LIVING-JADE-004` | 已完成：19 个配方、22 种工序全部跑通；取料在原料上留洞；单手托盘展示；测试逐配方覆盖 |
| `TASK-LIVING-JADE-006` | P2 | `[x] DONE` | 把看石→磨石→切石→加工串成自主营业循环，由行为大脑调度，可随时被戳/拎起打断 | 依赖 `TASK-LIVING-JADE-002`～`005` | 已完成：无人干预 15 分钟完成 3 单半，展示后按真实时间换料；开发面板“营业下一步/看石/擦窗/切石/加工一道/加工到底/换料” |
| `TASK-LIVING-JADE-007` | P1 | `[x] DONE` | 赌石摊营业目检：看石/擦窗/切石/加工/展示/换料的节奏、表情与成品观感 | 依赖 `TASK-LIVING-JADE-006` | 用户 2026-12-13 目检认可；反馈的切割机图层问题拆为 `TASK-LIVING-JADE-008` |
| `TASK-LIVING-JADE-008` | P1 | `[x] DONE` | 切割机图层：从桌下掏出时机器在桌布后面，抬过桌沿后才到桌面上；收回时反过来 | 用户 2026-12-13 目检反馈 | 已完成：手的目标显式声明层级，手连同道具整体越过桌沿才换层；测试覆盖整段切石；见 [ADR-004](docs/decisions/ADR-004-fullscreen-window-and-seat.md) §1 |
| `TASK-LIVING-SEAT-001` | P1 | `[x] DONE` | 闲置固定状态：坐在桌子后面的凳子上等客，进入营业流程时从凳子上下来操作 | 用户 2026-12-13 指令；凳子用资产包 `small_stool.png`（只读引用） | 已完成：坐是运动层的支撑方式（跳上/跳下、腿悬空摆动），开张坐着、营业间隙回凳子等客；`stool.test.ts` 4 项；见 ADR-004 §2 |
| `TASK-LIVING-SCREEN-001` | P1 | `[x] DONE` | 透明窗口改为全屏透明：拎起 Flork 可满屏晃动、抛出，摊位立在任务栏上 | 用户 2026-12-13 指令；沿用 ADR-001 整窗穿透 + 后端光标流 | 已完成：窗口铺满工作区（`fit_to_work_area`），摊位可拖动并记住位置，屏幕地面与坡道、整身撞墙撞顶、跟随画布；`screen.test.ts` 7 项、`follow-canvas.test.ts` 5 项，调试版实机核对；见 ADR-004 §3 |
| `TASK-LIVING-LEGS-001` | P1 | `[x] DONE` | 膝盖朝向：走路时腿的弯曲方向反了，软管腿应朝嘴所在的一侧鼓起，像人的膝盖 | 用户 2026-12-13 反馈 | 已完成：弯曲侧按身体实际前方（面朝 + 整体旋转）带滞回选择，站、走、坐、跳、拎着、倒挂一致；`knees.test.ts` 6 项；见 ADR-004 §6 |
| `TASK-LIVING-PERF-001` | P2 | `[x] DONE` | 降低常驻资源占用：原来始终 60 fps，约 30–35% 单核（GPU 进程约一半） | 依赖 `TASK-LIVING-SCREEN-001`；实测数据见 ADR-004 §4 | 已完成：模拟照常 120 Hz，呈现由 `FramePacer` + `VisualSampler` 决定，只在看得出变化时重画，动起来仍 60 fps；实机同会话交替 A/B，坐着 14.8% vs 35.6%（均值），营业约省 20%，打瞌睡仍 60 fps；`frame-pacer.test.ts` 11 项（含逐笔录像等价性），5 种子 × 300 s 浸泡 0 违例；10% 目标未完全达到；见 [ADR-005](docs/decisions/ADR-005-frame-pacing.md) |
| `TASK-LIVING-PERF-002` | P3 | `[?] DECISION_REQUIRED` | 继续降常驻占用到约 10% 以下：剩余开销是 9 Hz 线条抖动 × 每帧固定合成开销，加 120 Hz 模拟 | 依赖 `TASK-LIVING-PERF-001`；需要用户决定是否接受观感变化 | 选项见 ADR-005 §5：发呆时线条抖动降频或暂停、zZz 改慢飘、或换呈现技术；用户选定后再做 |
| `TASK-PUBLIC-REPO-001` | P2 | `[x] DONE` | 把 Living Rig 版赌石摊老板单独提取成公开仓库，开箱即用：Windows 安装包（GitHub Releases）+ 网页在线试玩（GitHub Pages）+ 源码一键运行；README 写得俏皮随意 | 用户 2026-12-14 指令；许可证按用户选择：代码 MIT、道具图 CC BY-NC 4.0；发布前按用户追加要求重做控制台（营业与闲置分页、13 个结果分支可单独看样张并指定成品）、改成隐藏入口（连点摊位前小招牌 5 下） | 已完成：仓库 https://github.com/1019zita/flork-jade-stall （首个提交 `9a2d0bb`，作者用 GitHub noreply 邮箱），Release `v0.1.0`（`FlorkPet_0.1.0_x64-setup.exe`，3.5 MB），网页 https://1019zita.github.io/flork-jade-stall/ （Actions 部署成功）；新仓库 83/83 测试、tsc、两种构建、发布版实机（窗口铺满工作区、控制台默认隐藏、连点招牌开关、无报错）通过。控制台重做、隐藏入口、指定成品已同步回本工作区（`TASK-LIVING-PANEL-001`） |
| `TASK-LIVING-PANEL-001` | P2 | `[x] DONE` | 把公开仓库里重做的控制台和隐藏入口同步回本工作区：营业 / 闲置 / 表情 / 设置分页，13 个结果分支可单独看样张、当场换料、指定成品，发布版默认隐藏、连点摊位前小招牌 5 下打开 | 用户 2026-12-14 指令“同步回去”；只搬控制台相关改动，公开仓库专用的资产路径、注释和精简过的窗口外壳不搬 | 已完成：新增 `tap-counter.ts`、`control-panel.test.ts`（7 项），替换 `dev-panel.ts`、`jade-gallery.ts`（抽出 `sampleBranch`）、`living.css` 控制台样式，`living-app.ts` 接线（招牌连点、面板位置、换料与指定成品），`StallScene.forcedRecipe` 与加工时生效；tsc、20 个文件 153/153、`pnpm build` 通过，`living.html?dev` 无头浏览器逐项核对、连点招牌开关正常、无报错；已应用户要求提交到 `prototype/physics-feel`（未推送） |
| `TASK-ARCHIVE-001` | P0 | `[x] DONE` | 封存：处理旧仓库遗留 PR、把只在本地的分支和文件夹推上 GitHub、旧仓库设为公开作为创作历史、删除本地所有 flork 工作树和缓存 | 用户 2026-12-15 指令：PR“能无误伤地合并就合并，不行就丢弃”；公开前已扫描全部历史无密钥，用户知悉 main 上 9 个提交带 Outlook 邮箱仍选择公开 | PR #10（J2-B/J3 加工垂直切片）main 自它创建后未变、无冲突、36 项 Python 测试通过，已合并（`010e630`）；推送 `main`（Godot 逐帧原型，含已合并的 PR #10 J2-B/J3 加工垂直切片）、`prototype/physics-feel`（Living Rig 完整开发过程与这些管理文档）、`spike/window-passthrough`、`feat/j5a-daily-loop-actions`、`fix/stone-cutting-v3-visual`、`archive/phase-a0-spec-experiment`（A0 规格实验文件夹）；旧仓库改为公开；本提交推送后删除本地全部副本与缓存。以后要改：从 GitHub 克隆 |

## 已完成专项：`TASK-P2-BOSS-STATES-001`

- 来源：用户“正式制作 Flork 赌石摊老板的其他动作/状态版本”指令；已按首轮3项、第二轮5项完成。
- 母版：`states/baseline.scene-layout.json`，来自用户 Save 的场景（桌子 `70,98.52,1.42,0`）；历史角色偏移仅在读取时归一化，不覆盖该记录或用户持久化布局。
- 完成标准：8个状态分别有可载入场景、PNG预览和资产/语义说明；首轮3项先实机核对，其余5项再推进；状态切换、返回母版、保存/恢复、原有动作互斥均实际运行。
- blocked by：无；blocks：无。正式 Phase 3 状态机及未关闭 gate 不在本轮范围。
- 完成时间：2026-11-05。证据：`states/README.md`、`states/QA.md`、8个状态目录；实际 Tauri 载入/保存/恢复/导出及PNG预览均已验证，原始SVG和37个PNG哈希不变。
- 已修复：类型/导入错误、状态根变换/Timeline争夺、母版Reset、GSAP循环缓存序列化、实际图层导出与手持工具HUD。
- 下一安全动作：用户审阅8张预览，按具体反馈微调对应状态；不自动启动 Phase 3。人工审美与既有原始资产复核不冒充自动通过。

## 当前工作区状态

当前工作区包含用户原始素材目录、本次 `assets/flork-asset-pack/` 资产包改动，以及本轮 Phase 2 runtime 实现；既有未提交修改未被覆盖：

- `references/`
- `工具/`
- `摆位/`
- `老板本体/`
- `走动/`
- `assets/flork-asset-pack/`
- `src/animation/`
- `src/render/workshop/`
- `src/devtools/animation-playground/`
- `docs/ANIMATION_RUNTIME.md`

原始美术目录和 `references/AI-Live-Overflow` 按 AGENTS.md 约束未被实现任务覆盖。

## 已完成：Phase 2 首轮 Workshop Scene 与 Animation Runtime

- 接入：`src/app/flork-pet-app.ts`、`index.html`、`src/styles.css`；保留现有 `src/physics`、拖拽、透明窗口和穿透逻辑。
- runtime 工作副本：`public/assets/rigs/flork.svg` 增加 animation/joint/attachment group；`老板本体/flork.svg` SHA-256 仍为 `2E9FDFBFF6E96869A2E1BC4700FB71F1B99AE406D882F6B8020BF020FA69B7FA`。
- 场景资产：仅从 `assets/flork-asset-pack/png/handdrawn_v2/` 加载桌子、原石、手电筒、记号笔和电子秤；未修改 handdrawn_v2 原文件。
- 证据：`docs/ANIMATION_RUNTIME.md`；`pnpm build`、`pnpm test`（12/12）；Tauri dev 窗口和 production preview 已实际检查。
- 未关闭：`TASK-P2-RIG-001` 仍负责可重复 asset conversion pipeline；Phase 1 D-02/D-03 人工 DPI gate 不变。

## 已完成专项：`TASK-ANIM-SKILLS-001`

- OMP：`omp/18.14.1`；项目级 `.omp/skills/*/SKILL.md` 和 `.omp/agents/animation-director.md` 已建立；`.omp/config.yml` 仅显式开启 `skills.enablePiProject`，未修改全局 config。
- Flork Skills：`animation-spatial-foundation`、`character-body-mechanics`、`prop-contact-interaction`、`svg-rigging-gsap`、`animation-visual-qa`；每个 Skill 均含独立 `references/`，没有伪造或空的脚本。
- 官方 GSAP：只引入 `gsap-core`、`gsap-timeline`、`gsap-utils`、`gsap-plugins`、`gsap-performance`；固定 commit、MIT License 和逐字节哈希证据见 `docs/animation/REFERENCE_SOURCES.md`。
- 文档：`docs/animation/` 已包含场景空间、身体力学、道具接触、运动原则、QA 协议、Skill 路由、来源记录、`ACTION_SPEC.md`、发现报告和 Phase 2.1 计划。
- 发现验证：fresh OMP session 发现全部10个项目 Skill；`animation-director` autoload 全部10个 Skill 且只读。Standalone `omp read skill://...` 的不一致行为已单独记录，不能当作通过证据。
- 边界：本专项没有修改 Workshop Scene、老板 SVG、37 个 PNG、GSAP runtime 或现有 Animation Playground。

## 已完成专项：`TASK-ASSET-HANDDRAWN-002`

- 来源：用户此前“手绘素材拆分与透明底资产化”指令；该资产内容专项已完成，不阻塞当前 Phase 2 runtime。
- 输入：`assets/flork-asset-pack/png/` 内三张 `ChatGPT 图像 2026年11月3日 … .png` 和无扩展名 PNG `可爱手绘灰布桌`；已逐图确认工具、玉石、交互特效、完整灰桌布桌子。
- 验收结果：37项指定命名独立RGBA PNG；外部标签移除、主体内部文字保留、白色填充不抠空、轮廓与纹理不重绘、四周约8%–12%透明留白。视觉总览与自动检查通过。
- 输出：`assets/flork-asset-pack/png/handdrawn_v2/`，含37个PNG、`ASSET_MANIFEST.csv`、`ASSET_MANIFEST.md`、`ASSET_EXTRACTION_REPORT.md`、`CONTACT_SHEET.png`、`qc.json`。
- 验证：最终 smoke check 为 37/37 文件、全部 RGBA、Alpha 同时包含0/255、四边透明、透明RGB清零、4张源图哈希与提取时一致；原图未被覆盖。
- 人工复核：`bubble_cutting.png` 边缘、`raw_stone_open_green.png` 组合语义、`table_gray_cloth.png` 大尺寸家具轮廓；报告中未将这些项目伪装成无需复核。
- 依赖：无；blocked by：无；blocks：无。不改变 Phase 1 gate 与既有第一批/第二批任务结论。
- 完成证据：`ASSET_EXTRACTION_REPORT.md`、`ASSET_MANIFEST.csv`、`CONTACT_SHEET.png`、`qc.json` 及最终 smoke check 输出。

## 已完成处置：`TASK-WORKTREE-001`

用户决定：**先回退，按 ADR-001 干净重做。**

| 项 | 内容 |
|---|---|
| 原改动 | `src-tauri/capabilities/default.json`、`src/app/flork-pet-app.ts`、`src/shell/window/tauri-window-shell.ts`、`src/shell/window/window-shell.ts`，38 插入 / 1 删除 |
| 处置 | 提交到 `spike/window-passthrough`（`86da320`）后回退；`prototype/physics-feel` 工作区恢复为 `17cd209` 干净基线 |
| 否决原因 | 整窗 `WS_EX_TRANSPARENT \| WS_EX_LAYERED` 生效后 WebView2 收不到任何鼠标消息，靠 `pointermove` 恢复交互的代码永远不会触发（H-04 死锁） |
| 附带的虚假声明 | `trayExit: true` 与 `hitRegionPassthrough: true` 在无托盘、无验收证据时被写入 `VERIFIED_WINDOW_SHELL_CAPABILITIES` |
| 证据 | tao 0.37.1 `window_state.rs:282-283`；MSDN 分层窗口命中测试语义；[Tauri #13070](https://github.com/tauri-apps/tauri/issues/13070) 维护者回复 |

## 已完成但不再进入队列

- Prototype P Physics Feel Vertical Slice。
- Prototype Consolidation，提交：`2686aac2223ea3b7c5eb2d7db15d281070280158`。
- 参考项目研究、架构、资源规范、状态机和路线图基线。
