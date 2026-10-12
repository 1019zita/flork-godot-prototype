# FlorkPet Project Status

> 更新日期：2026-10-12
> 分支：`prototype/physics-feel`

## 总体状态

| 项目 | 状态 |
|---|---|
| 当前阶段 | Phase 1 实现完成，可自动执行验收项全部通过；待人工项 |
| 正式 Phase 1 | 已启动（用户确认） |
| 默认 physics | Soft，已由用户人工确认 |
| 当前 gate | Tauri 2 通过除 D-02/D-03 外的全部验收项；125%/150% 缩放待人工执行 |
| 最近提交 | `2599d24`（Phase 1 文档）；验收记录更新见 ADR-001 §5 |
| 发布状态 | 不可发布；没有 installer、autostart、updater 或 release soak |

## 已验证事实

- 穿透机制：整窗 `setIgnoreCursorEvents` 切换 + Rust 侧全局光标轮询。开发构建与发布产物各跑 50 次交互/穿透切换，0 失败，穿透后能恢复交互。
- 命中区域 = rig body 椭圆（含 4 px 滞回外扩）∪ titlebar；边界与 `flork.rig.json` 的 hit region 一致，dev 面板仅在开发构建中计入。
- 透明区点击由下层窗口接收；远离角色的透明区（224,449 px）与关闭应用后的桌面逐像素一致，无黑底。
- 拖拽捕获在快速拖拽离开命中区与窗口后仍然正常；命中区随 body offset 精确跟随。
- 光标坐标换算在 100% 缩放下 0 误差。
- 系统托盘退出：菜单项 `退出 FlorkPet` 激活后进程计数归零。
- 资源基线：idle CPU 0.4–0.5%、拖动 0.2–1.9%；florkpet private 8.1–8.2 MB；WebView2 子进程 WS 126–130.5 MB，无持续增长。
- `pnpm test` 12/12、`pnpm build`、`cargo fmt --check`、`cargo check`、`pnpm tauri build` 全部通过。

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
