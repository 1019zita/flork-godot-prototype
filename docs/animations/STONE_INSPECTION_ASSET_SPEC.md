# `stone_inspection` 鉴石资产与锚点规格

本轮只复用既有静态资产和冻结角色母版。新生成内容是关键姿态合成图、独立层源图和审阅预览，不修改既有 PNG。SI-01 返修轮为每件道具建立了由像素实测的接触锚点模型，并新增两种生成期派生朝向（旋转原石变体、镜像持握放大镜），源文件不变。

## 现有资产

| 资产 | 路径 | 原生尺寸 | Alpha | 用途与限制 |
|---|---|---:|---|---|
| Flork idle master | `assets/characters/locked/flork_locked_idle.png` | 160×160 | `{0,255}` | P01/P10B 身体与表情基准 |
| Flork reach master | `assets/characters/locked/flork_locked_reach_arm.png` | 160×160 | `{0,255}` | 手臂人体工学参考，当前合成通过既有分层渲染器重绘前景臂 |
| Flork hold-gem master | `assets/characters/locked/flork_locked_hold_gem.png` | 160×160 | `{0,255}` | 双手托石姿态参考；其石板灰握持掌 (`148,163,184`) 是 SI-01 前景手掌的配色来源 |
| 手电筒 | `assets/props/prop_flashlight.png` | 28×14 | 含半透明像素 | 取出、手持、落桌。输出帧经过硬 Alpha 阈值化；发光端在右侧灯头 |
| 放大镜 | `assets/props/prop_magnifier.png` | 26×18 | 含半透明像素 | 取出、检查、归位。持握时使用水平镜像派生（手柄朝右下），源文件不变 |
| 开窗原石 | `assets/gems/rough_stones/win_small_peek.png` | 36×32 | `{0,255}` | P01、P03、P04、P05、P07、P07B、P08、P09、P10 的被检目标 |
| 原石转向变体 | 生成期 180° 旋转（NEAREST，保持硬 Alpha） | 49×43 | `{0,255}` | P06 真实朝向变化：轮廓与开窗纹理同时翻转，不是平移或重着色 |
| 木桌 | `assets/scene/scene_table_wood.png` | 128×72 | 含半透明像素 | 2×最近邻放置在 `(152,88)`；桌面后沿 `Y=124`（后沿 x 跨度 `184..375`） |
| 桌布 | `assets/scene/scene_table_cloth_runner.png` | 128×48 | 含半透明像素 | 2×最近邻放置在 `(152,88)` |
| 结果气泡 | `assets/dialogue_bubbles/bubble_checking.png`、`bubble_looks_good.png` | 85×29、87×31 | `{0,255}` | 当前 P09 主候选使用 `bubble_looks_good` |
| 高光特效 | `assets/effects/fx_green_sparkle.png` | 24×24 | `{0,255}` | P05/P06 的开窗高光（对准开窗质心）、P09 的结果高光 |

## 接触锚点模型（全部由资产像素实测，见生成器 `measure_*` 函数）

| 道具 | 锚点 | 工作尺度坐标（本地） | 说明 |
|---|---|---|---|
| 手电筒 (2×) | `grip_anchor` | `(25.2, 16.8)` | 灯管中段质心；手掌必须压住该点 |
| 手电筒 (2×) | `beam_origin` | `(48.0, 15.0)` | 右侧灯头 3 列像素质心 = 真实发光端；光束必须从此发出 |
| 手电筒 (2×) | `hand_contact_region` | 管 `x8..42, y10..24` | 手掌-握柄像素交叠的判定区域 |
| 放大镜 (2×) | `lens_center` | `(31.7, 15.8)` | 玻璃亮像素质心；玻璃半径约 12px |
| 放大镜 (2×) | `handle_grip_anchor` | `(5.8, 27.8)` | 手柄末端远侧三分之一质心；镜像后为 `(45.2, 27.8)` |
| 原石 (1.35×) | `window_center` | `(25.4, 22.0)` | 开窗绿色像素质心；180° 变体为 `(22.6, 20.0)` |
| 原石 (1.35×) | `com` | `(24.2, 23.0)` | 不透明像素质心 |
| 原石 (1.35×) | 支承区 | 左 `(5,21)-(23,45)`、右 `(26,21)-(44,45)` | 双手必须落在石体下侧两翼并与石像素交叠 |

## 场景锚点

关键姿态使用与现有 V3 分层生成器一致的实际坐标：

- 画布 `480×280`，逻辑尺寸 `480×280`，`anchor=bottom_center`。
- 桌景左上角 `(152,88)`，桌面有效区域约为 `Y=124..152`，桌后遮挡线 `Y=124`。
- Flork 中轴 `FLORK_BASE_X=258`，既有 V3 渲染器使用 `FLORK_FEET_Y=212`、角色缩放 `1.42`；肩关节 `L=(216,96)`、`R=(303,96)`。
- 原石桌面静置锚点 `(218,110)`（P01/P03/P07/P07B/P08/P10 共用）；双手托举位置 `(216,90)`。
- 手电桌面位置 `(300,124)`；桌后收纳取物位 `(240,106)`（P02）、释放位 `(240,112)`（P10）。
- 放大镜桌后取物位 `(306,92)`（P07B）、释放位 `(306,95)`（P10），均为镜像派生朝向。
- 持握手电 wrist `(316,116)`，P03/P05 由 `place_rotated_aiming` 解算旋转角使发光端精确对准开窗。

## 图层与 Alpha

生成脚本 `tools/animation/generate_stone_inspection_key_poses.py` 调用现有 `tools/build_stone_cutting_v3.py` 的只读 `render_character_layers()`，不修改该冻结生成器。自定义手臂在生成器内以 V3 同源图元重绘（同色、同 4px 肢宽、同肘关节解算），握持手改为石板灰掌 + 黑描边（来源为锁定 hold-gem 母版的托玉手掌，黑色线条手指在深色原石上不可读）。每个姿态保存 8 个透明层源图，合成前后均执行 `Alpha >= 128 → 255`、否则为 `0` 的硬阈值处理；旋转/镜像派生图同样保持 `{0,255}`。

层顺序固定为 `legs → body → rear_props → scene_table → table_props → held_props → arms_fg → fx`。`scene_table` 即桌体遮挡层：压在 `rear_props` 之上，保证桌后收纳的道具在 `Y≥124` 区域全部被桌体盖住。`held_props` 为空中搬运层（原 `stone_held` 泛化命名，旧层源文件原地保留）。

## 表情选择

- P01/P02/P07/P07B/P10/P10B 使用 `neutral_closed`。
- P03/P04/P05 使用 `focus_smile`，保持闭嘴微笑和冻结头部右缘。
- P06 使用 `skeptical`，表达转石时的专业审视。
- P08 使用 `confused`，表达开窗信息仍需确认。
- P09 主候选使用 `happy`，备选 `confused` 见 `stone_inspection_expression_options.png`。两者共用一个姿态编号，不扩展动作数量。

## 程序化检查边界

生成器内置 45 项像素级检查（手掌-握柄距离与像素交叠、双手承托交叠、石体悬空、光束起点 = 发光端切片质心、光束命中开窗、镜片对准开窗且远离脸部、桌后收纳遮挡零泄漏、手臂不穿桌沿、P06 真实朝向变化、P01/P09/P10B 基线逐字节一致、全输出硬 Alpha）。检查不通过时生成器以非零码退出。程序化检查不能代替研究者视觉验收。

## 运行时边界

本轮没有创建 `assets/animations/stone_inspection/manifest.json`，因此 AnimationRegistry 不会扫描或播放这些原型。未来完整动作若接入，应继续使用 `one_shot`、非均匀 `duration_ms`、事件元数据和 `on_complete: "idle"`，并单独设计 `craft_workbench_return` 或等价收纳动作。
