# Flork 像素桌宠动画生产与接入流程指南（Phase G2）

本文档说明后续阶段（Phase G3+）的 Agent 如何以**零业务代码修改**方式向 `Flork-Godot-Prototype` 新增一套完整的逐帧像素风动作，使其自动出现在注册表、测试控制栏、右键/托盘菜单与像素穿透多边形中。

## 1. 整体流水线总览

```text
设定动作叙事与节拍 -> 逐帧绘制/导出 240x140 PNG -> 编写 manifest.json -> 启动或点击 ↻ 重载 -> 自动生效
```

核心组件分工：

- [`AnimationRegistry`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_registry.gd)：负责扫描 `assets/animations/*/manifest.json`、校验 schema 与图片尺寸、检查 `on_complete` 引用，并生成通用 `SpriteFrames`。
- [`FlorkAnimationController`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_controller.gd)：负责按配置执行 `loop` / `one_shot` / `hold` 播放模式、非均匀时长、优先级抢占、`play_sequence` 串联与 `[FLORK_EVT]` 帧事件派发。
- [`FlorkInteractionController`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/interaction_controller.gd)：在加载或热重载时自动为所有已注册动画计算行极值外凸包与穿透热区，并动态绑定可选快捷键。
- [`FlorkPetWindow`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/pet_window.gd)：基于 [`get_ui_animations()`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_controller.gd#L168-L169) 自动生成 HUD 测试按钮与右键/托盘菜单项。

## 2. 新增一个动画的标准 5 步工作流

### 第 1 步：确定画布、基准站位与空间连续性

1. 所有桌面场景级角色动画默认使用 `240x140` RGBA PNG 透明底，角色基线与赌石摊桌面严密对齐 `F01` 基准图（桌面边线 `y=61`，桌布与台面道具非交互部分静止 0 漂移）。
2. 禁止整张图通过透明插值拉伸/模糊缩放或整体平移冒充逐帧动作；须保留 Flork `#18181b` 黑轮廓、`#ffffff` 纯白躯体与 3/4 鼻尖前凸感。
3. 若本动作起始/收尾帧姿态与 `idle` 存在明显props/手部差异（例如切石末帧手捧翡翠、切石机仍在桌布上），须独立设计 `*_return` 过渡动画将其平稳收回至 `idle/frames/F001.png`，避免道具瞬移。

### 第 2 步：在目标文件夹放置帧资源

在 `assets/animations/<your_anim_id>/` 下创建 `frames/` 子目录（若完全复用另一动作已存在的 PNG，也可通过 `../<other_id>/frames/frame_XX.png` 相对路径引用而不复制文件）。

### 第 3 步：编写 `manifest.json`

参照 [ANIMATION_MANIFEST_SCHEMA.md](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/ANIMATION_MANIFEST_SCHEMA.md) 在 `assets/animations/<your_anim_id>/manifest.json` 中填写：

- 唯一的 `"id"`（建议小写蛇形命名，如 `"greet_customer"`）
- `"playback_mode"`：`loop` / `one_shot` / `hold`
- `"priority"` 与 `"interruptible"` 冲突抢占策略
- 若 `ui_visible: true` 且希望在测试栏出现按钮，配置简洁中文 `"display_name"` 与合适 `"order"`
- 每帧精准的 `"duration_ms"`（不得使用等距凑数，重点强调预备/发力/停顿节奏）与语义 `"events"`

### 第 4 步：运行时验证或离线检查

1. **离线导入与烘培检验（可选）**：
   ```powershell
   C:\Tools\Godot\Godot_v4.7.2-stable_win64_console.exe --path C:\Users\ASUS\Desktop\Flork-Godot-Prototype --headless --import --quit
   ```
2. **热重载实机试用**：无需修改任何 `.gd` / `.tscn`，直接点击桌宠左下角测试栏的 **`↻`（重载）** 按钮，或调用 `pet_scene.reload_animation_registry()`。注意：即使刚刚新增的 PNG 尚未生成 Godot `.import/.ctex` 缓存，[`AnimationRegistry._load_texture_safe`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_registry.gd#L287-L297) 也会自动回退使用 `Image.load_from_file` 即时加载！

### 第 5 步：动作质量视觉回归门禁

- 对比渲染输出与首帧静态桌布底图，确认无静止桌腿/招牌像素漂移。
- 在穿透模式下检查动作全帧边缘不触发 Win32 `SetWindowRgn` 像素裁切（全部不透明像素应被自动烘焙的凸包完全覆盖）。
- 为工作截图或说明图存放于 `docs/screenshots/`，并保持该目录下存在 `.gdignore` 避免污染 Godot 资产导入扫描。
