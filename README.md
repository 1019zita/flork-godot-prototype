# Flork-Godot-Prototype

Flork 像素桌宠独立 **Godot 4.7.2-stable (GDScript)** Windows 桌面宠物主工程。

本工程为 Flork 桌宠的**唯一正式开发主线**与动画研发平台，已完成数据驱动动画注册系统、像素级鼠标穿透、透明无边框置顶窗口、非均匀帧时长控制与完整动作链路流转。

---

## 核心规格与角色规范

- **正式角色规格：** **C-strict 160×160 规格，3px 纯黑离散硬描边（#18181B），白色体态填充（#FFFFFF / #E5EAF1），2px 三指手**。
  - *注：早期 Phase A0 实验过程曾讨论过 144px 备选方案，最终已由用户明确裁定采用 C-strict 160px 重绘方案作为唯一正式冻结规范，历史 144px 结论不再有效。*
- **动画版本状态：**
  - **`idle`**：10 帧循环无缝待机，**正式稳定版本**。
  - **`stone_cutting_v2` 系列**：32 帧 Base + 5 组展示分支（各 7 帧）+ 7 帧 Return，**已验收的稳定参考版本**。
  - **`stone_cutting_v3` 系列**：56 帧 Base + 10 组展示分支（各 12 帧）+ 12 帧 Return，**标记为 WIP / Pending Visual Audit**（当前存在图层遮挡与姿态瑕疵，保留原始帧用于专项视觉重构）。
- **视觉审计指引：** 详见 [`docs/V3_VISUAL_AUDIT_START_HERE.md`](docs/V3_VISUAL_AUDIT_START_HERE.md)。

---

## 启动与运行方式

使用本地安装的 Godot 4.7.2-stable 运行：

```powershell
# 1. 默认模式（含底部动态可收起测试控制栏）
C:\Tools\Godot\Godot_v4.7.2-stable_win64.exe --path .

# 2. 纯净桌宠模式（隐藏底部测试栏，仅保留纯像素场景与右键/托盘菜单）
C:\Tools\Godot\Godot_v4.7.2-stable_win64.exe --path . -- --clean-pet

# 3. 启动后自动触发一次完整动作链演示（切石 → 展示 → 归位 → Idle）
C:\Tools\Godot\Godot_v4.7.2-stable_win64_console.exe --path . -- --auto-cut

# 4. 依赖全部 manifest.json 重新烘焙 SpriteFrames (.tres) 资源
C:\Tools\Godot\Godot_v4.7.2-stable_win64_console.exe --path . --headless -- --bake-frames
```

---

## 交互说明

| 操作方式 | 行为 |
|---|---|
| **左键单击** Flork / 工作台 | 触发主切石动作链路，播放期间防重复触发 |
| **左键按住拖动**（位移 > 5px） | 在桌面自由拖拽窗口位置；动作播放中可随时拖动，穿透轮廓实时动态同步 |
| **右键单击** 角色 / 工作台 | 呼出原生上下文菜单（切换动作、切换穿透模式、隐藏到托盘、重置位置等） |
| **系统托盘图标** | 位于任务栏右下角托盘区，支持单击呼出菜单与恢复显示 |

---

## 动画与资产生成工具链 (`tools/`)

本工程内含完整的逐帧动画自动化生产工具，源码位于 `tools/` 目录：
- Python 环境要求：Python 3.10+，依赖见 `tools/requirements.txt`（`Pillow`, `numpy`, `scipy`）。
- **已知依赖备忘：** 当前 V2/V3 生成脚本内部仍保留有 Windows 绝对路径（`ROOT = Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")`）与系统字体（`C:\Windows\Fonts\msyh.ttc`）依赖。本阶段严格保留现状，后续建仓后按相对路径规范重构，**请勿盲目重跑生成脚本以覆盖现有动画帧**。
