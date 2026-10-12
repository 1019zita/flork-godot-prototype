# ADR-001 — Windows 透明桌宠壳与技术 Gate

> 状态：**待验收**（Phase 1 实现前填写此模板；实现后填写结果）
>
> 创建日期：2026-10-03
>
> 结论日期：（待填写）

---

## 1. 背景与问题

FlorkPet 需要一个 Windows 透明无边框窗口作为桌宠壳。核心需求：

- 视觉透明、无标准边框和任务栏按钮、始终置顶。
- 角色区域可接收鼠标点击与拖拽；透明区域鼠标事件穿透到下层桌面或应用。
- 穿透切换必须稳定，不能产生黑底/黑屏、输入锁死或窗口僵死。
- 支持通过系统托盘退出；不依赖任务栏。

本 ADR 决定 **Tauri 2（首选）还是 Electron（回退）** 作为唯一正式壳。  
两者只能选一个；无论选哪个，统一使用 `WindowShell` 接口隔离业务代码。

---

## 2. 测试环境（固定，验收前不得修改）

| 项目 | 值 |
|---|---|
| OS | Windows 11 家庭版，Build 26300 |
| GPU | NVIDIA GeForce RTX 5060，驱动 32.0.15.9579 |
| 显示器分辨率 | 1920 × 1080 |
| 显示器 DPI/缩放 | 96 DPI（100% 缩放） |
| WebView2 Runtime | 154.0.4258.53 |
| Tauri CLI | 2.12.1 |
| Rust / Cargo | 1.99.0 |
| 附加显卡 | GameViewer Virtual Display Adapter（不参与主显示器测试） |

> **100% 是本机唯一缩放**。125% 和 150% 的测试需要手动调整 Windows 显示设置后执行，测试后还原。
>
> Win10 22H2 本机暂无环境，本 ADR 验收结论中将标为"未在 Win10 实测"。

---

## 3. 验收矩阵（实现前定义，不得事后改阈值）

### 3.1 视觉与置顶

| ID | 检查项 | 通过标准 | 失败判定 |
|---|---|---|---|
| V-01 | 窗口透明区无色块 | 透明区完全透明，可看到桌面/应用 | 任何非预期色块（包括半透明灰）|
| V-02 | 无标准边框 | 窗口无标题栏、最大化/最小化/关闭按钮 | 出现任何系统边框 |
| V-03 | 任务栏不显示 | Windows 任务栏中无 FlorkPet 按钮 | 出现任务栏按钮 |
| V-04 | 始终置顶 | 点击其他应用后 FlorkPet 仍在最顶层 | 被其他普通窗口遮挡 |

### 3.2 命中与穿透

| ID | 检查项 | 通过标准 | 失败判定 |
|---|---|---|---|
| H-01 | 角色区域可拖拽 | 在 ellipse hit region 内按下并移动能拖动角色 | 无法点击/无响应 |
| H-02 | 透明区穿透到桌面 | 在 hit region 外单击，下层桌面收到点击（图标选中等） | 透明区吸收点击，桌面无响应 |
| H-03 | 透明区穿透到应用 | 在 hit region 外单击，下层窗口（如记事本）收到焦点和输入 | 下层应用无响应 |
| H-04 | 穿透后可恢复交互 | 穿透过一次后，再次点击 hit region 内仍能拖拽 | 穿透后无法再抓取角色 |
| H-05 | 拖拽不丢捕获 | 快速拖拽时指针瞬间移出 hit region 也不丢失拖拽 | 拖拽中断，角色脱手 |

### 3.3 DPI 坐标

| ID | 检查项 | 通过标准 |
|---|---|---|
| D-01 | 100% 缩放拖拽坐标正确 | 角色跟随指针，无偏移 |
| D-02 | 125% 缩放拖拽坐标正确 | 同上（需手动改 Windows 显示设置后测试）|
| D-03 | 150% 缩放拖拽坐标正确 | 同上 |

> 如因没有测试条件而无法覆盖 125%/150%，结论中必须明确标注"未测试"，不视为通过。

### 3.4 稳定性矩阵（轻量，仅用于阻塞性技术选择）

执行脚本：手动按下列步骤重复操作，记录问题发生次数。

**交互/穿透切换循环（目标：≥50 次，0 次失败）：**

1. 点击 hit region 内，拖动角色 1–2 秒，松开。
2. 点击 hit region 外（透明区），确认穿透生效。
3. 重复步骤 1–2，共 50 次。
4. 期间最小化 FlorkPet 窗口再恢复至少 5 次。

| 失败类型 | 发生次数上限 | 实测次数 |
|---|---|---|
| 黑底/黑屏（角色或背景变黑）| 0 | （待填）|
| 输入锁死（无法再拖拽或穿透）| 0 | （待填）|
| 窗口僵死（不响应任何输入）| 0 | （待填）|
| 桌面黑屏（整个屏幕变黑）| 0 | （待填）|

**混合操作 10 分钟：**

自由使用桌宠（随意拖拽、切换到其他窗口再回来、快速拖拽、偶尔最小化），连续 10 分钟不中断。同样记录上表四类失败次数。

| 失败类型 | 发生次数上限 | 实测次数 |
|---|---|---|
| 黑底/黑屏 | 0 | （待填）|
| 输入锁死 | 0 | （待填）|
| 窗口僵死 | 0 | （待填）|
| 桌面黑屏 | 0 | （待填）|

### 3.5 退出入口

| ID | 检查项 | 通过标准 |
|---|---|---|
| E-01 | 可通过系统托盘退出 | 托盘图标右键 → 退出，进程完全结束 |
| E-02 | 退出后进程不残留 | 任务管理器中 FlorkPet 进程消失 |

### 3.6 资源基线（仅识别明显异常，不以绝对数字淘汰技术）

| 采样场景 | 采样时长 | 记录指标 |
|---|---|---|
| 2 分钟 idle（静止不动）| 2 min | 进程数、CPU 占用%、Private Working Set |
| 2 分钟持续拖动 | 2 min | 进程数、CPU 占用%、Private Working Set |

> 使用任务管理器或 `Get-Process FlorkPet | Select-Object CPU,WorkingSet` 每 30 秒记录一次。  
> 无绝对 pass/fail 阈值；明显异常（如 idle CPU 持续 >20% 或内存持续增长）要在结论中说明。

| 场景 | 进程数 | CPU% | Private WS |
|---|---|---|---|
| Idle 均值 | （待填）| （待填）| （待填）|
| 拖动均值 | （待填）| （待填）| （待填）|

---

## 4. 实现方案（Phase 1 要做的事）

### 4.1 穿透策略

> **修订记录 2026-10-12（实现前，§3 验收矩阵与阈值未改动）**：初稿方案用 renderer 的 `pointermove` 驱动 `setIgnoreCursorEvents`。该方案在 Windows 上不可能工作。

**为什么原方案不可能工作**：`setIgnoreCursorEvents(true)` 在 tao 0.37.1 中设置 `WS_EX_TRANSPARENT | WS_EX_LAYERED`（`tao/src/platform_impl/windows/window_state.rs:282-283`）。MSDN 对分层窗口命中测试的规定是：带 `WS_EX_TRANSPARENT` 时窗口形状被忽略，**鼠标事件全部传给下层窗口**。也就是说穿透态下窗口收不到任何鼠标消息，`pointermove` 不可能再把穿透切回来 → H-04 永久失败。Tauri #13070 维护者回复的可用方向也是"按需切换 ignore 模式"，而非依赖窗口自身的鼠标事件。

**为什么不用 ADR 初稿的 Win32 升级路线**：`WM_NCHITTEST` 返回 `HTTRANSPARENT` 只把命中测试传给**同一线程**的窗口（MSDN `WM_NCHITTEST` 返回值说明），无法让点击落到 Explorer 或其它进程的窗口，因此不满足 H-02/H-03。`SetWindowRgn` 跨进程可用，但会同时裁剪窗口绘制，且只能表达粗粒度区域，同样不满足"hit region 外单击即穿透"。

**采用的机制（DEC-008）**：

1. 窗口大小贴合角色活动范围（当前固定 760×700，Phase 1 不调整）。
2. Rust 后台线程轮询 `GetCursorPos` + `ScreenToClient`（间隔 8 ms），仅在客户端物理坐标变化时通过 `cursor-moved` 事件推送。这是穿透态下唯一可用的光标位置源。
3. 前端把物理坐标换算为 CSS 像素（除以 `devicePixelRatio`），据此判定命中：命中形状 = rig ellipse（`screenToRig` + `isBodyHit`，含 body offset）+ 窗口 UI 矩形（titlebar 拖拽区、关闭按钮；dev 模式额外包含调参面板）。
4. 命中 → `setIgnoreCursorEvents(false)`；未命中 → `setIgnoreCursorEvents(true)`。拖拽期间（`pointerdown` → `pointerup`/`pointercancel`）强制不穿透，保证 H-05 不丢捕获。
5. 启动初始状态为穿透，避免前端未就绪时整窗吞掉桌面点击。

**防抖与滞回**（降低 `WS_EX_LAYERED` 切换频率，针对 #15947 的合成竞态）：

- 进入可交互按命中形状外扩 4 px 判定；离开可交互按外扩 10 px 判定。
- 一次切换后 30 ms 内的再次切换先挂起，状态稳定后再应用。
- 仅在状态实际变化时才发起 IPC。

**已知风险与回退**：`WS_EX_LAYERED` 切换在 Windows 10 上有黑底/桌面黑屏报告（Tauri #15947，tao 0.34.8 + BlurBehind hack）。本机为 Windows 11 Build 26300，V-01 与 §3.4 稳定性矩阵必须覆盖该风险。若 V-01 失败，排查方向是 tao 0.37.1 已支持的 `noRedirectionBitmap`（跳过 BlurBehind hack）；注意它与 `WS_EX_LAYERED` 的组合语义未经验证，属排查项而非既定修复。

### 4.2 需要新增的功能

| 功能 | 位置 | 说明 |
|---|---|---|
| 全局光标喂给前端 | `src-tauri/src/lib.rs` | `GetCursorPos` + `ScreenToClient` 轮询，`cursor-moved` 事件 |
| hit region 穿透切换 | renderer + Tauri | 命中判定驱动 `setIgnoreCursorEvents` |
| 系统托盘 | `src-tauri/src/lib.rs` | 右键菜单 → 退出 |
| ~~`move_window` 命令~~ | ~~`src-tauri/src/lib.rs`~~ | **移出 Phase 1**：窗口位置更新、屏幕工作区边界和 release 速度传递属于 [ROADMAP Phase 4](../ROADMAP.md)，Phase 1 窗口固定 760×700。titlebar 的 `data-tauri-drag-region` 已通过 `core:window:allow-start-dragging` 提供基本窗口移动，Phase 1 不做新命令 |

### 4.3 不在 Phase 1 做的事

- 不建设正式 rig/资产 pipeline（Phase 2）。
- 不引入 XState、行为状态机或动画（Phase 3）。
- 不实现 fling / 重力 / 落地（Phase 4）。
- 不做 Phase 11 的 500 次长时压力测试。
- 不在没有实机的情况下声称 Win10 支持。

---

## 5. Gate 结论（待填写）

> 以下在完成实现和验收测试后填写。

### 5.1 Tauri 2 结论

- **build commit**：（待填）
- **测试日期**：（待填）
- **V-01 ~ V-04**：（待填）
- **H-01 ~ H-05**：（待填）
- **D-01 ~ D-03**：（待填）
- **50 次切换矩阵**：（待填）
- **10 分钟混合矩阵**：（待填）
- **E-01 ~ E-02**：（待填）
- **资源基线**：（待填）
- **已知限制**：（待填）
- **Gate 结论**：`PASS` / `FAIL`

### 5.2 Electron Spike 结论（仅在 Tauri FAIL 时执行）

- **执行原因**：（待填，必须是 Tauri FAIL 的具体证据）
- **build commit**：（待填）
- **测试日期**：（待填）
- **同上矩阵结果**：（待填）
- **Gate 结论**：`PASS` / `FAIL`

### 5.3 最终决定

| 选择 | 理由 |
|---|---|
| （Tauri 2 / Electron）| （待填）|

> 选定之后，`WindowShell` 接口不再需要兼容两种实现；未选中的 adapter 删除。
> 不选"两者都保留"。

---

## 6. 参考

- [ROADMAP.md — Phase 1](../ROADMAP.md)
- [ARCHITECTURE.md — §7 窗口和点击穿透方案](../ARCHITECTURE.md)
- [Tauri issue #13070：透明区域 hitbox + ignore cursor 方案](https://github.com/tauri-apps/tauri/issues/13070)
- [Tauri issue #15947：Windows 透明/穿透黑底报告](https://github.com/tauri-apps/tauri/issues/15947)
- [Electron BrowserWindow `setIgnoreMouseEvents`](https://www.electronjs.org/docs/latest/api/browser-window#winsetignoremouseeventsignore-options)
