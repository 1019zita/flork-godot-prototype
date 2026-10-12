# FlorkPet Checkpoint

> 更新日期：2026-10-12  
> 当前续接状态：暂停在正式 Phase 1 之前

## 最近完成点

- Prototype P 的人工手感已确认，Soft 为默认参数。
- physics、rig manifest、pointer sampling、WindowShell 和 dev-only tuning panel 已完成收编。
- 最近一次收编提交：`2686aac2223ea3b7c5eb2d7db15d281070280158`。
- `pnpm test`、`pnpm build`、`cargo fmt --check` 和 `cargo check` 已通过。
- Tauri 开发启动冒烟已完成；发布级窗口穿透矩阵尚未执行。

## 精确续接点

下一次继续工作时，先处理 `TASK-WORKTREE-001`：

1. 阅读四个未提交文件的完整 diff。
2. 判断穿透实验是独立的 Phase 1 spike、应收编的正式实现，还是需要回退的未授权工作区残留。
3. 不修改 Prototype P 已收编模块，除非新的窗口 gate 证据要求接口调整。
4. 决定后再更新任务状态、ADR-001 和对应提交边界。

## 不要重复

- 不重新实现或重新调参 Prototype P physics。
- 不重做原始 SVG 复制、rig mapping 或 manifest 初始设计。
- 不开始 idle、walking、stall、cut、particles、AI 或 installer。
- 不把已有 Tauri 配置当作 Phase 1 gate 已通过。

## 暂停原因

当前用户只要求建立项目管理文档；正式 Phase 1 尚未获得本 checkpoint 所需的开始指令。工作区还有未提交的穿透实验改动，必须先完成归属判断。

## 运行状态

本项目没有服务器任务或后台实验运行目录。上次开发启动进程已结束；本 checkpoint 不授权启动、恢复或重跑程序。

