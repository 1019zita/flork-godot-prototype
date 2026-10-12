# FlorkPet Checkpoint

> 更新日期：2026-10-12
> 当前续接状态：Phase 1 实现完成，正在实机验收与 ADR-001 §5 回填

## 最近完成点

- `TASK-WORKTREE-001` 已按用户决定处置：穿透实验保存在 `spike/window-passthrough`（`86da320`），`prototype/physics-feel` 工作区回到 `17cd209` 干净基线。
- 穿透机制定案并落地（DEC-008）：整窗 `setIgnoreCursorEvents` 切换 + Rust 侧 `GetCursorPos` / `ScreenToClient` 轮询喂光标。`WM_NCHITTEST` / `HTTRANSPARENT` 因只对同线程窗口生效而被否决（证据见 ADR-001 §4.1）。
- 新增系统托盘退出（右键菜单 → 退出 FlorkPet）与 `tray-icon` feature。
- 新增 `PassthroughController`：滞回（进入 4 px / 离开 10 px）、最小切换间隔 30 ms、拖拽锁定、初始为穿透。
- 新增单元测试 `tests/window/passthrough-controller.test.ts`（5 例，覆盖恢复交互、滞回、拖拽锁定、抖动节流）。
- `vite.config.ts` 的 dev server 绑定改为 `127.0.0.1`：本机 Vite 8 只监听 `[::1]`，导致 `tauri dev` 等前端就绪 180 s 超时失败。
- 删除了 `VERIFIED_WINDOW_SHELL_CAPABILITIES`（无人引用，且曾被写入未验证的 `trayExit`/`hitRegionPassthrough` 声明）。

## 已实测证据（开发构建，Windows 11 Build 26300，100% 缩放）

| 项 | 结果 | 方法 |
|---|---|---|
| 光标喂给前端 | 前端算出的客户端 CSS 坐标与 OS 光标位置完全一致（0 误差） | 临时页面探针方块 + 截图定位 |
| 命中区域 | 椭圆 ∪ titlebar ∪ dev 面板；水平/垂直扫描边界与 manifest 椭圆一致（±30 px 网格分辨率） | `WindowFromPoint` + 顶层祖先窗口比对 |
| 透明区穿透 | 角色外点击由下层窗口接收（H-02/H-03） | 同上 |
| 穿透后恢复交互 | 穿透态再次进入命中区即恢复（H-04） | 50 次循环 0 失败 |
| 拖拽 | 拖动 120×100 px，角色位移 112×94 px（差值来自亮像素掩码噪声） | 截图质心比对 |
| 快速拖拽离开命中区与窗口 | 松手后正常回落；命中区随 body offset 精确跟随（预测 (695,451)，实测 INTERACTIVE） | 563 px / ~25 ms 拖拽 + 扫描 |
| 50 次交互/穿透切换 | 0 次失败；5 次最小化/恢复后窗口均可见 | 脚本循环 + `WM_SYSCOMMAND` |
| 透明区视觉 | 透明区采样点与关闭应用后的桌面截图逐像素一致，无黑底 | 截图差分 |

## 未完成 / 不能声称通过

- E-01/E-02 托盘退出的**实际点击**未执行：托盘图标在 Windows 11 默认收进溢出区，脚本无法定位（溢出面板不产生可枚举窗口）。需要人工点击。
- D-02/D-03（125%/150% 缩放）与多显示器坐标未测试，需手动改 Windows 显示设置。
- 发布构建（`pnpm tauri build` 产物）的完整矩阵：进行中。
- 10 分钟混合操作与 2 分钟 idle / 2 分钟拖动资源采样：未执行。

## 精确续接点

1. 用 release 产物跑完 V-01..V-04、H-01..H-05、§3.4 稳定性矩阵与资源基线。
2. 人工执行 E-01/E-02（托盘右键 → 退出，确认进程消失）并回填 ADR-001 §5。
3. 人工执行 D-02/D-03（改缩放后重复拖拽坐标检查）。
4. 回填 ADR-001 §5 并给出 gate 结论（PASS/FAIL）。

## 不要重复

- 不重新实现或重新调参 Prototype P physics。
- 不再回退 `TASK-WORKTREE-001`（已完成）；`spike/window-passthrough` 仅作存档，不合并。
- 不把 `WM_NCHITTEST`/`HTTRANSPARENT` 当作可用升级路线。
- 不重新推导光标坐标换算（已实测一致）。
- 不开始 idle、walking、stall、cut、particles、AI 或 installer。

## 运行状态

- `pnpm tauri dev` 服务已停止；`florkpet` 进程已结束。
- 发布产物路径：`src-tauri/target/release/florkpet.exe`（`bundle.active=false`，不产出安装包）。
- 验证脚本位于 `%TEMP%`：`florkpet-verify.ps1`（探测/截图/拖拽）、`florkpet-stability.ps1`（循环矩阵）、`florkpet-uia.ps1`（任务栏/托盘枚举）。它们不属于仓库内容。
