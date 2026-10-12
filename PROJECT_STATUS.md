# FlorkPet Project Status

> 更新日期：2026-10-12  
> 分支：`prototype/physics-feel`

## 总体状态

| 项目 | 状态 |
|---|---|
| 当前阶段 | Prototype Consolidation 已完成 |
| 正式 Phase 1 | 尚未开始 |
| 默认 physics | Soft，已由用户人工确认 |
| 当前 gate | 等待窗口穿透工作区改动归属确认，然后才进入 Phase 1 |
| 最近提交 | `2686aac2223ea3b7c5eb2d7db15d281070280158` |
| 发布状态 | 不可发布；没有 installer、autostart、updater 或 release soak |

## 已验证事实

- Tauri 2 + WebView2 + TypeScript/Vite 构建链可启动。
- runtime SVG 能独立控制 body、head、face、左右手和左右腿。
- limb damped spring、torso spring、finite guard、长度/速度限制和 sleep/wake 已有自动测试。
- 原始 `老板本体/flork.svg` 保持未修改，source copy 与原始 hash 一致。
- `references/AI-Live-Overflow` 仅作为研究证据，未参与构建。

## 尚未验证

- Windows 透明区域动态穿透在正式 Phase 1 验收矩阵中的稳定性。
- 100%/125%/150% DPI 和多显示器坐标。
- 50 次交互/穿透切换和 10 分钟混合操作。
- 任务栏隐藏、托盘退出、长期资源基线和发布级稳定性。
- Phase 2 可重复资源转换 pipeline。
- Phase 3 正式状态机与 Phase 4 fling/落下接入。

## 风险与当前处理

| 风险 | 当前判断 | 处理 |
|---|---|---|
| 穿透实验改动尚未归属 | `[?] DECISION_REQUIRED` | 见 `TASK-WORKTREE-001`，先审查 diff |
| Phase 1 平台事实未验收 | 未阻塞 Prototype Consolidation，但阻塞正式产品基线 | 按 ADR-001 建立实机证据 |
| 行为范围尚未实现 | 计划内，不是故障 | 保持 idle/stall/cut/particles/AI 不启动 |

## 证据入口

- [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [ROADMAP.md](docs/ROADMAP.md)
- [PROTOTYPE_P_CONSOLIDATION.md](docs/PROTOTYPE_P_CONSOLIDATION.md)
- [ADR-001-window-shell.md](docs/decisions/ADR-001-window-shell.md)
- [STATE_MACHINE.md](docs/STATE_MACHINE.md)

