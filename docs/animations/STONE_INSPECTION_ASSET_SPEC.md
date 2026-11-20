# `stone_inspection` 鉴石资产与锚点规格

本轮只复用既有静态资产和冻结角色母版。新生成内容是关键姿态合成图、独立层源图和审阅预览，不修改既有 PNG。

## 现有资产

| 资产 | 路径 | 原生尺寸 | Alpha | 用途与限制 |
|---|---|---:|---|---|
| Flork idle master | `assets/characters/locked/flork_locked_idle.png` | 160×160 | `{0,255}` | P01/P10 身体与表情基准 |
| Flork reach master | `assets/characters/locked/flork_locked_reach_arm.png` | 160×160 | `{0,255}` | 手臂人体工学参考，当前合成通过既有分层渲染器重绘前景臂 |
| Flork hold-gem master | `assets/characters/locked/flork_locked_hold_gem.png` | 160×160 | `{0,255}` | 双手托石姿态参考 |
| 手电筒 | `assets/props/prop_flashlight.png` | 28×14 | 含半透明像素 | 取出、手持、落桌。输出帧经过硬 Alpha 阈值化 |
| 放大镜 | `assets/props/prop_magnifier.png` | 26×18 | 含半透明像素 | 取出、检查、归位。输出帧经过硬 Alpha 阈值化 |
| 开窗原石 | `assets/gems/rough_stones/win_small_peek.png` | 36×32 | `{0,255}` | P01、P04、P05、P07、P08、P09、P10 的被检目标 |
| 原石转向变体 | 姿态层内程序化变体 | 约 49×43 | `{0,255}` | P06 将开窗高光移到左上，表达转腕观察，不改写源 PNG |
| 木桌 | `assets/scene/scene_table_wood.png` | 128×72 | 含半透明像素 | 2×最近邻放置在 `(152,88)` |
| 桌布 | `assets/scene/scene_table_cloth_runner.png` | 128×48 | 含半透明像素 | 2×最近邻放置在 `(152,88)` |
| 结果气泡 | `assets/dialogue_bubbles/bubble_checking.png`、`bubble_looks_good.png` | 85×29、87×31 | `{0,255}` | 当前 P09 主候选使用 `bubble_looks_good` |
| 高光特效 | `assets/effects/fx_green_sparkle.png` | 24×24 | `{0,255}` | P05/P06/P09 的开窗或结果高光 |

## 场景锚点

关键姿态使用与现有 V3 分层生成器一致的实际坐标：

- 画布 `480×280`，逻辑尺寸 `480×280`，`anchor=bottom_center`。
- 桌景左上角 `(152,88)`，桌面有效区域约为 `Y=124..152`。
- Flork 中轴 `FLORK_BASE_X=258`，既有 V3 渲染器使用 `FLORK_FEET_Y=212`、角色缩放 `1.42`。
- 原石桌面锚点 `(218,110)`，抬起位置约 `(215,91..94)`。
- 手电桌面位置 `(300,124)`，手持位置 `(282,94)`，取物接触点 `(300,128)`。
- 放大镜桌面位置 `(286,124)`，手持检查位置 `(240,89)`，取物接触点 `(263,124)`。
- P04/P05/P06 左手目标约 `(228,125..127)`，右手目标约 `(272,124..126)`。

## 图层与 Alpha

生成脚本 `tools/animation/generate_stone_inspection_key_poses.py` 调用现有 `tools/build_stone_cutting_v3.py` 的只读 `render_character_layers()`，不修改该冻结生成器。每个姿态保存 8 个透明层源图，合成前后均执行 `Alpha >= 128 → 255`、否则为 `0` 的硬阈值处理。

层顺序固定为 `legs → body → rear_props → scene_table → table_props → stone_held → arms_fg → fx`。这保证桌面遮挡手臂后段、手掌压在道具前方、光束和气泡处于最前层。

## 表情选择

- P01/P02/P07/P10 使用 `neutral_closed`。
- P03/P04/P05 使用 `focus_smile`，保持闭嘴微笑和冻结头部右缘。
- P06 使用 `skeptical`，表达转石时的专业审视。
- P08 使用 `confused`，表达开窗信息仍需确认。
- P09 主候选使用 `happy`，备选 `confused` 见 `stone_inspection_expression_options.png`。两者共用一个姿态编号，不扩展动作数量。

## 运行时边界

本轮没有创建 `assets/animations/stone_inspection/manifest.json`，因此 AnimationRegistry 不会扫描或播放这些原型。未来完整动作若接入，应继续使用 `one_shot`、非均匀 `duration_ms`、事件元数据和 `on_complete: "idle"`，并单独设计 `craft_workbench_return` 或等价收纳动作。
