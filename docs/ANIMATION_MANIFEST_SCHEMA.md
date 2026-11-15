# Flork 动画描述文件规范（`manifest.json` Schema v1.0）

本文档定义 `Flork-Godot-Prototype` 通用动画注册系统的声明式配置规范。后续 Agent 或美术协作者新增动画时，只需按照本规范提供逐帧 PNG 与 `manifest.json`，Godot 运行时与 [`AnimationRegistry`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_registry.gd) 即可自动识别、校验并注册到状态机、碰撞穿透多边形与测试栏。

## 1. 标准目录结构

```text
assets/animations/
├── idle/
│   ├── manifest.json
│   └── frames/
│       ├── F001.png
│       └── ...
├── stone_cutting/
│   ├── manifest.json
│   ├── timeline.json          # 保留兼容 Phase G0 原始制作清单
│   └── frames/
│       └── frame_01.png .. frame_40.png
├── stone_showcase/
│   └── manifest.json          # 通过 ../stone_cutting/frames/ 复用原画帧（零冗余拷贝）
└── stone_cutting_return/
    ├── manifest.json
    └── frames/
        └── F001.png .. F006.png
```

## 2. 顶层字段定义

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :---: | :--- | :--- |
| `schema_version` | `string` | 推荐 | `"1.0"` | 描述文件结构版本号 |
| `id` | `string` | **是** | — | 全局唯一动画标识（如 `"idle"`、`stone_cutting`）。重复 `id` 将被 [`AnimationRegistry`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_registry.gd) 报错拒绝 |
| `display_name` | `string` | 推荐 | 同 `id` | 测试控制栏按钮与右键/托盘菜单显示名称（简体中文短词，建议 2~4 字） |
| `description` | `string` | 否 | `""` | 人类可读的动作说明 |
| `playback_mode` | `string` | **是** | — | 播放模式，严格限定 `"loop"` \| `"one_shot"` \| `"hold"` |
| `base_fps` | `number` | 否 | `8` | 基准帧率，必须 `> 0`。用于换算 Godot `SpriteFrames` 相对帧时长倍数 |
| `priority` | `integer` | 否 | `0` | 优先级。当当前动画不可中断时，仅 `new_priority > current_priority`（或 `force=true`）允许抢占 |
| `interruptible` | `boolean` | 否 | `"loop"` 为 `true`，其余按配置 | 播放过程中是否允许低/同优先级动作触发切换 |
| `on_complete` | `string` | 否 | `""` | 仅对 `one_shot` 生效：播完后自动串联的下一动画 `id`（留空则回退 `"idle"`）；若填写了不存在的 `id` 会触发注册错误 |
| `canvas_size` | `int[2]` | 推荐 | `[240, 140]` | 单帧 PNG 物理像素尺寸 `[width, height]`；若与 PNG 实测宽高不符将报错拒绝 |
| `logical_size` | `int[2]` | 否 | `[480, 280]` | 桌面窗口目标显示像素尺寸；控制器自动按 `logical_size / canvas_size` 设置最近邻整倍缩放 |
| `anchor` | `string` | 否 | `"bottom_center"` | 角色锚点参考语义（保留用于后续舞台坐标延伸） |
| `trigger` | `object` | 否 | 见下表 | UI 与快捷触发元信息 |
| `frames` | `array` | **是** | — | 帧序列定义，必须为非空数组 |

### 2.1 `trigger` 子字段

| 字段 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `type` | `string` | `"manual"` | 语义分类，如 `"default"`、`"click_or_hotkey"`、`"chain"`、`"manual"` |
| `hotkey` | `string` | `""` | 可选快捷键名称（如 `"Space"`、`"G"`，经 `OS.get_keycode_string` 匹配；避开系统键 `P/T/H/F/R/Escape`） |
| `ui_visible` | `boolean` | 按模式推断 | 是否自动生成到测试 HUD 动作栏与右键/托盘菜单（纯内部串联子段设为 `false`） |
| `order` | `integer` | `100` | HUD 与菜单排序权重（升序排列，`id` 次序兜底） |

## 3. 帧条目与动作事件格式（`frames[]`）

| 字段 | 类型 | 必填 | 说明 |
| :--- | :--- | :---: | :--- |
| `file` | `string` | **是** | 相对于本 `manifest.json` 所在目录的 PNG 路径；支持 `../stone_cutting/frames/frame_36.png`，禁止越出 `assets/` 根目录 |
| `duration_ms` | `number` | **是** | 该帧停留毫秒数，必须 `> 0`；用于保留停顿节奏与打击感，不得退化为均匀时间间隔 |
| `phase` | `string` | 否 | 可选阶段标识（如 `"P6_REVEAL_HOLD"`） |
| `events` | `array` | 否 | 本帧进入时派发的语义事件，兼容纯字符串 `"blink_closed"` 与对象 `{"type": "blink_closed", "note": "..."}` |

### 3.1 `playback_mode` 三种语义对比

- `loop`：循环播放，直至被更高或同级允许触发的动作打断（典型代表：`idle`）。
- `one_shot`：播放至末帧结束；若 `play_sequence` 队列不为空则进入队列下一项，否则跳转到 `on_complete`（为空则返回 `"idle"`）。
- `hold`：播至最后一帧后自动暂停定格在该帧并停止前进（不自动回 `"idle"`），需等待 `return_to_idle()`、`stop_animation()` 或更高优先级/强制触发退出（适合举牌展示、交互等待等动作）。

## 4. 新动作扩展参考模板（仅示例，未创建资产）

### 示例 A：`greet_customer`（揽客挥手，`one_shot`）

```json
{
  "schema_version": "1.0",
  "id": "greet_customer",
  "display_name": "揽客",
  "description": "Flork 面向前侧客人热情招手招呼",
  "playback_mode": "one_shot",
  "base_fps": 8,
  "priority": 5,
  "interruptible": true,
  "on_complete": "idle",
  "canvas_size": [240, 140],
  "logical_size": [480, 280],
  "anchor": "bottom_center",
  "trigger": {
    "type": "manual",
    "hotkey": "G",
    "ui_visible": true,
    "order": 20
  },
  "frames": [
    { "file": "frames/F001.png", "duration_ms": 140, "events": ["wave_raise"] },
    { "file": "frames/F002.png", "duration_ms": 180, "events": ["wave_peak"] },
    { "file": "frames/F003.png", "duration_ms": 160, "events": ["wave_lower"] }
  ]
}
```

### 示例 B：`jade_polishing`（盘玉打磨，`loop` / `hold` 组合思路）

```json
{
  "schema_version": "1.0",
  "id": "jade_polishing",
  "display_name": "打磨",
  "description": "Flork 在绒布上仔细擦拭打磨翡翠挂件",
  "playback_mode": "hold",
  "base_fps": 8,
  "priority": 8,
  "interruptible": true,
  "on_complete": "",
  "canvas_size": [240, 140],
  "logical_size": [480, 280],
  "anchor": "bottom_center",
  "trigger": {
    "type": "manual",
    "hotkey": "J",
    "ui_visible": true,
    "order": 30
  },
  "frames": [
    { "file": "frames/F001.png", "duration_ms": 200, "events": ["polish_grab"] },
    { "file": "frames/F002.png", "duration_ms": 220, "events": ["polish_rub_1"] },
    { "file": "frames/F003.png", "duration_ms": 400, "events": ["polish_inspect_hold"] }
  ]
}
```

## 5. 注册表自动校验规则

[`AnimationRegistry`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_registry.gd) 执行目录扫描时保证以下失败快检（Fail-Fast）：

1. 缺失 `id`、`playback_mode` 非法或 `frames` 为空 → 记录错误并拒收该动画。
2. 存在重复 `id` → 保留先扫描到的有效动画，报错拒收重复项。
3. 任一帧 `duration_ms <= 0` 或无法读取对应 PNG / 尺寸与 `canvas_size` 不一致 → 记录精准文件路径/帧号错误并拒收。
4. 跨动画 `on_complete` 指向不存在的动画 `id` → 在交叉校验阶段报错并标记异常，确保运行期不会卡死在未知状态。
