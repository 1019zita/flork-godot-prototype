# FlorkPet Project Status

> 更新日期：2026-10-12
> 分支：`prototype/physics-feel`

## 总体状态

| 项目 | 状态 |
|---|---|
| 当前阶段 | Phase 1 实现完成，实机验收进行中 |
| 正式 Phase 1 | 已启动（用户确认） |
| 默认 physics | Soft，已由用户人工确认 |
| 当前 gate | ADR-001 §5 待回填；E-01/E-02、D-02/D-03 需人工执行 |
| 最近提交 | `17cd209`（管理文档整理）；Phase 1 改动尚未提交 |
| 发布状态 | 不可发布；没有 installer、autostart、updater 或 release soak |

## 已验证事实（本轮新增）

- 穿透机制：整窗 `setIgnoreCursorEvents` 切换 + Rust 侧全局光标轮询；50 次交互/穿透切换 0 失败，穿透后能恢复交互。
- 命中区域 = rig body 椭圆 ∪ titlebar ∪ dev 面板，边界与 `flork.rig.json` 的 hit region 一致。
- 透明区点击由下层窗口接收（`WindowFromPoint` 顶层祖先比对），不是被本窗口吸收。
- 拖拽捕获在快速拖拽离开命中区和窗口后仍然正常，松手后状态正确回落。
- 透明区像素与关闭应用后的桌面截图逐像素一致，未观察到黑底。
- 系统托盘退出已实现（右键菜单 → 退出 FlorkPet）；实际点击验证待人工执行。
- 新增单元测试 `tests/window/passthrough-controller.test.ts`；`pnpm test` 12/12、`pnpm build`、`cargo fmt --check`、`cargo check` 全部通过。

## 尚未验证

- E-01/E-02：托盘右键退出并确认进程完全消失（托盘图标默认收进 Windows 11 溢出区）。
- D-02/D-03：125% / 150% 缩放下的拖拽坐标；跨显示器后不跳位。
- §3.4 稳定性矩阵在发布产物上的完整执行（含 10 分钟混合操作）。
- 资源基线：2 分钟 idle / 2 分钟拖动 的进程数、CPU、private working set。
- Phase 2 可重复资源转换 pipeline。
- Phase 3 正式状态机与 Phase 4 fling/落下接入。

## 风险与当前处理

| 风险 | 当前判断 | 处理 |
|---|---|---|
| `WS_EX_LAYERED` 切换导致黑底/桌面黑屏（Tauri #15947） | 本机（Win11 26300）未复现 | 已加滞回与 30 ms 节流压低切换频率；若 V-01 失败按 `noRedirectionBitmap` 方向排查 |
| 托盘图标可发现性（Win11 默认隐藏到溢出区） | 未验证 | E-01 人工验证；若不可接受需在 ADR 记录并考虑额外退出入口 |
| 125%/150% DPI 未实测 | 未验证 | 人工改缩放后执行 D-02/D-03 |
| 发布产物矩阵未跑完 | 进行中 | release 构建后执行 |
| 前端每次光标事件调用两次 `getScreenCTM()` | 未测量 | 资源基线中观察 CPU；若偏高则缓存 CTM 比例 |

## 证据入口

- [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [ROADMAP.md](docs/ROADMAP.md)
- [PROTOTYPE_P_CONSOLIDATION.md](docs/PROTOTYPE_P_CONSOLIDATION.md)
- [ADR-001-window-shell.md](docs/decisions/ADR-001-window-shell.md)
- [STATE_MACHINE.md](docs/STATE_MACHINE.md)
- [CHECKPOINT.md](CHECKPOINT.md)
