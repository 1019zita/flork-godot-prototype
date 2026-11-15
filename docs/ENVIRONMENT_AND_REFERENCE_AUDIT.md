# Phase G0 环境审计与参考工程评估记录

> 审计日期：2026-11-11  
> 原型目录：`C:\Users\ASUS\Desktop\Flork-Godot-Prototype`  
> 原正式工程（只读，零改动）：`c:\Users\ASUS\Desktop\flork`

---

## 一、本地环境与历史工程审计（只读）

### 1. 历史工程搜索结果
对指定目录执行了只读搜索（检索 `project.godot` 与 Godot 相关目录）：

| 检查路径 | 存在情况 | `project.godot` 数量 | 结论 |
|---|---|---:|---|
| `D:\Projects\godot-desktop-pet-base` / `D:\Projects` | 目录不存在 | 0 | 无历史工程遗留 |
| `c:\Users\ASUS\Desktop\flork` | 存在（Tauri + TypeScript 正式工程） | 0 | 无 Godot 工程，含已通过 Gate B 的 `pixel_assets/` |
| `C:\Users\ASUS\Documents` | 存在 | 0 | 无 Godot 工程 |
| `C:\Users\ASUS\Downloads` | 存在 | 0 | 无 Godot 工程或安装包 |
| `C:\Users\ASUS\Desktop` | 存在 | 0（建库前） | 建库前不存在 `Flork-Godot-Prototype` |
| `%APPDATA%\Godot\projects.cfg` | 不存在 | — | 本机从未运行或登记过 Godot 工程 |

### 2. Godot 引擎检查与官方安装
建库前对 `PATH`、`C:\Tools`、`C:\Godot`、`C:\Users\ASUS\AppData\Local\Programs\Godot` 均未检测到 Godot 可执行文件。  
按阶段策略执行**规则 D（新建独立干净原型工程 + 安装官方稳定版 Godot）**：

- 目标安装路径：`C:\Tools\Godot\`
- 安装版本：**Godot Engine 4.7.2-stable (Windows 64-bit Standard / GDScript)**
- 官方发布页：`https://github.com/godotengine/godot/releases/tag/4.7.2-stable`
- 下载校验：下载官方 `Godot_v4.7.2-stable_win64.exe.zip`（`86,013,866 bytes` / 约 `82.0 MiB`）与 `SHA512-SUMS.txt` 并执行 SHA-512 校验（`83decd58fdf67b9d657958...da2259993`，严格匹配），随后解压至 `C:\Tools\Godot\`，实测 `Godot_v4.7.2-stable_win64_console.exe --version` 输出 `4.7.2.stable.official.ed1daf0bf`。

---

## 二、开源 Godot 4 桌宠参考工程评估

围绕 **Windows 透明无边框置顶窗口 + 精确鼠标穿透 + 桌面拖曳 + GDScript 轻量结构** 方向，仅通过只读检查评估了以下 GitHub 开源仓库：

| 仓库 | License | Godot 版本 | 审计结论 | 借鉴点 / 弃用原因 |
|---|---|---|---|---|
| `ExtraNick/Chatty_desktop_pet` | MIT | Godot 4.3 (`gl_compatibility`) | **部分借鉴（配置基线）** | 参考 `borderless=true`、`always_on_top=true`、`transparent=true`、`no_focus=true` 与 `per_pixel_transparency/allowed=true` 配置；其原生逻辑为多边界弹跳游走物理，与 Flork 摊位单点交互需求不匹配，未整套复用。 |
| `lizi-garden/VPet-Godot` | MIT | Godot 4.x | **部分借鉴（性能基线）** | 参考 `low_processor_mode=true` 桌面挂机低占用思路；其余模块偏完整养成 UI 体系，对于 Phase G0 原型过重。 |
| `sumithmitsuhito-art/xsl-desktop-pet` | Apache-2.0 | Godot 4.6 (`gl_compatibility`) | **深度借鉴核心 Windows 工程避坑指南** | ① Windows 下 `mouse_passthrough_polygon` 底层调用 `SetWindowRgn` 会**裁切多边形外渲染像素**，必须对多帧 Alpha 并集做凸包并留安全外边距；② 窗口平移后轮廓不会自动跟随，**每次移动后必须显式刷新 `mouse_passthrough_polygon`**；③ 拖动窗口必须统一采用 `DisplayServer.mouse_get_position()` 与 `window.position = ...` 属性赋值；④ 设置 `gui_embed_subwindows=false`，使原生 `PopupMenu` 作为独立系统窗口渲染不被主窗裁切。未采用其 C# `.NET` 配置与特定二创素材。 |
| `phanstudio/Desktop-Pet` | MIT | Godot 4.3 | **评估后弃用** | 仓库实为“多视窗第 4 面墙跳跃 Demo”（含 `Better Terrain` 与多派生 `ViewWindow` 同步摄像机方案），架构服务于平台跳跃穿窗关卡，非贴边透明穿透桌面宠物框架，故弃用。 |

---

## 三、资产导入策略与不修改旧工程声明

1. 本原型完整独立位于 `C:\Users\ASUS\Desktop\Flork-Godot-Prototype`，**未改动** `c:\Users\ASUS\Desktop\flork` 下任意 Tauri、Rust、TS 代码或原始美术。
2. 直接接入 `pixel_assets/animations/stone_cutting/frames/frame_01.png` ~ `frame_40.png`（40 张 `240×140 RGBA` 透明底 PNG）及 `timeline.json`，**未采用 GIF 扣底**，保证零脏边与严格时间轴一致性。
3. 全局禁用贴图压缩与 Mipmap，锁定 `CanvasItem.TEXTURE_FILTER_NEAREST` 并以 `480×280`（整数 `2×`）作为逻辑窗口尺寸，确保像素边缘 100% 锐利。
