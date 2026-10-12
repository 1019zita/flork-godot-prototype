# FlorkPet Active Tasks

> 唯一未完成任务队列
> 更新日期：2026-10-12
> 当前项目阶段：Phase 1 已启动（Windows 窗口壳与技术 gate）

## 当前队列

| ID | 优先级 | 状态 | 任务 | 依赖 / 阻塞 | 下一步 |
|---|---:|---|---|---|---|
| `TASK-MGMT-001` | P0 | `[x] DONE` | 建立根目录项目管理文档和恢复约定 | 无 | 已完成；本文件为唯一任务队列 |
| `TASK-WORKTREE-001` | P0 | `[x] DONE` | 处理工作区已有的窗口穿透实验改动 | 无 | 已按用户决定回退；实验保存在 `spike/window-passthrough`（提交 `86da320`） |
| `TASK-P1-WINDOW-001` | P1 | `[~] IN_PROGRESS` | Phase 1 Windows 透明窗口、命中区域、鼠标穿透、退出和 DPI gate | 子任务见下 | 按 [ADR-001](docs/decisions/ADR-001-window-shell.md) 执行验收矩阵 |
| `TASK-P1-CURSOR-001` | P1 | `[~] IN_PROGRESS` | 后端全局光标喂给前端，替代 `pointermove` 驱动的穿透切换 | 无 | 实现 Rust 轮询 + 前端 hit-region 决策，并验证穿透后可恢复交互 |
| `TASK-P1-TRAY-001` | P1 | `[ ] TODO` | 系统托盘退出（E-01/E-02） | 无 | 实现托盘并实机验证进程完全退出 |
| `TASK-P1-GATE-001` | P1 | `[ ] TODO` | 实机执行 ADR-001 验收矩阵并回填 §5 | 依赖 `TASK-P1-CURSOR-001`、`TASK-P1-TRAY-001` | 用户在本机执行手动项，模型回填记录 |
| `TASK-P2-RIG-001` | P2 | `[ ] TODO` | 建立可重复的 SVG/manifest 资源转换与校验 pipeline | 依赖 Phase 1 gate；当前 runtime rig 只是收编结果 | 设计转换命令、schema 校验和资源 provenance 检查 |
| `TASK-P3-STATE-001` | P2 | `[ ] TODO` | 建立正式 gesture / event / state machine / actor 边界 | 依赖 Phase 1 与 Phase 2 | 以 [STATE_MACHINE.md](docs/STATE_MACHINE.md) 为设计基线 |
| `TASK-P4-PHYSICS-001` | P2 | `[ ] TODO` | 将已收编 physics 接入正式状态机、fling、落下和窗口边界 | 依赖 Phase 1–3；Prototype physics 不需要重做 | 复用 `src/physics`，补齐正式生命周期和回归 gate |
| `TASK-P5-BEHAVIOR-001` | P3 | `[ ] TODO` | idle、walking、sleep 和自主调度 | 依赖 Phase 4 | 暂不执行 |
| `TASK-P6-GAMBLING-001` | P3 | `[ ] TODO` | stall、inspect、grind、cut 和结果反应 | 依赖 Phase 2–5 | 暂不执行 |
| `TASK-P8-EFFECTS-001` | P3 | `[ ] TODO` | fling 丰富化、石头粒子和视觉效果 | 依赖 Phase 4 与资源 pipeline | 暂不执行 |
| `TASK-P10-AI-001` | P4 | `[ ] TODO` | 可选 AI / 外部状态联动 | 依赖本地行为稳定且用户明确启用 | 暂不执行 |
| `TASK-P11-RELEASE-001` | P1 | `[ ] TODO` | 打包、稳定性、长时 soak 和发布候选 | 依赖 Phase 1–10 中纳入发布范围的任务 | 暂不执行 |

## 当前工作区状态

`git status` 只有未跟踪的用户原始素材目录，没有未提交的源码改动：

- `references/`
- `工具/`
- `摆位/`
- `老板本体/`
- `走动/`

这些目录按 AGENTS.md 约束不得被管理文档或实现任务覆盖。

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
