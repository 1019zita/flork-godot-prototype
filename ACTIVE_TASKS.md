# FlorkPet Active Tasks

> 唯一未完成任务队列  
> 更新日期：2026-10-12  
> 当前项目阶段：Prototype Consolidation 已完成；正式 Phase 1 尚未开始。

## 当前队列

| ID | 优先级 | 状态 | 任务 | 依赖 / 阻塞 | 下一步 |
|---|---:|---|---|---|---|
| `TASK-MGMT-001` | P0 | `[x] DONE` | 建立根目录项目管理文档和恢复约定 | 无 | 已完成；以后以本文件为唯一任务队列 |
| `TASK-WORKTREE-001` | P0 | `[?] DECISION_REQUIRED` | 处理当前工作区已有的窗口穿透实验改动 | 需要确认这些改动是否属于 Phase 1 工作及是否保留 | 先审查 `git diff`，再决定拆分提交、纳入 Phase 1 或回退 |
| `TASK-P1-WINDOW-001` | P1 | `[ ] TODO` | 完成 Windows 透明窗口、命中区域、鼠标穿透、退出和 DPI gate | 依赖 `TASK-WORKTREE-001`；需用户明确开始正式 Phase 1 | 按 [ADR-001](docs/decisions/ADR-001-window-shell.md) 执行验收矩阵 |
| `TASK-P2-RIG-001` | P2 | `[ ] TODO` | 建立可重复的 SVG/manifest 资源转换与校验 pipeline | 依赖 Phase 1 gate；当前 runtime rig 只是收编结果 | 设计转换命令、schema 校验和资源 provenance 检查 |
| `TASK-P3-STATE-001` | P2 | `[ ] TODO` | 建立正式 gesture / event / state machine / actor 边界 | 依赖 Phase 1 与 Phase 2 | 以 [STATE_MACHINE.md](docs/STATE_MACHINE.md) 为设计基线 |
| `TASK-P4-PHYSICS-001` | P2 | `[ ] TODO` | 将已收编 physics 接入正式状态机、fling、落下和窗口边界 | 依赖 Phase 1–3；Prototype physics 不需要重做 | 复用 `src/physics`，补齐正式生命周期和回归 gate |
| `TASK-P5-BEHAVIOR-001` | P3 | `[ ] TODO` | idle、walking、sleep 和自主调度 | 依赖 Phase 4 | 暂不执行 |
| `TASK-P6-GAMBLING-001` | P3 | `[ ] TODO` | stall、inspect、grind、cut 和结果反应 | 依赖 Phase 2–5 | 暂不执行 |
| `TASK-P8-EFFECTS-001` | P3 | `[ ] TODO` | fling 丰富化、石头粒子和视觉效果 | 依赖 Phase 4 与资源 pipeline | 暂不执行 |
| `TASK-P10-AI-001` | P4 | `[ ] TODO` | 可选 AI / 外部状态联动 | 依赖本地行为稳定且用户明确启用 | 暂不执行 |
| `TASK-P11-RELEASE-001` | P1 | `[ ] TODO` | 打包、稳定性、长时 soak 和发布候选 | 依赖 Phase 1–10 中纳入发布范围的任务 | 暂不执行 |

## 当前工作区发现

`git status` 显示以下已跟踪文件存在未提交修改：

- `src-tauri/capabilities/default.json`
- `src/app/flork-pet-app.ts`
- `src/shell/window/tauri-window-shell.ts`
- `src/shell/window/window-shell.ts`

这些改动涉及 `setIgnoreCursorEvents` 和 hit-region 穿透。它们没有在本次管理文档任务中修改、验证或提交，不能视为 Phase 1 已通过。

## 已完成但不再进入队列

- Prototype P Physics Feel Vertical Slice。
- Prototype Consolidation，提交：`2686aac2223ea3b7c5eb2d7db15d281070280158`。
- 参考项目研究、架构、资源规范、状态机和路线图基线。

