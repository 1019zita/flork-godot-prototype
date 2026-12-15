# FlorkPet Decision Register

> 根目录索引；详细背景和验收规则以链接的文档为准。

| ID | 决策 | 状态 | 依据 |
|---|---|---|---|
| `DEC-001` | 使用 Tauri 2 + WebView2 + TypeScript/Vite；Electron 为明确回退 | 已确认，Phase 1 gate 待验收 | [ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| `DEC-002` | 角色使用 inline SVG DOM，body/head/face/四肢独立寻址 | 已验证并收编 | [ASSET_SPEC.md](docs/ASSET_SPEC.md)、[flork.rig.json](public/assets/manifests/flork.rig.json) |
| `DEC-003` | 四肢使用自写 damped spring，不引入 Matter.js/Planck.js | 已验证并收编 | [PROTOTYPE_P_CONSOLIDATION.md](docs/PROTOTYPE_P_CONSOLIDATION.md) |
| `DEC-004` | Soft 作为默认 physics 参数；torso 轻微弹簧，head 保持刚性 | 用户已确认 | [flork.rig.json](public/assets/manifests/flork.rig.json) |
| `DEC-005` | assets-source 与 runtime assets 分离，源 SVG 不回写 | 已确认并执行 | [ASSET_SPEC.md](docs/ASSET_SPEC.md) |
| `DEC-006` | 正式行为使用模块化 state machine / actor；当前尚未实现 | 设计确认，待 Phase 3 | [STATE_MACHINE.md](docs/STATE_MACHINE.md) |
| `DEC-007` | 工作区中的窗口穿透实验不纳入 Phase 1，回退后按 ADR-001 重做 | 已执行 | [ACTIVE_TASKS.md](ACTIVE_TASKS.md)、[ADR-001](docs/decisions/ADR-001-window-shell.md) |
| `DEC-008` | 穿透机制采用整窗 `setIgnoreCursorEvents` 切换，位置源为后端全局光标轮询；否决 WM_NCHITTEST/HTTRANSPARENT | 已确认，待实机 gate | [ADR-001 §4.1](docs/decisions/ADR-001-window-shell.md) |
| `DEC-009` | Phase 2 首轮 clip 使用 GSAP + nested SVG animation groups；`AnimationDirector` 只保留一个 active timeline，physics 继续写独立 physics layer | 已实现；正式状态机待 Phase 3 | [ANIMATION_RUNTIME.md](docs/ANIMATION_RUNTIME.md)、[ARCHITECTURE.md §8](docs/ARCHITECTURE.md) |
| `DEC-010` | 表现力架构改为 Living Rig：姿态向量 + 纯函数几何求解 + 二阶动力学 + 约束（软管肢体、桌沿换层、构造性道具接触）+ 协程动作 + 行为调度，Canvas2D 渲染；桌面窗口入口改为 `living.html`，旧 SVG/GSAP 入口与 Godot 逐帧谱系保留为参考 | 纵切已实现并通过自动化与浏览器验证；桌面实机验收待用户；旧管线去留待用户决定 | [ADR-002](docs/decisions/ADR-002-living-rig.md) |
| `DEC-011` | 赌石摊营业采用玉料“单次抽样”模型：打灯、擦窗、切面、成品都是同一内部场的查询；13 个结果分支与 19 个配方是数据，工序是通用协程，营业由场景状态调度，打断后靠可重入收尾恢复 | 已实现并通过自动化与浏览器验证；用户 2026-12-13 目检认可 | [ADR-003](docs/decisions/ADR-003-jade-business.md) |
| `DEC-012` | Living Rig 窗口改为铺满显示器工作区的全屏透明窗口（穿透机制沿用 DEC-008）：固定缩放、摊位贴任务栏并可左右拖动、屏幕地面 + 坡道、按整个身体算墙和天花板、画布只覆盖有内容的区域；坐是运动层的一种支撑方式；手的桌前/桌后层级由动作声明，整件越过桌沿才换层；腿的膝盖按身体实际前方朝嘴的一侧弯 | 已实现并通过自动化、浏览器与调试版实机检查；真实鼠标手感、DPI、多显示器待用户 | [ADR-004](docs/decisions/ADR-004-fullscreen-window-and-seat.md) |
| `DEC-013` | Living Rig 呈现改为按画面变化节拍：模拟仍是 120 Hz 固定步长，每拍采样画面签名（屏幕像素量 + 离散键），只在紧急、离散变化、线条抖动换帧、快速运动（>24 px/s）或累计漂移超过 ε（≤0.75 px）时重画；动起来用 rAF，其余用 60 Hz 定时器；开发面板可关掉对比 | 已实现并通过自动化（含逐笔录像等价性）与调试版实机 A/B；坐着约 15%（原 35%），10% 目标需改观感，待用户决定 | [ADR-005](docs/decisions/ADR-005-frame-pacing.md) |
| `DEC-014` | Living Rig 版单独提取成公开仓库 `1019zita/flork-jade-stall`（全新历史、GitHub noreply 作者）：代码 MIT、道具图 CC BY-NC 4.0；开箱即用 = NSIS 安装包（GitHub Releases）+ 网页试玩（GitHub Pages，Actions 部署）；控制台发布版默认隐藏，入口为连点摊位前的小招牌 5 下 | 已发布 v0.1.0，线上验证通过；控制台改动已同步回本工作区 | [flork-jade-stall README](https://github.com/1019zita/flork-jade-stall#readme) |
| `DEC-015` | 项目封存：合并旧仓库遗留 PR #10（无冲突、main 未变），只在本地的分支与 A0 实验文件夹推上旧仓库，旧仓库 `flork-godot-prototype` 改为公开作为创作历史，本地所有工作树与缓存删除；以后从 GitHub 克隆 | 已执行（2026-12-15） | `CHECKPOINT.md` 顶部“项目封存” |
