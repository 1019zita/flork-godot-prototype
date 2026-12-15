# FlorkPet Project Status

> 更新日期：2026-12-15
> 分支：`prototype/physics-feel`

## 总体状态

| 项目 | 状态 |
|---|---|
| 当前阶段 | 2026-12-15：项目封存——旧仓库 PR #10 已合并、仓库改为公开作为创作历史，本地副本全部删除，以后从 GitHub 克隆（见 CHECKPOINT）。2026-12-14：Living Rig 版单独发布为公开仓库 `1019zita/flork-jade-stall`（v0.1.0）；呈现改为按画面变化节拍，坐着时常驻 CPU 约减半（ADR-005）；2026-12-13：Living Rig 改为全屏透明窗口（拎起可满屏甩、抛，摊位可左右拖动），加了坐凳等客，修了切割机掏出时的图层（ADR-004），待用户实机手感验收；赌石摊营业循环（ADR-003：13 个结果分支、19 个配方）已经用户目检认可；表现力架构为 Living Rig（ADR-002），桌面窗口入口为 `living.html`；此前：Phase 3.1B 已交付画切线链 + 切石链 + 组合预览；现有四条连续动作链共享 chain-kit/chain-fx；此前 8 状态包、姿态修正、素材修复均完成；Phase 1 人工 DPI 项与 Phase 2 资源 pipeline 仍未关闭 |
| 正式 Phase 1 | 已启动；自动项及用户确认项已通过，D-02/D-03 仍待人工 |
| 当前 gate | 呈现节拍：tsc + 146/146 测试（含逐笔录像等价性）+ build 通过，调试版实机 A/B 坐着 14.8% vs 35.6%；10% 目标待用户决定是否改观感（`TASK-LIVING-PERF-002`）。全屏窗口 / 坐凳 / 图层 / 膝盖朝向：tsc + 135/135 测试 + build + cargo 通过，浏览器逐段核对，调试版实机核对；真实鼠标手感、DPI、多显示器待用户（`TASK-ARCH-LIVING-002`）。赌石摊营业：用户 2026-12-13 目检认可（`TASK-LIVING-JADE-007`）。此前动作链：动作链：77/77 测试、build 通过；三新链逐关键帧实拍验收（渐进画线、机器可见、开窗换石底对齐、零跳变）；Playground 独立+组合播放、暂停/循环/单步/速度齐备；接口见 docs/animation/CHAIN_INTERFACE.md |
| 最近提交 | 封存说明（`TASK-ARCHIVE-001`）已提交并随本分支推上 GitHub；控制台同步与公开仓库记录（`TASK-LIVING-PANEL-001`、`TASK-PUBLIC-REPO-001`）已提交（未推送，见 `git log`）；此前 `e2958db`：呈现节拍（ADR-005）；此前 `f1a7814`：赌石摊营业（ADR-003）+ 全屏窗口 / 坐凳 / 切割机图层 / 膝盖朝向（ADR-004）已一并提交（未推送，见 `git log`）；此前 `57d9a6b` 为 Living Rig 纵切，连同积压的工作区内容 |
| 发布状态 | 本工作区仍不可发布；Living Rig 版已在公开仓库发布 v0.1.0（NSIS 安装包、未签名、无 autostart / updater），网页试玩在 GitHub Pages |
| 锚点资产状态 | Anchor 01 仍为9个第一批资产，已清稿6/9；第二批样稿已新增10个，第一批文件未改动；`handdrawn_v2` 已交付37项新增手绘透明PNG |

## 公开仓库 flork-jade-stall（2026-12-14）

- 仓库：https://github.com/1019zita/flork-jade-stall （公开，全新历史，首个提交 `9a2d0bb`）；Release `v0.1.0`（`FlorkPet_0.1.0_x64-setup.exe`）；网页试玩 https://1019zita.github.io/flork-jade-stall/ 。
- 许可证：代码 MIT，`assets/props/` 道具图 CC BY-NC 4.0（用户选择）。
- 发布前重做控制台：营业 / 闲置 / 表情 / 设置分页，13 个结果分支可单独看样张、当场换料、指定成品；发布版默认隐藏，连点摊位前的小招牌 5 下打开。
- 已验证：83/83 测试、构建、发布版实机、线上页面与安装包下载。
- 控制台重做、隐藏入口、指定成品已同步回本工作区（`TASK-LIVING-PANEL-001`，153/153 测试、构建、浏览器核对通过，已提交，未推送）；两边只差公开仓库专用的资产路径、注释和精简过的窗口外壳。

## 呈现节拍：静止时降帧（2026-12-14）

- 决策：[ADR-005](docs/decisions/ADR-005-frame-pacing.md) / DEC-013。
- 实测：
  - 每呈现一帧有约 0.39% 单核的固定开销（WebView2 透明窗口合成），和画了什么、画布或窗口多大都无关。
  - 降占用的唯一杠杆是每秒呈现几帧。
- 做法：
  - 模拟照常 120 Hz。
  - 每拍采样画面签名，只在紧急、离散变化、线条抖动换帧（9 Hz）、快速运动或累计漂移超过 0.75 px 时重画。
  - 动起来用 rAF（60 fps），其余用 60 Hz 定时器。
- 结果（调试版实机，同会话交替 A/B）：
  - 坐着：14.8% vs 35.6%（均值）；完全静止时每秒只呈现约 10 帧。
  - 营业：约省 20%。
  - 打瞌睡：仍 60 fps，zZz 在飘。
- 已验证：
  - 146/146 测试，含逐笔录像等价性：被跳过的帧与 60 fps 画面相差不超过 0.75 px；
  - 5 种子 × 300 s 浸泡 0 违例；
  - build 通过；实机控制台无错误。
- 风险与未做：
  - 10% 目标没完全达到，再降需要让线条抖动在发呆时降频等观感改动，待用户决定（`TASK-LIVING-PERF-002`）；
  - 人眼 A/B 观感没做，开发面板“省电节拍”开关可对比。
- 提交：已应用户要求提交到 `prototype/physics-feel`（未推送）。

## 全屏透明窗口、坐凳等客、切割机图层（2026-12-13）

- 决策：[ADR-004](docs/decisions/ADR-004-fullscreen-window-and-seat.md) / DEC-012。用户目检认可赌石摊营业后提出三项：切割机掏出时的图层、坐凳等客、全屏透明窗口。
- 切割机图层：手在桌前还是桌后由动作声明，手连同手里的东西整体越过桌沿才换层；掏出时机器先在桌布后面升起，高过桌沿才到桌面上，收回反过来。
- 坐凳等客：坐是运动层的一种支撑方式；开张坐在凳子上，营业间隙回凳子晃腿、等客，要干活时跳下来。
- 全屏窗口：窗口铺满显示器工作区，摊位贴着任务栏、可左右拖动并记住位置；Flork 可以被拎着满屏甩、抛，按整个身体撞墙撞顶不出屏；落在摊位外会小跑回去；画布只覆盖有内容的区域。
- 已验证：129/129 测试、build、cargo 通过；浏览器逐段核对；调试版实机核对工作区铺满、穿透、画布跟随、控制台无错误。
- 资源：1080p 下 WebView2 合计约 30–35% 单核，GPU 3D 约 2%；画布大小 A/B 无差别，降帧另立任务（`TASK-LIVING-PERF-001`）。
- 膝盖朝向（`TASK-LIVING-LEGS-001`）：走路时膝盖原来朝后；现在腿的弧线按身体实际前方鼓起，站、走、坐、跳、拎着、倒挂都朝嘴的一侧，像人的膝盖（ADR-004 §6）。
- 风险：真实鼠标手感、125%/150% DPI、多显示器未测；全屏置顶窗口若穿透失效会挡住整个桌面（拖拽锁已覆盖 pointerup / pointercancel / lostpointercapture，托盘可退出）。
- 工作区：新增 `src/living/render/follow-canvas.ts`、四个测试文件、ADR-004；修改 `src-tauri/src/lib.rs` 与 `src/living/` 下若干文件；已与赌石摊营业一并提交。

## 赌石摊营业循环（2026-12-13）

- 目检：用户 2026-12-13 认可；反馈的切割机图层问题已按 ADR-004 修正。

- 决策：[ADR-003](docs/decisions/ADR-003-jade-business.md) / DEC-011。玉料在买进时单次抽样，打灯颜色、擦窗读数、切面、成品颜色都是同一内部场的查询，前后天然一致；13 个结果分支与 19 个配方是数据，22 种工序是通用协程。
- 流程：看石（翻看、透光、手电扫照、判断）→ 擦窗（磨头笔开窗、喷水、读窗，雾/干时再往深磨）→ 切石（取切割机、画线、装夹、切割、开面亮相、两半摆好、收机器）→ 按配方逐道加工（去皮、切片、画线、掏芯/切形/车蛋面/粗雕、修形、雕纹、打孔、粗抛/细抛、清洗、穿绳/串珠、镶嵌/底座）→ 托盘展示 → 换料；废料走清扫，裂料走敲解挑拣再清扫。
- 已验证：19 个配方逐一无渲染跑通并检查成品上托盘、取料留洞、换料复位；切石/擦窗在任意时刻被打断后都能完成整单；无人干预营业 15 分钟完成 3 单半；浏览器逐工序目检。
- 同时修正：弯腰改为几何查表求解（放回工具不再够不到）、放下东西后手不再钉在原地、托盘单手展示不挡脸、深色料上画线可见、页面隐藏时启动不再卡住、展示后按时换料。
- 风险：无音效；雕件轮廓偏抽象；营业节奏（一单约 4–5 分钟）需用户感受后调整。
- 工作区：新增 `src/living/jade/`、`src/living/motion/jade-actions.ts`、`src/living/devtools/{jade-gallery,contact-sheet}.ts`、`tests/living/jade-business.test.ts`、`docs/decisions/ADR-003-jade-business.md`，并修改 `src/living/` 下若干文件（见 CHECKPOINT）；已与 ADR-004 的改动一并提交。

## 表现力架构重构：Living Rig（2026-12-13）

- 决策：[ADR-002](docs/decisions/ADR-002-living-rig.md) / DEC-010。角色不再由逐帧 PNG 或手写时间轴驱动，而是“姿态向量 → 纯函数几何”，配合二阶动力学、约束求解、协程动作和行为调度，在 Canvas2D 上实时渲染。
- 入口：桌面窗口加载 `living.html`；旧版 `index.html`（SVG/GSAP 动作链）与 Godot 逐帧谱系保留未改，去留待用户决定（`TASK-ARCH-LIVING-003`）。
- 已验证：tsc 通过；86/86 测试通过（新增 16 项不变量测试）；多入口 build 通过；浏览器预览逐段截图核对。
- 风险：透明窗口下 Canvas2D 整窗重绘的资源占用未实测；DPI 未实测；切石等摊位动作尚未迁移。
- 工作区：本轮新增文件均在 `src/living/`、`tests/living/`、`living.html`、`docs/decisions/ADR-002-living-rig.md`，另改 `vite.config.ts` 与 `src-tauri/tauri.conf.json` 各一处；均未提交。

## 动画知识基础设施

- 已交付五个 Flork 项目级 Skill、五个官方 GSAP Skill、`docs/animation/`、`ACTION_SPEC.md`、来源/License 记录和 OMP 发现报告。
- fresh OMP launch 已发现全部10个项目 Skill；只读 `animation-director` 的 `autoloadSkills` 已验证加载同一组10个 Skill。
- `.omp/config.yml` 仅设置项目级 `skills.enablePiProject: true`；未修改全局 OMP config，未重新安装 `gsap@3.15.0`。
- 本专项只修改知识、路由、项目状态和发现配置；没有修改 Workshop Scene、老板 SVG、37 个 PNG、GSAP runtime 或 Playground。
- Standalone `omp read skill://...` 仍有已记录的 project-skill 解析不一致；正常 fresh launch discovery gate PASS，见 [OMP_SKILL_DISCOVERY_REPORT.md](docs/animation/OMP_SKILL_DISCOVERY_REPORT.md)。


## Phase 2.1 空间与动作重构事实

- 空间契约与语义锚点经可见轮廓测量确定并由 `src/animation/spatial-foundation.ts` 导出：地面接触 `120.8`、桌面工作面 `[60.73, 80.00]`、原石静止接触 `(88.0, 74.07)`。
- 分层与遮挡结构重构：在单一 SVG 树内建立 `flork__root`（桌后双腿与躯干）→ `workshop__table_layer`（桌子与桌布）→ `workshop__props_layer`（桌面陈列道具）→ `flork__arms_root`（探在桌前的手臂）→ `workshop__held_layer`（手持道具层），消除跨容器层级割裂，老板自然立于桌后，遮挡关系与工作面比例正确。
- 手臂真关节拆分：肩腕中点拆分上臂与前臂，圆头端点保证静止状态与原图手绘线条 100% 吻合，同时支持肘部真实屈曲与肩肘腕协同弧线。
- 道具接触模型：实现完整的 `Reach → Contact → Grasp → Lift → Hold` 与 `Move → Lower → Contact → Release → Settle` 状态机，接触前石头静止，抓取瞬间空间无缝衔接（位移为 0），放置时触桌后再解绑，无瞬移、无悬浮、无穿透。
- Enhanced Playground：提供 Scrubber 进度拖拽与时间显示、`0.25× / 0.5× / 1×` 速度切换、骨骼与抓取点 Overlay 开关、道具显式状态指示。
- 自动化测试套件扩展至 7 个测试文件、25/25 单元测试通过，涵盖空间约束、连续性与生命周期。

## Phase 2.2 角色柔性 Rig 与布局编辑器事实

- Tauri 单实例：引入 `tauri-plugin-single-instance = "2"`，第二实例启动时通过 Windows API 聚焦现有窗口并恢复最小化，进程计数保持为 1，杜绝重复重叠窗口。
- 交互式场景布局编辑器：实现 `src/devtools/scene-layout-editor/scene-layout-editor.ts`，支持 Flork 角色、桌子、原石、手电筒、记号笔、电子秤的直观拖拽、等比例缩放手柄、精确数值微调、对象选中边界与锚点、地面线/桌面线/工作面辅助线、Reset All、Undo/Redo 历史栈。
- 空间约束与配置持久化：子锚点随父对象 Transform 联动，Pickup/Place 自动取更新后的对象坐标；新增 `load_scene_layout` / `save_scene_layout` 命令保存版本化配置到磁盘（浏览器环境回退 localStorage）。
- 编辑模式与窗口拖拽隔离：进入布局编辑模式时锁定交互防止穿透，并暂时屏蔽窗口拖拽事件，退出编辑模式后完全恢复正常桌宠交互与穿透。
- 柔性三次贝塞尔角色 Rig：实现 `src/animation/curve-deformation.ts`，由 GSAP 控制曲线锚点与控制点，肩肘腕形成 C1 切线连续的复合三次贝塞尔曲线，彻底消除了分段旋转时的三角形阴影与折断感；躯干采用二次脊柱曲率柔性弯曲模型，前倾与后仰自然无断点，静止状态与原始 Inkscape 手绘线条 100% 吻合。
- 动作重调：基于柔性 Rig 重新打磨 Idle（呼吸起伏）、Reach（柔和延伸）、Pickup（前倾抓取与后仰提重）、Hold（平稳持握）、Place（触桌释放）。
- 测试全通过：单元测试扩展至 9 个测试文件、36/36 测试全部通过，构建通过，实机 Tauri 透明窗口与桌面截图已归档。

## Phase 2 老板正式状态包

- `TASK-P2-BOSS-STATES-001` 已完成：8个可复用静态关键姿态，保持用户Save母版的摊位尺寸和陈列关系；不等同于完整切割/抛光动画或 Phase 3 状态机。
- 输出：`states/<id>/scene.json`、`preview.png`、`README.md`；使用入口 `states/README.md`，工程与视觉证据 `states/QA.md`。
- 原生Tauri中逐个完整场景round-trip、抓握CTM、动作互斥、母版恢复和布局历史已验证；生产renderer smoke未泄漏开发UI。
- 原始SVG哈希不变，37/37 handdrawn_v2 PNG与原有qc哈希一致；无新增美术、无覆盖用户磁盘保存。
- 原生开发实例保留供查看；下一步只按用户具体视觉反馈局部修订，不自动启动后续阶段。


## Phase 2 姿态动作学修正事实（2026-11-07）

- `curve-deformation.ts`：脊柱曲率只累积到颈部（`NECK_WEIGHT_H=0.6`），头肩块刚性跟随，头部轮廓不随动作卷曲/压缩；面部 tilt 衰减至 `0.3×bend`。`bend=0` 仍逐点还原原始路径，动画与状态共用同一函数。
- 6个状态（waiting/checking/cutting/marking/polishing/failed）手臂路线重排为自然侧折叠，消除"肘部向内反铰链"；opened_green/closing 的举手与托腮因肘点在轮廓外保持不变。
- 新增守卫测试：8状态逐臂"自然侧折叠或肘点在轮廓外" + 头部形状稳定 + 面部衰减断言；46/46 通过。
- 8份 scene.json 与 preview.png 已按新姿态再生成；哈希验证 SVG 与 37 PNG 不变；证据见 `states/QA.md` §6。

## 已验证事实

- 穿透机制：整窗 `setIgnoreCursorEvents` 切换 + Rust 侧全局光标轮询。开发构建与发布产物各跑 50 次交互/穿透切换，0 失败，穿透后能恢复交互。
- 命中区域 = rig body 椭圆（含 4 px 滞回外扩）∪ titlebar；边界与 `flork.rig.json` 的 hit region 一致，dev 面板仅在开发构建中计入。
- 透明区点击由下层窗口接收；远离角色的透明区（224,449 px）与关闭应用后的桌面逐像素一致，无黑底。
- 拖拽捕获在快速拖拽离开命中区与窗口后仍然正常；命中区随 body offset 精确跟随。
- 光标坐标换算在 100% 缩放下 0 误差。
- 系统托盘退出：菜单项 `退出 FlorkPet` 激活后进程计数归零。
- 资源基线：idle CPU 0.4–0.5%、拖动 0.2–1.9%；florkpet private 8.1–8.2 MB；WebView2 子进程 WS 126–130.5 MB，无持续增长。
- `pnpm test` 12/12、`pnpm build`、`cargo fmt --check`、`cargo check`、`pnpm tauri build` 全部通过。
- 第一批“赌石摊老板”锚点素材已完成：统一512×512画布、透明RGBA、8 px主线、白色主体与少量翡翠绿点缀；9个PNG均检测到透明与不透明像素，manifest路径完整。
- 三个返工锚点已改为闭合、低细节的圆润轮廓：两个石头移除 low-poly 折线，切割机移除交叉构造线；三项PNG均通过512×512 RGBA与透明通道检查。
- 围裙与两个气泡的语义线清理已完成：围裙移除顶部绿色弧线，气泡移除无语义弧线与孤立点，出绿气泡仅保留明确 sparkle。
- 第二批首轮10项已完成：统一512×512透明RGBA、8 px圆润黑线、闭合SVG路径；manifest扩展至19个资产，未新增语义不明装饰线。

- `handdrawn_v2` 已完成四张新增手绘总图的37项逐物提取；输出含独立RGBA PNG、透明棋盘格总览、CSV/MD清单和提取报告。
- 手绘资产 smoke check：37/37唯一文件、RGBA、Alpha 0/255、四边透明、透明RGB清零；四张原图哈希与提取时一致。`bubble_cutting`、`raw_stone_open_green`、`table_gray_cloth` 的人工复核边界已写入报告，不能按自动检查替代人工确认。

- Phase 2 首轮场景在现有 `760 × 700` 透明 Tauri 窗口内实际运行：灰布桌、老板、原石、手电筒、记号笔和电子秤可见。
- `Idle` 持续循环；`Reach`、`Pickup`、`Place`、`Reset` 可由 dev Playground 触发。Pickup 绑定状态为 `raw_stone → hand_right`，Place 后为 `none`，原石恢复桌面 home transform。
- `AnimationDirector` 在连续触发动作时先取消旧 timeline；smoke 后最终 `RESET`、无 binding、右臂 animation transform 清空，浏览器 console 无错误。
- production preview 中 Playground、physics tuning 与 rig debug overlay 均隐藏。
- 原始 `老板本体/flork.svg` SHA-256 仍为 `2E9FDFBFF6E96869A2E1BC4700FB71F1B99AE406D882F6B8020BF020FA69B7FA`。

- 动画知识层完成但尚未转入 Phase 2.1 runtime 修复；下一步必须按 [PHASE_2_1_PLAN.md](docs/animation/PHASE_2_1_PLAN.md) 先测量 scene anchors、修复 prop continuity/occlusion，再决定 elbow strategy。

## 尚未验证

- D-02/D-03：125% / 150% 缩放下的拖拽坐标与命中区（需手动改 Windows 显示设置，脚本已备好：`%TEMP%\florkpet-dpi.ps1`）。
- 多显示器坐标（本机只有单显示器 1920×1080）。
- Phase 2 可重复资源转换 pipeline。
- Phase 3 正式状态机与 Phase 4 fling/落下/工作区边界接入。

## 用户已确认（2026-10-12）

- §3.4 10 分钟混合使用：断续使用累计约 10 分钟，无黑底/锁死/僵死/桌面黑屏（方式差异已记录在 ADR-001 §5.1）。
- 物理鼠标托盘右键退出成功，进程消失。

## 风险与当前处理

| 风险 | 当前判断 | 处理 |
|---|---|---|
| `WS_EX_LAYERED` 切换导致黑底/桌面黑屏（Tauri #15947） | 本机 Win11 26300 未复现（50 次切换后透明区仍逐像素等于桌面） | 已加滞回 + 30 ms 节流压低切换频率；人工 10 分钟矩阵继续覆盖 |
| 窗口位置偶发不在预期中心 | 4 次启动中 1 次落在 (1141,419)，连续 3 次重启未复现 | 窗口位置与工作区边界属 Phase 4 范围，届时一并覆盖 |
| 托盘图标在 Win11 默认收进溢出区 | 已确认可通过溢出面板访问并退出 | 若需常驻可见，可在系统设置中提升该图标 |
| 穿透切换依赖前端存活 | 前端异常时窗口停留在最后状态 | 托盘退出独立于前端，仍然可用 |
| 125%/150% DPI 未实测 | 未验证 | 人工执行 D-02/D-03 |
| 前端每次光标事件调用两次 `getScreenCTM()` | 实测 CPU ≤1.9%，未构成问题 | 暂不优化；若后续加入更多命中形状再评估 |

## 证据入口

- [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [ROADMAP.md](docs/ROADMAP.md)
- [PROTOTYPE_P_CONSOLIDATION.md](docs/PROTOTYPE_P_CONSOLIDATION.md)
- [ADR-001-window-shell.md](docs/decisions/ADR-001-window-shell.md)
- [STATE_MACHINE.md](docs/STATE_MACHINE.md)
- [CHECKPOINT.md](CHECKPOINT.md)
