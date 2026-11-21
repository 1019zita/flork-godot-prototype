# `stone_inspection` 鉴石资产与锚点规格

本文档描述 SI-03 最终冻结版的资产与锚点（生成器 `pose_layers.json` 的 `review_fix` 字段为 `SI-03`）。交付只复用既有静态资产和冻结角色母版，新生成内容是关键姿态合成图、独立层源图和审阅预览，不修改既有 PNG。SI-01 为每件道具建立了由像素实测的接触锚点模型；**SI-02 把被检对象从开窗原石切换为未加工原石 `raw_medium_block.png`**，检查目标从"开窗中心"改为像素分析得到的"表面细节观察区"，并新增生成期派生资产（旋转原石变体、透视空心镜、P09 预览气泡；SI-03 追加 happy 表情翡翠闪光的组合期剥离），全部保持硬 Alpha `{0,255}`，冻结源文件零修改。

## 现有资产

| 资产 | 路径 | 原生尺寸 | Alpha | 用途与限制 |
|---|---|---:|---|---|
| Flork idle master | `assets/characters/locked/flork_locked_idle.png` | 160×160 | `{0,255}` | P01/P10B 身体与表情基准 |
| Flork reach master | `assets/characters/locked/flork_locked_reach_arm.png` | 160×160 | `{0,255}` | 手臂人体工学参考，当前合成通过既有分层渲染器重绘前景臂 |
| Flork hold-gem master | `assets/characters/locked/flork_locked_hold_gem.png` | 160×160 | `{0,255}` | 双手托石姿态参考；其石板灰握持掌 (`148,163,184`) 是 SI-01 前景手掌的配色来源 |
| 手电筒 | `assets/props/prop_flashlight.png` | 28×14 | 含半透明像素 | 取出、手持、落桌。输出帧经过硬 Alpha 阈值化；发光端在右侧灯头 |
| 放大镜 | `assets/props/prop_magnifier.png` | 26×18 | 含半透明像素 | 取出、检查、归位。持握时使用生成器内的派生透视镜（玻璃掏空 + 放大贴图），源文件不变 |
| **未加工原石（SI-02 主石料）** | `assets/gems/rough_stones/raw_medium_block.png` | 36×32 | `{0,255}` | 全部 12 个关键姿态的被检对象；皮壳带裂纹与明暗带，画布与内容 bbox 与旧开窗石完全一致，SI-01 几何零回归 |
| 开窗原石 | `assets/gems/rough_stones/win_small_peek.png` | 36×32 | `{0,255}` | **SI-02 起不再用于本动作组**（属于切石后的语义）；仅出现在材料语义对比图中 |
| 原石转向变体 | 生成期 180° 旋转（NEAREST，保持硬 Alpha） | 49×43 | `{0,255}` | P06 真实朝向变化：轮廓与裂纹同时翻转，表达"查看另一面"，不是平移或重着色 |
| 木桌 | `assets/scene/scene_table_wood.png` | 128×72 | 含半透明像素 | 2×最近邻放置在 `(152,88)`；桌面后沿 `Y=124`（后沿 x 跨度 `184..375`） |
| 桌布 | `assets/scene/scene_table_cloth_runner.png` | 128×48 | 含半透明像素 | 2×最近邻放置在 `(152,88)` |
| 结果气泡 | `assets/dialogue_bubbles/bubble_checking.png`、`bubble_looks_good.png` 等 | — | `{0,255}` | 既有气泡池。P09 使用派生预览气泡（见下） |
| **P09 预览气泡（SI-02 派生）** | `assets/animations/stone_inspection_preview/bubble_preliminary_look.png` | 87×31 | `{0,255}` | "PROMISING?" + 琥珀钻石：框体/尾巴逐像素取自 `bubble_looks_good.png`（只复制），文字与图标改为琥珀色，表达"初步看好" |
| 高光特效 | `assets/effects/fx_green_sparkle.png` | 24×24 | `{0,255}` | **SI-02 起不再使用**（绿色火花=见肉暗示）；观察反馈改为生成器绘制的琥珀菱形观察点标记 |

## 接触锚点模型（全部由资产像素实测，见生成器 `measure_*` 函数）

| 道具 | 锚点 | 工作尺度坐标（本地） | 说明 |
|---|---|---|---|
| 手电筒 (2×) | `grip_anchor` | `(25.2, 16.8)` | 灯管中段质心；手掌必须压住该点 |
| 手电筒 (2×) | `beam_origin` | `(48.0, 15.0)` | 右侧灯头 3 列像素质心 = 真实发光端；光束必须从此发出 |
| 手电筒 (2×) | `hand_contact_region` | 管 `x8..42, y10..24` | 手掌-握柄像素交叠的判定区域 |
| 放大镜 (2×) | `lens_center` | `(31.7, 15.8)` | 玻璃亮像素质心；玻璃半径约 12px；持握派生镜像后为 `(19.3, 15.8)` |
| 放大镜 (2×) | `handle_grip_anchor` | `(5.8, 27.8)` | 手柄末端远侧三分之一质心；镜像后为 `(45.2, 27.8)`；P08 右腕吸附此点 |
| 原石 (1.35×) | `surface_detail_target` | `(29.3, 23.5)` | **表面细节观察区质心（SI-02）**：内部皮壳最暗 12% 分位像素簇（裂纹/阴影细节），轮廓内收 2px、剔除底部 5 行接地阴影；打灯、放大镜与 P06 对照位置共用此目标 |
| 原石 (1.35×) | `detail_zone` | `(10,12)-(41,31)` | 裂纹细节簇包围盒（77px） |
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
- 持握手电 wrist `(316,116)`，P03/P05 由 `place_rotated_aiming` 解算旋转角使发光端精确对准表面细节目标。

## 图层与 Alpha

生成脚本 `tools/animation/generate_stone_inspection_key_poses.py` 调用现有 `tools/build_stone_cutting_v3.py` 的只读 `render_character_layers()`，不修改该冻结生成器。自定义手臂在生成器内以 V3 同源图元重绘（同色、同 4px 肢宽、同肘关节解算），握持手改为石板灰掌 + 黑描边（来源为锁定 hold-gem 母版的托玉手掌，黑色线条手指在深色道具上不可读）。每个姿态保存 8 个透明层源图，合成前后均执行 `Alpha >= 128 → 255`、否则为 `0` 的硬阈值处理；旋转/镜像/掏空派生图同样保持 `{0,255}`。

层顺序固定为 `legs → body → rear_props → scene_table → table_props → held_props → arms_fg → fx`。`scene_table` 即桌体遮挡层：压在 `rear_props` 之上，保证桌后收纳的道具在 `Y≥124` 区域全部被桌体盖住。`held_props` 为空中搬运道具层（原 `stone_held` 泛化命名，旧层源文件原地保留）。

生成期派生资产（SI-02 引入、SI-03 冻结，全部生成期计算，不落冻结目录）：

- `stone_variant_rot180()`：基础原石 180° NEAREST 旋转（P06"查看另一面"）。
- `derive_hollow_magnifier()`：持握镜玻璃按颜色规则掏空（淡蓝/白玻璃 → alpha 0；锈色镜框与黄色框缘高光保留），玻璃下方贴 `magnified_surface_patch()` 的 2× NEAREST 原石表面放大贴图（按玻璃圆裁剪）。
- `derive_preliminary_bubble()`：P09 "PROMISING?" 预览气泡。
- `draw_inspection_marker()`：琥珀菱形观察点（替代绿色火花）。
- `_strip_jade_accent()`：SI-03 组合期剥离 `happy` 表情自带的翡翠闪光十字（冻结表情库 `build_flork_expression_atlas.py` 为切石展示设计的 `COLOR_JADE` 装饰）；冻结文件不修改，仅在鉴石语境的组合中移除，避免"见肉"暗示。

## 表情选择

- P01/P02/P07/P07B/P10/P10B 使用 `neutral_closed`。
- P03/P04/P05 使用 `focus_smile`，保持闭嘴微笑和冻结头部右缘。
- P06 使用 `skeptical`，表达转石查看另一面时的专业审视。
- P08 使用 `confused`，表达皮壳信息仍需确认。
- P09 使用 `happy` 表达"有兴趣、觉得有戏"，配 "PROMISING?" 派生气泡 = 初步看好；备选 `confused` 见 `stone_inspection_expression_options.png`。两者共用一个姿态编号，不扩展动作数量。

## 程序化检查边界

生成器内置 51 项像素级检查（手掌-握柄距离与像素交叠、双手承托交叠、石体悬空、光束起点 = 发光端切片质心、光束命中表面细节、镜片覆盖表面细节且远离脸部、镜片透视开放 + 放大贴图、被检石料零开窗绿色像素、桌后收纳遮挡零泄漏、手臂不穿桌沿、P06 真实朝向变化、P10B 与 P01 逐字节一致、全输出硬 Alpha、P05/P06/P09 全 FX 层无翡翠绿（手电光束调色板白名单除外）、P09 happy 表情的翡翠闪光按组合期剥离、整帧绿色仅允许出现在场景立牌区域）。检查不通过时生成器以非零码退出。程序化检查不能代替研究者视觉验收。

## 运行时边界

本轮没有创建 `assets/animations/stone_inspection/manifest.json`，因此 AnimationRegistry 不会扫描或播放这些原型。未来完整动作若接入，应继续使用 `one_shot`、非均匀 `duration_ms`、事件元数据和 `on_complete: "idle"`，并单独设计 `craft_workbench_return` 或等价收纳动作。
