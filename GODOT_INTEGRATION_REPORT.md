# Flork Desktop Pet — Phase G0 接入与实机验收报告

> **项目阶段**：Flork Desktop Pet — Godot Migration Phase G0  
> **报告日期**：2026-11-12  
> **独立原型工程路径**：`C:\Users\ASUS\Desktop\Flork-Godot-Prototype`  
> **现有正式工程状态**：`c:\Users\ASUS\Desktop\flork` 全程**零改动**（Tauri / Rust / TypeScript 与原始 `pixel_assets/`、Gate B 序列帧均保持原状，未删除或修改）

---

## 一、阶段目标与总体结论

Phase G0 目标是在**完全隔离于现有 Tauri 正式工程**的前提下，安装官方稳定版 Godot 4.x，评估本地历史工程与开源 Godot 桌宠参考实现，建立可独立运行的 Windows 透明无边框置顶像素桌宠原型，接入已通过 Gate B 验收的 `stone_cutting` 40 帧逐帧动画，实现 `IDLE → STONE_CUTTING → STONE_SHOWCASE → IDLE` One-Shot 状态机、精确鼠标轮廓穿透与基础交互，并完成可复核的自动化及视觉验证。

**总体结论**：Phase G0 独立 Godot 原型已完成构建、两轮缺陷修复与闭环实机验证；无损像素呈现、40 帧非均匀时间轴严格播放、Windows 无边框置顶不抢焦点标志、像素轮廓穿透（零像素裁切）、中段移动不中断动画以及 `Window.MODE_MINIMIZED` 隐藏/恢复均已通过验证，当前进程无报错，可交付用户进行物理桌面实机终验（拖拽体感、托盘左/右键实机点击与多 DPI 观感）。

---

## 二、环境审计与关键技术决策

详见 [docs/ENVIRONMENT_AND_REFERENCE_AUDIT.md](docs/ENVIRONMENT_AND_REFERENCE_AUDIT.md)，核心决策摘要如下：

1. **引擎环境**：本地审计未发现可用历史 Godot 工程后，从官方 Release 下载 `Godot_v4.7.2-stable_win64.exe.zip`（`86,013,866 bytes`）并完成官方 `SHA512-SUMS.txt` 逐字节校验，安装至 `C:\Tools\Godot\`（实测版本 `4.7.2.stable.official.ed1daf0bf`）。
2. **开源参考复用策略**：
   - 参考 `ExtraNick/Chatty_desktop_pet`（MIT）与 `lizi-garden/VPet-Godot`（MIT）的透明置顶、不抢焦点与 `low_processor_mode=true` 配置；
   - 深度借鉴 `sumithmitsuhito-art/xsl-desktop-pet`（Apache-2.0）的 Windows 工程规避方案：`mouse_passthrough_polygon` 底层通过 Win32 `SetWindowRgn` 裁切窗口区域，必须对动作并集求凸包并外扩安全边距、移动后显式刷新轮廓、启用 `gui_embed_subwindows=false` 以防原生菜单被主窗裁切；
   - 评估并弃用 `phanstudio/Desktop-Pet`（该仓库为多视窗第 4 面墙平台跳跃架构，不适合贴边透明桌宠）。
3. **直出 40 帧 RGBA PNG（放弃 GIF）**：直接从 Gate B 资产库只读复制 48 个文件（含 `46` 张 PNG 及 `timeline.json`、`stone_cutting_sheet.json`），避免 GIF 索引色阶与半透明杂边问题；统一设置为 `compress/mode=0`（Lossless）、`mipmaps/generate=false` 与 `TEXTURE_FILTER_NEAREST`，`240×140` 整数 `2×` 映射为 `480×280` 逻辑窗口。
4. **渲染后端选型实测对比**：

| 渲染模式（`--clean-pet` 实测） | 窗口就绪耗时 | Working Set | Private Commit | `WindowFromPoint` 穿透网格 | 选型结论 |
|---|---:|---:|---:|---|---|
| **`gl_compatibility` (OpenGL 3.3)** | **0.51s** | **199.77 MB** | **171.39 MB** | `224 godot / 310 backdrop` | **采用**：启动最快、内存与显存开销显著最低，兼容老旧集显/核显 |
| `forward_plus + d3d12` | 0.61s | 314.68 MB | 314.53 MB | 一致（`WS_EX_NOREDIRECTIONBITMAP`） | 备选：每帧多占 ~143 MB 提交内存 |
| `forward_plus + vulkan` | 0.81s | 593.91 MB | 858.46 MB | 一致 | 淘汰：2D 小窗内存开销高达 ~858 MB |

---

## 三、已实现内容（代码与资产结构）

| 模块文件 | 核心职责 |
|---|---|
| `project.godot` | `480×280` 不可缩放无边框透明置顶窗口、`no_focus=true`、`gui_embed_subwindows=false`、`per_pixel_transparency/allowed=true`、`low_processor_mode=true`、Lossless/No-Mipmap 导入默认与 Nearest 过滤 |
| `scenes/main.tscn` | `Main` (`FlorkPetWindow`) 装配 `PetScene`、`InteractionController`、底部可收起调试控制栏 `HudPanel`（`▶ 切石头` / 状态帧号 / `穿透:开\|关` / `隐藏` / `收起`）与原生 `PopupMenu` |
| `scenes/pet_scene.tscn` | `FlorkAnimationController` 挂载 `2×` 整数缩放的 `AnimatedSprite2D` (`TEXTURE_FILTER_NEAREST`) |
| `scripts/animation_controller.gd` | 读取 `timeline.json` 构建与烘焙 `resources/animations/stone_cutting_frames.tres`，实现 `IDLE`（静态 F01）→ `STONE_CUTTING`（F01–F35 One-Shot）→ `STONE_SHOWCASE`（F36–F40 One-Shot）→ `IDLE` 状态机；含 `_switch_animation()` + `_suppress_frame_signal` 防切帧闪回保护 |
| `scripts/interaction_controller.gd` | 启动时对静态待机图及 40 帧并集图执行**行扫 Alpha 极值 Andrew 凸包 + 4px 外扩**；支持随状态及 HUD 显隐动态合并控制条区域；`_process()` 监听窗口位移自动刷新 `SetWindowRgn`；处理左键点击触发（播放中忽略重复点击）、连续拖拽（位移 > 5px，播放期间可拖且不中断动画）、右键菜单信号与调试热键 |
| `scripts/pet_window.gd` | 配置 Windows 透明无边框置顶标志、工作区右下默认基准定位与贴边钳位、系统托盘 `StatusIndicator`（左键显隐、右键完整菜单）、基于 `Window.MODE_MINIMIZED` / `Window.MODE_WINDOWED` 的无报错隐藏与完整标志恢复，以及 `--clean-pet`、`--auto-cut`、`--bake-frames`、`--dump-frames=<dir>` 命令行模式 |

---

## 四、已实际测试通过项与验证证据

所有最终回归均在 `pet_window.gd`、`animation_controller.gd`、`interaction_controller.gd` 完成末次修改后执行（工具运行目录与证据保存于任务 scratch `g0_evidence/`，代表性验证截图已归档至 `docs/screenshots/` 并通过 `.gdignore` 隔离导入）。

### 1. 资源无损导入与 SpriteFrames 烘焙
- `Godot_v4.7.2-stable_win64_console.exe --headless --import --quit` 退出码 `0`，**0 ERROR / 0 SCRIPT ERROR**。
- `assets/` 下全部 **46 个 `.png.import`** 自动校验：`compress/mode=0` 与 `mipmaps/generate=false` 100% 合规（`bad_imports = []`）。
- `--headless -- --bake-frames` 退出码 `0`，生成 [resources/animations/stone_cutting_frames.tres](resources/animations/stone_cutting_frames.tres)（`7,021 bytes`），**0 ERROR**。

### 2. 实机 Windows 窗口属性与鼠标轮廓穿透（Win32 `GetWindowRect` / `GetWindowLongPtrW` / `WindowFromPoint`）
- **窗口标志与尺寸**：实测主窗口 `Engine`（`Flork-Godot-Prototype (DEBUG)`）尺寸严格为 **`480×280`**，启动默认锚定于工作区右下 **`(1400, 728, 1880, 1008)`**；`WS_CAPTION = false`（无边框）、`WS_EX_TOPMOST = true`（始终置顶）、`WS_EX_NOACTIVATE = true`（默认不抢占焦点）。
- **无遮挡区域全网格 `WindowFromPoint` 穿透实测**（将 Flork 与底层测试窗口 `FLORK_TEST_BACKDROP` 移至避开系统角标 `UAC_InputIndicatorOverlayWnd` 的 `(1120, 560)` 处按 8×8 px 步长全采样 `2,100` 点）：
  - **默认带 HUD 模式**（`startup_sec = 0.566s`）：**`1,132` 点命中 `godot_hwnd`**（精准覆盖 Flork、长桌、招牌与底部 `HudPanel`）、**`968` 点穿透命中底层窗口 `backdrop_hwnd`**、**`0` 异常点 (`other_hits = 0`)**；左上/右上/中左/中右/左下/右下空白四角全部 100% 穿透。
  - **纯净桌宠 `--clean-pet` 模式**（`startup_sec = 0.489s`）：**`862` 点命中 `godot_hwnd`**（仅主体轮廓）、**`1,238` 点穿透命中 `backdrop_hwnd`**、**`0` 异常点 (`other_hits = 0`)**；原先底部控制条区域 (`(1210, 816)`) 也恢复 100% 穿透。
- **40 帧全像素防裁切数学校验**：读取 Godot 运行时导出的真实 `idle_polygon`（`14` 顶点）与 `action_union_polygon`（`17` 顶点），逐像素核对全部 `40` 帧 `F01..F40` 共 **`236,498` 个非透明前景像素**的 2× 缩放角点及 HUD 矩形四角：**`0` 个像素被 `SetWindowRgn` 裁切 (`clipped_pixels_all_40_frames = 0`)**。

| 默认带 HUD 穿透命中图（绿=拦截 / 蓝=穿透） | 纯净 `--clean-pet` 穿透命中图 | 真实透明底合成桌面效果 |
|---|---|---|
| ![默认穿透网格](docs/screenshots/backdrop_passthrough_grid_default_hud.png) | ![纯净穿透网格](docs/screenshots/backdrop_passthrough_grid_clean_pet.png) | ![透明合成效果](docs/screenshots/desktop_composite_hud.png) |

### 3. 40 帧状态机、严格非均匀时间轴与静止不循环（纯净 `--auto-cut` 实测）
> 注：`timeline.json` 中逐帧时长精确求和为 **`7,250 ms`**（`F01=500, F13=300, F21=400, F26=400, F38=800, F40=600`，其余 `34×125 = 4,250 ms`；`timeline.json` 头部说明字段原写估算值 `6,125 ms`，以逐帧数组为准）。
- 修复首轮 `AnimatedSprite2D.stop()` 残留信号跳帧缺陷后，纯净无 I/O `--auto-cut` 实测结果：
  - **严格 40 帧序列**：`frame_event_count = 40`，序列 **`[1, 2, ..., 40]` 严格递增，0 重复、0 漏帧、0 F01/F36 闪回**；
  - **关键非均匀时长保留**：`F01 = 499ms`（设定 500）、`F13 = 283ms`（设定 300）、`F21 = 383ms`（设定 400）、`F26 = 400ms`（设定 400）、`F38 = 700ms`（另一轮 818ms，设定 800）、`F40 = 566ms`（设定 600）；总耗时 **`7,134 ms`**（相对 7,250ms 误差 `-1.6%`）；
  - **One-Shot 停稳不循环**：触发 `sequence_completed` 后立即切回 `IDLE` 静态 F01 帧，随后持续静置观察 `2.0s` `post_complete_extra_frames = 0`，日志 **0 ERROR**。

### 4. Viewport RGBA 像素画质与关键帧视觉检视
- 通过 `--dump-frames` 采集实际 OpenGL Viewport RGBA 帧并目检 `F01 / F13 / F21 / F26 / F38 / F40`：
  - 四角 Alpha 均严格为 `0`（真透明无黑底、无灰边、无抗锯齿半透明毛边）；
  - `2×` Nearest Neighbor 像素棱角 100% 锐利；F13 砸桌、F21 单闭眼并斜向左上舔唇、F26 飞屑火星、F38 帝王绿四角星芒与 F40 温和微笑定格表现完整；HUD 文本（`⏳ 切割中` / `CUT | F21/40` / `SHOW | F38/40` 等）无溢出或截断。

![6关键帧实机 Viewport 透明棋盘格对比](docs/screenshots/keyframe_viewport_sheet.png)

### 5. 资源占用实测（真 GUI 主进程 `Godot_v4.7.2-stable_win64.exe`）
- **空闲待机（3.0s 采样）**：Working Set **`200.53 ~ 201.48 MB`**、Private **`173.70 ~ 175.30 MB`**、单核 CPU **`0.52%`**。
- **切石头播放中**：Working Set **`229.50 MB`**、Private **`193.49 MB`**、单核 CPU **`0.87%`**（40 帧常驻内存无明显增长）。

### 6. 交互逻辑与隐藏/恢复验证
- **Win32 实窗 `PostMessageW` 交互**：
  - 点击 Flork (`(240, 100)`) 成功触发 `IDLE → STONE_CUTTING`；
  - 动画进行期间再次点击 Flork (`(240, 100)`) 正确打印 `[FLORK_G0] trigger_ignored state=STONE_CUTTING`，未打断或重头播放；
  - 动画播放期间将窗口实窗移动至 `(1080, 520)`：动画连续跑完至 `sequence_completed`，且移动后 `WindowFromPoint` 同步对齐新窗口坐标（角落仍穿透 `backdrop`，主体仍拦截 `godot`）；
  - 右键点击 Flork (`(240, 120)`) 成功弹出原生独立 `PopupMenu` 窗口且无报错；
  - 调用 `set_pet_hidden(true/false)`（已从报错且无效的 `Window.visible = false` 修复为 `Window.MODE_MINIMIZED` / `MODE_WINDOWED`）：最小化期 Win32 `IsIconic(hwnd) == True`，恢复期保持 `(1400, 728)`、`WS_EX_TOPMOST`、`WS_CAPTION=false`、`WS_EX_NOACTIVATE` 且 **0 ERROR**。
- **HUD 控件与热键（因隔离桌面边界改由 `--headless` `Viewport.push_input` 实测）**：
  - `BtnPass` 切换 `穿透:开 ↔ 穿透:关`（`mode 0 ↔ 1`）；
  - `BtnCut` 点击触发切石头并自动置灰显示 `⏳ 切割中`；
  - `BtnHide` 将状态切至 `hidden=true, mode=1`；
  - `BtnCollapse` 收起控制条后刷新 17 点纯主体穿透区；
  - 热键 `T`、`P`、`F` 分别切换控制栏显隐、穿透调试开关与焦点模式，日志 **0 ERROR**。

---

## 五、尚未实现项（Phase G0 范围外与后续建议）

1. **未实现动态闲置/多动作循环**：目前 `IDLE` 固定使用 `F01` 静态场景帧（确保起手瞬间与桌面工作台 100% 零偏移对齐）；多动作（呼吸微动、看料手电、行走等）属后续 Phase 动作扩展范围。
2. **未接入正式游戏逻辑与音效**：无独立音效（切割电锯声/石开叮声）、无随机翡翠品质系统、无经济或对话 AI。
3. **仅含桌面工程运行配置，未导出独立单文件发布包 (`.exe`/PCK export template)**：当前通过安装至 `C:\Tools\Godot\` 的 Godot 4.7.2 直接运行；若需打包无引擎依赖的单文件分发版，需在后续阶段安装 Export Templates。
4. **未接入单实例互斥锁与跨重启记忆位置**：当前每次启动固定定位到主工作区右下基准位置。

---

## 六、存在的问题与环境边界客观说明

1. **隔离沙箱桌面与物理指针限制（最重要边界）**：
   - 本次自动化测试运行于隔离桌面 `WinSta0\exebox-...`，系统安全策略禁止在该桌面内调用 `GetCursorPos()` / `SetCursorPos()`（均返回 `ERROR_ACCESS_DENIED = 5`）。
   - **直接影响**：① 无法在本环境中用硬件光标执行“真实鼠标按住拖拽超过 5px 并拖动窗口”；② 无法触发依赖 `GetCursorPos()` 悬停校验的 Win32 `BaseButton` 实窗按钮点击（HUD 控制栏按钮实际由 `--headless` `push_input` 验证通过，实窗 `PostMessageW` 仅可直接验证 `_unhandled_input` 左键触发与右键菜单弹出）；③ Windows 系统托盘区物理图标的鼠标左/右键点击及任务栏最小化交互需用户在本机实机点验。
2. **OpenGL (`gl_compatibility`) 下 `PrintWindow` 与 DWM 显示差异**：
   - 本工程采用 `gl_compatibility` 以换取更低内存（~200 MB）与更好兼容性；在此模式下 Win32 GDI `PrintWindow(PW_RENDERFULLCONTENT)` 仅能抓取 `SetWindowRgn` 裁剪区域内的 GDI 笔刷底色（`RGB(77,77,77)`），无法直接导出 WGL OpenGL 帧缓冲，真实渲染像素均已改由 Godot `Viewport.get_texture().get_image()`（以及 `d3d12`/`vulkan` 对照 `PrintWindow` 抓图）交叉印证；实际物理 DWM 桌面的真透明观感待用户一眼终验。
3. **非均匀长停顿帧受低功耗帧步进轻微量化**：
   - 因 `run/low_processor_mode = true` 与 60Hz 显示帧对齐，`F38`（设定 `800 ms`）在两次纯净实测中分别测得 `700 ms` 与 `818 ms`，总时长 `7,134 ms` vs 理论 `7,250 ms`（约 `-1.6%`）；视觉节奏自然，如未来需要毫秒级刚性卡点可关闭 `low_processor_mode` 或改用独立状态计时器。
4. **Windows 系统角标与角落重叠提示**：
   - 默认定位 `(1400, 728, 1880, 1008)` 时，窗口右下透明边缘与 Windows 自带的 `50×50` `UAC_InputIndicatorOverlayWnd`（`(1822, 982, 1872, 1032)`）存在小面积几何重叠，但该角位于 Flork 轮廓之外（属于透明穿透区），实机使用可自由拖动或直接无视。

---

## 七、独立启动与人工终验操作指引

请直接在独立 Windows 桌面运行以下命令（与现有 Tauri `flork` 工程互不干扰）：

```powershell
# 1. 标准模式启动（带底部可收起测试控制栏）
C:\Tools\Godot\Godot_v4.7.2-stable_win64.exe --path C:\Users\ASUS\Desktop\Flork-Godot-Prototype

# 2. 纯净桌宠模式启动（无底部条，仅纯像素角色与右键/托盘操作）
C:\Tools\Godot\Godot_v4.7.2-stable_win64.exe --path C:\Users\ASUS\Desktop\Flork-Godot-Prototype -- --clean-pet

# 3. 自动触发一次完整 40 帧切石头并保留控制台日志
C:\Tools\Godot\Godot_v4.7.2-stable_win64_console.exe --path C:\Users\ASUS\Desktop\Flork-Godot-Prototype -- --auto-cut
```

### 建议人工快速核对清单（约 1 分钟）
1. 观察右下角出现 **480×280** 清晰无模糊、无黑边灰框的 2× Flork 摊位像素角色，周围空白区域能直接点击到桌面或下层编辑器。
2. 左键**单击** Flork：完整播放 40 帧切石头与帝王绿展示（约 7.2 秒），途中再点不会重置；播完稳停待机不循环。
3. 在待机**以及**切石头播放途中，**按住左键拖动** Flork 移动位置：拖动期间动作不断、松手后周围空白依旧穿透。
4. 依次点击测试栏 **`穿透:开/关`**、**`隐藏`**（验证托盘图标点击可完整恢复原位与置顶状态）及 **`收起`**，最后右键桌宠或托盘图标选择 **`退出`** 验证进程干净退出。
