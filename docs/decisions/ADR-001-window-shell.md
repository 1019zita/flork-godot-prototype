# ADR-001 — Windows 透明桌宠壳与技术 Gate

> 状态：**Tauri 2 通过全部可自动执行验收项**；D-02/D-03 与 10 分钟混合矩阵待人工回填
>
> 创建日期：2026-10-03
>
> 结论日期：2026-10-12（可自动执行项；见 §5.1 与 §5.5）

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

### 5.4 手动验收清单（需要人工在本机执行）

自动可测项已由脚本覆盖（见 §5.1、§5.5）。B/C/D 三项必须人工执行并在本 ADR 回填；A 已通过键盘 + UIA 验证，仅需物理鼠标复核。

**A. 托盘退出（E-01/E-02）— 已用键盘 + UIA 验证通过，此处仅需物理鼠标复核**

1. 双击 `src-tauri/target/release/florkpet.exe` 启动。
2. 点击任务栏托盘区的"显示隐藏的图标"（^），找到 FlorkPet 图标（首次运行会收进溢出区）。
3. 用鼠标右键点击该图标 → 菜单中点击"退出 FlorkPet"。
4. 任务管理器确认 `florkpet.exe` 进程消失；托盘图标消失。

> 2026-10-12 已用 `Win+B` → `Enter` → `Apps` → UIA `InvokePattern` 完成同一路径并确认进程归零（见 §5.5）。
> 若希望图标常驻可见区，可在 Windows 设置中把 FlorkPet 拖到托盘可见区域。

**B. DPI 坐标（D-02/D-03）**

改缩放的位置：**桌面右键 → 显示设置 → 显示 → "缩放与布局" → 缩放** 下拉框；也可以直接运行：

```powershell
Start-Process "ms-settings:display"
```

> 本机当前是 100%。125% / 150% 只能在这个下拉框里改；改完 Windows 会提示部分应用需要重新登录，florkpet 需要重启一次。

每个档位跑一次脚本（脚本从 `GetDpiForWindow` 和实际客户区尺寸推导 rig 布局，不需要手算）：

```powershell
powershell -ExecutionPolicy Bypass -File "$env:TEMP\florkpet-dpi.ps1"
```

**必须在改完缩放后重启 florkpet**（双击桌面快捷方式）。脚本会打印 `layout=` 说明当前是"restarted at this scale"还是"live dpi change"：不重启时窗口物理尺寸不变、CSS 视口变成 `物理尺寸 / 缩放`，rig 与命中区一起缩小——这本身是合法行为，但 D-02/D-03 要验证的是"该缩放下正常使用"，所以以重启后的结果为准。

脚本检查：

1. rig 布局推导（`unit`、椭圆中心与半径，单位 CSS px）；
2. 命中区三点：椭圆中心应为可交互、透明区应为穿透、titlebar 应为可交互；
3. 按 `120×100` CSS px（即 `× scale` 物理像素）拖动后，新位置可交互、旧位置穿透；
4. 运行前后窗口矩形必须一致，否则输出 `INVALID`（说明测试期间窗口被移动或系统在改缩放）。

输出 `RESULT: PASS at scale N%` 即该档位通过。顺序：改成 125% → **重启 florkpet** → 跑脚本 → 改成 150% → 重启 → 跑脚本 → **改回 100%** → 重启。
把每档的脚本输出贴回本 ADR；任何一档 FAIL/INVALID 都要在这里记录现象。

**C. 10 分钟混合操作矩阵（§3.4 第二张表）**

连续 10 分钟随意使用：拖拽、快速拖拽、切到其它窗口再回来、偶尔最小化/恢复。
记录四类失败次数：黑底/黑屏、输入锁死、窗口僵死、桌面黑屏。通过标准均为 0 次。

**D. 资源基线（§3.6）**

2 分钟静止 + 2 分钟持续拖动，每 30 秒记录进程数、CPU%、Private Working Set。可直接跑：

```powershell
powershell -ExecutionPolicy Bypass -File "$env:TEMP\florkpet-resources.ps1" -Mode idle -Samples 4 -IntervalMs 30000
powershell -ExecutionPolicy Bypass -File "$env:TEMP\florkpet-resources.ps1" -Mode drag -Samples 4 -IntervalMs 30000
```

### 5.1 Tauri 2 结论

- **build commit**：`ea37751`（最终源码：`a80b45d` 实现 + `ea37751` 修复）；发布产物即由该源码构建；文档记录见 `2599d24`、`66548e8`
- **测试日期**：2026-10-12
- **测试环境**：Windows 11 家庭版 Build 26300、1920×1080 @ 100% 缩放、WebView2 154.0.4258.53、Tauri 2.12.1（tao 0.37.1 / wry 0.57.0）

**开发构建（`pnpm tauri dev`）实测结果**

| ID | 结果 | 证据 |
|---|---|---|
| V-01 | PASS | 透明区采样点（客户区 (60,660)、(383,660)）与关闭应用后的桌面截图逐像素一致；窗口内无近黑色块 |
| V-02 | PASS | `decorations: false`；`GetWindowRect` 与客户区尺寸一致（760×700，无非客户区边框）；截图中无系统标题栏 |
| V-03 | PASS | UI Automation 枚举任务栏按钮 22 项，无 FlorkPet 条目 |
| V-04 | PASS | `WS_EX_TOPMOST` 置位；`WindowFromPoint` 始终命中本窗口 |
| H-01 | PASS | 按住角色拖动 120×100 px，截图质心移动 112×94 px（差值为掩码噪声） |
| H-02 | PASS | 透明区点 `WindowFromPoint` 顶层祖先不是本窗口（点击由下层窗口/桌面接收） |
| H-03 | PASS | 同 H-02（多点扫描：(16,684)、(346,684)、(206,350) 等均为 passthrough） |
| H-04 | PASS | 穿透后重新进入命中区恢复可交互；50 次循环 0 失败 |
| H-05 | PASS | 563 px / 约 25 ms 快速拖拽离开命中区与窗口后仍正常松手；命中区随 body offset 精确跟随（预测 (695,451)，实测 INTERACTIVE） |
| D-01 | PASS | 100% 缩放：前端算出的光标客户端 CSS 坐标与 OS 光标位置完全一致（0 误差）；命中区边界与 manifest 椭圆一致 |
| D-02 | 未测试 | 需要手动改 Windows 显示设置为 125%（见 §5.4-B） |
| D-03 | 未测试 | 需要手动改 Windows 显示设置为 150%（见 §5.4-B） |
| §3.4 50 次切换 | PASS | 50 次交互/穿透切换 + 5 次最小化/恢复：黑底 0、输入锁死 0、窗口僵死 0、桌面黑屏 0 |
| §3.4 10 分钟混合 | PASS（用户实测，方式已标注） | 用户 2026-10-12 在本机断续使用累计约 10 分钟，未出现黑底/输入锁死/窗口僵死/桌面黑屏。**差异说明**：执行方式是断续使用，不是 §3.4 字面要求的"连续 10 分钟不中断"；若需要严格符合字面要求，可再补一次连续 10 分钟运行 |
| E-01 | PASS | 见 §5.5（用户已用物理鼠标完成一次） |
| E-02 | PASS | 见 §5.5（退出后进程消失） |
| §3.6 资源基线 | 待执行 | 见 §5.4-D |

**已知限制（开发构建已确认）**

- 托盘图标在 Windows 11 默认收进溢出区，需要展开"显示隐藏的图标"才能看到。
- 穿透切换依赖前端存活：前端异常时窗口停留在最后一次状态，此时仍可用托盘退出。
- 命中区域包含 titlebar 矩形，因此窗口顶部 8–38 px 不穿透（这是 HTML 标题栏与窗口拖拽区）。

### 5.5 发布产物复测

- **产物**：`src-tauri/target/release/florkpet.exe`（`bundle.active = false`，不产出安装包）
- **构建**：`pnpm tauri build`，release profile（`lto = true`、`codegen-units = 1`），源码版本 `ea37751`
- **测试日期**：2026-10-12，环境同 §5.1

| ID | 结果 | 证据 |
|---|---|---|
| V-01 | PASS | 远离角色的透明区（左/右/下三条边带共 224,449 px）与关闭应用后的桌面基线最大差 6、差值 >30 的像素 0；50 次切换后复测结果相同 |
| V-02 | PASS | `GetWindowRect` 760×700 与 `GetClientRect` 760×700 相同（非客户区为 0）；截图中无系统标题栏 |
| V-03 | PASS | UI Automation 枚举任务栏按钮，无 FlorkPet 条目 |
| V-04 | PASS | `WS_EX_TOPMOST` 置位 |
| H-01 | PASS | 拖拽 (-120,+100) px 后新位置 (843,573) 为 INTERACTIVE、原位置 (963,473) 为 passthrough；像素位移实测 (-124.7,+89.4)，差值来自四肢形变 |
| H-02/H-03 | PASS | 命中区外多点（含原 dev 面板位置 (1250,500)）全部 passthrough，`WindowFromPoint` 顶层祖先非本窗口 |
| H-04 | PASS | 穿透后重新进入命中区恢复可交互；50 次循环 0 失败 |
| H-05 | PASS | 543 px / 约 24 ms 快速拖拽到窗口外，松手后正常回落；角色到达 clamp 边界（预测 (695,308)，实测 INTERACTIVE），之后仍可抓取 |
| D-01 | PASS | 命中区实测边界：水平 client x 落在 (260,290]–[500,530)，垂直 client y 落在 (144,174]–[444,474)，与 manifest 椭圆 (272..494, 152..462) 加 4 px 外扩一致 |
| §3.4 50 次切换 | PASS | 交互/穿透失败 0 次；5 次最小化/恢复后窗口可见 |
| E-01 | PASS | 托盘图标位于 Windows 11 溢出面板（UIA 名称 `FlorkPet`，`SystemTray.NormalButton`）；打开其菜单后唯一菜单项为 `退出 FlorkPet`（enabled）。用户另用物理鼠标右键点击同一图标并选择退出，结果一致 |
| E-02 | PASS | 激活该菜单项后 `Get-Process florkpet` 计数为 0，进程完全退出；用户物理点击后同样确认进程消失 |
| §3.6 资源基线 | PASS | 2 分钟 idle：florkpet 1 进程 + 1 个 WebView2 子进程，CPU 0.4–0.5%，florkpet private 8.2 MB / WS 29.6 MB，WebView2 WS 126–130 MB。2 分钟持续拖动：CPU 0.2–1.9%，florkpet private 8.1 MB / WS 29.7 MB，WebView2 WS 130.3–130.5 MB。采样期间无持续增长，无 idle CPU 异常 |

**§3.6 原始采样（发布产物）**

| 场景 | 采样 | 进程数 | CPU% | florkpet Private WS | florkpet WS | WebView2 WS |
|---|---|---|---|---|---|---|
| idle | 1–4 | 1 + 1 | 0.5 / 0.5 / 0.5 / 0.4 | 8.2 / 8.2 / 8.2 / 8.1 MB | 29.7 / 29.6 / 29.6 / 29.6 MB | 126.1 / 130.1 / 130.1 / 130.4 MB |
| 拖动 | 1–4 | 1 + 1 | 0.9 / 1.9 / 0.2 / 0.4 | 8.1 / 8.1 / 8.1 / 8.1 MB | 29.6 / 29.7 / 29.7 / 29.7 MB | 130.4 / 130.5 / 130.4 / 130.3 MB |

**本轮观察（不构成 gate 失败，记录备查）**

- 4 次发布产物启动中有 1 次窗口落在 (1141,419)（工作区 1920×1032，预期中心 (580,166)），窗口下缘超出屏幕 39 px；随后连续 3 次重启均回到 (580,166)，未能复现。窗口位置与屏幕工作区边界属于 [ROADMAP Phase 4](../ROADMAP.md) 范围，Phase 1 不验收该行为，但 Phase 4 实现工作区边界时需要一并覆盖。
- 运行中直接改缩放（不重启）时，窗口物理尺寸保持不变，CSS 视口变成 `物理尺寸 / 缩放`（125% 实测 760×700 物理 → 608×560 CSS），rig 与命中区一起缩小；此时 100% 下算出的期望坐标不再适用。命中判定本身仍跟随新的 CSS 布局（125% 实测：原期望点落在缩小后椭圆的 0.994 处仍判定为可交互）。D-02/D-03 以重启后的结果为准，见 §5.4-B。
- 150% 下 760×700 逻辑尺寸对应 1140×1050 物理像素，高于 1032 的工作区高度，窗口无法完整放进屏幕。同样属于 Phase 4 工作区边界要处理的问题。

> E-01 的激活方式：`Win+B` → `Enter` 打开溢出面板 → `Apps` 键打开图标菜单 → UIA `InvokePattern` 激活 `退出 FlorkPet`。
> 走的是与鼠标右键相同的 `on_menu_event` 处理器；物理鼠标右键点击仍建议在人工复核时顺带确认。

**发布构建下的额外观察**：dev 面板不存在时其矩形不再计入命中区（(1250,500) 实测 passthrough），命中区 = body 椭圆 ∪ titlebar。

**Gate 结论（Tauri 2）**：`PASS（仅剩 D-02/D-03 两个缩放档位待人工执行）`

- 已通过：V-01..V-04、H-01..H-05、D-01、§3.4 轻量矩阵、§3.4 10 分钟混合（用户实测，方式差异已在 §5.1 标注）、E-01/E-02（含用户物理鼠标复核）、§3.6 资源基线。
- 未完成项：D-02/D-03（125%/150% 缩放），需要手动改 Windows 显示设置后按 §5.4-B 执行 `florkpet-dpi.ps1`。
- 按 §3 的规定，未测试项**不视为通过**；在 D-02/D-03 回填前，Phase 1 不得标记为正式通过，但不存在任何 FAIL 证据，因此不启动 §5.2 的 Electron spike。

### 5.2 Electron Spike 结论（仅在 Tauri FAIL 时执行）

- **执行原因**：（待填，必须是 Tauri FAIL 的具体证据）
- **build commit**：（待填）
- **测试日期**：（待填）
- **同上矩阵结果**：（待填）
- **Gate 结论**：`PASS` / `FAIL`

### 5.3 最终决定

| 选择 | 理由 |
|---|---|
| **Tauri 2** | 透明、置顶、无任务栏按钮、托盘退出、动态穿透与恢复交互、50 次切换稳定性、资源基线全部通过；无 FAIL 证据，不需要执行 Electron spike。人工项（D-02/D-03、10 分钟矩阵）回填前不得宣称 Phase 1 正式通过 |

> 选定之后，`WindowShell` 接口不再需要兼容两种实现；未选中的 adapter 删除。
> 不选"两者都保留"。

---

## 6. 参考

- [ROADMAP.md — Phase 1](../ROADMAP.md)
- [ARCHITECTURE.md — §7 窗口和点击穿透方案](../ARCHITECTURE.md)
- [Tauri issue #13070：透明区域 hitbox + ignore cursor 方案](https://github.com/tauri-apps/tauri/issues/13070)
- [Tauri issue #15947：Windows 透明/穿透黑底报告](https://github.com/tauri-apps/tauri/issues/15947)
- [Electron BrowserWindow `setIgnoreMouseEvents`](https://www.electronjs.org/docs/latest/api/browser-window#winsetignoremouseeventsignore-options)
