# Flork 正式主体形象冻结说明（Phase A1.5 Character Lock）

> **定稿声明**：本规范正式冻结通过老板验收的 **`C-SVG 160×160` 严格重绘版**（内部代号 `version_C_strict_svg_160`）为 Flork 唯一正式主体形象。自本文件生效起，后续所有新增表情、持物、待机、动作序列均须严格基于本规范与 [`flork_character_lock_sheet.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/previews/flork_character_lock_sheet.png) 制作，**不得随意篡改头身比例、唇檐造型、体壁直度、线条粗细或回退旧版规格**。
>
> 注：对先前试验阶段与需求模版中出现过的“更厚实圆团感”描述之统一说明——老板在最终拍板时明确对比了`早期形变 C 试验版（圆鼓肚子/长嘴突出）`与`严格依 flork.svg 几何 + C 版 3px 粗线的重绘版`，并正式确认**后者的视觉表现与比例尺寸为唯一通过形象**。本冻结标准以老板最终验收通过的 **`C-SVG` 重绘版**为准，避免未来重新滑向已否决的“肥蛋肚/鸭嘴形变”。

---

## 一、标准画布尺寸与角色占位（Canvas & Bounds）

- **标准原始画布**：`160 × 160 px`（RGBA 透明底，硬 Alpha 仅允许 `0` 与 `255`）。
- **核心实体占格与基准坐标**：
  - 坐标映射参数（源自 [`generate_c_strict_svg.py`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/scripts/generate_c_strict_svg.py#L242-L246)）：`SVG_SCALE = 1.15`，`SVG_OX = 80.0 - 69.0 * 1.15 ≈ 0.65`，`SVG_FOOT_Y = 142.0`，`SVG_OY = SVG_FOOT_Y - 119.23 * SVG_SCALE`。
  - **Idle 标准占格**：`107 × 122 px`，外包围盒 `bbox = (28, 23, 134, 144)`。
  - **脚底硬锚点**：所有正常站立与下蹲姿统一锁死在 **`foot_y = 144`**（`y_max = 144`），零垂直抖动。
  - **标准静止态黑线密度**：Idle 占比 `21.65%`（在全静态 7 姿中维持 `21.41% – 22.3%` 的稳定视觉量感）。

---

## 二、线条粗细规格（Stroke Weight Rules）

全部绘制必须保持 **严格零抗锯齿（No Anti-Aliasing）** 像素落点，主描边颜色统一为 **`#18181B` `(24, 24, 27, 255)`**：

| 结构部位 | 线宽规格 | 像素实现规则 |
| --- | --- | --- |
| **身体主外轮廓** | **`3px` 离散厚实描边** | 采用 `dilate4(mask) & ~erode8(mask)` 生成饱满均衡的连续 3px 外框 |
| **双臂主干 & 双腿** | **`3px` 圆笔笔刷** | `3×3` 去四角十字加粗核滑移落点，保持柔顺厚感而拐角不现方齿 |
| **中性平直口缝 (`neutral`)** | **`3px` 等高水平直条** | `"3bar_flat"` 严格等高 3 行横条，绝对齐整，严禁上下跳点锯齿 |
| **三指分叉小手** | **`2px` 精细笔刷** | `"2px"` `2×2` 块滑移绘制三根独立外张手指，确保指缝透气不糊成黑坨 |
| **闭眼 / 眯眼 / 弯笑眼弧** | **`2px` 弧线** | 与 3px 主外框形成克制主次层级，缩小后不断裂 |

---

## 三、头身比例与轮廓规律（Silhouette & Proportions）

严格对齐原始矢量 [`flork.svg`](file:///c:/Users/ASUS/Desktop/flork/老板本体/flork.svg) 中 `01_BODY`（`path6`）的 3/4 侧前方袜偶结构：

1. **视角朝向**：3/4 面向画面**右前方**。
2. **平缓拱顶与斜溜背弧**：头顶呈自然略扁圆拱（`y ≈ 23` 起顶），向左侧平滑斜溜过渡为直落背部（`segs_c` 5 段 Cubic Bezier 原比例提取）。
3. **直立微梯形体壁与平实底缘**：躯干右侧体壁自唇檐下方以几乎笔直的极微外扩角直落至髋部，底边呈**平直略微钝角微弧（平底盒袜感）**。
   - **禁止**：将身体画圆鼓成椭圆蛋球/不倒翁团子。
4. **外侧双长臂**：左右两臂固定画于躯干左右**外侧**自然斜垂或配合动作前伸，不贴死在胸腹内，臂末端必见清楚三指分叉（正握重物绕环时除外）。
5. **双足朝向与站姿**：两腿略微外八分开，但**左足与右足鞋尖均朝向画面右侧**（与 3/4 右前方视觉朝向一致）。

---

## 四、嘴部前凸特征规范（Muzzle / Lip Step）

1. **紧凑前额唇檐台阶**：
   - 在右眼高度稍下方形成清晰但**紧凑小巧的向前台阶**：对应原 SVG `(100.78, 37.69) -> (94.90, 37.43)` 的水平内收。
   - 该台阶体现 Flork 标志性歪头嘟唇剪影，**禁止夸张外拉成鸭嘴、鸟喙或食蚁兽长鼻**。
2. **超长水平口缝**：
   - 嘴缝自唇檐内缘（约 `sx=98.80`）向左平直延展至脸部左半（`sx=56.94`），形成标志性的修长死鱼眼横嘴。

---

## 五、五官尺寸、位置与表情边界（Facial Features & Expressions）

1. **双眼基准**：
   - **尺寸**：**`5 × 5 px` 去四角圆润大豆眼**（有效 21 像素，纯黑 `#18181B`）。
   - **位置**：高位、偏右、宽间距，对齐原 SVG 左眼 `(69.24, 31.55)`、右眼 `(91.56, 31.40)`。
2. **合法表情状态边界**（均已在 [`characters/locked/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/characters/locked) 归档基准图）：
   - `idle`：双眼 `open` + `3bar_flat` 平直嘴。
   - `smile`：双眼 `happy_arc`（向上弯拱 2px 笑弧） + 下弯上扬微笑嘴。
   - `blink_half`：2px 横向半闭眼睑。
   - `blink_closed`：向下微弯 2px 闭眼弧。
   - `focus_lick`（重点专注表情）：左眼 `wink_left_squint`（挤眯闭合）、右眼保持 `open` 盯住目标；微抿嘴并从**左边嘴角向斜左上方舔舌**（粉肉色 `#FB7185` / 舌尖高光压暗 `#E11D48` + `#18181B` 外框），且**舌尖与左侧面轮廓框之间必须保留白色脸颊安全间隙**，不可粘死在左边框上。

---

## 六、像素配色与边缘规则（Palette & Edge Discipline）

| 用途 | Hex | RGBA | 使用规则 |
| --- | --- | --- | --- |
| **主轮廓 / 五官 / 肢体** | `#18181B` | `(24, 24, 27, 255)` | 唯一线条色，严禁混用浅灰过渡边 |
| **角色本体纯白** | `#FFFFFF` | `(255, 255, 255, 255)` | 主体大面纯白填充，保持干净高对比 |
| **极克制底缘承重灰** | `#E5EAF1` | `(229, 234, 241, 255)` | 仅允许底边 `<= 2px` 极细承重过渡，**禁止全身加灰脏暗面或噪点抖动** |
| **认真舔唇舌体（高/暗）** | `#FB7185` / `#E11D48` | `(251, 113, 133, 255)` / `(225, 29, 72, 255)` | 仅用于 `tongue_lick` 表情 |

**透明度约束**：全部精灵图透明像素 `alpha == 0`，不透明像素 `alpha == 255`，绝不允许产生半透明糊边。

---

## 七、标准动作与持物边界约束（Pose & Action Limits）

已导出验证的 7 个标准定稿基准图位于 [`pixel_assets/characters/locked/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/characters/locked)：

| 文件名 | 占格 (`occ`) |包围盒 (`bbox`) | 脚底 (`foot_y`) | 黑线占比 | 动作边界说明 |
| --- | --- | --- | --- | --- | --- |
| [`flork_locked_idle.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/characters/locked/flork_locked_idle.png) | `107×122` | `(28, 23, 134, 144)` | `144` | `21.65%` | 标准静止待机母版 |
| [`flork_locked_smile.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/characters/locked/flork_locked_smile.png) | `107×122` | `(28, 23, 134, 144)` | `144` | `21.81%` | 不破坏体态的纯表情切换 |
| [`flork_locked_blink_half.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/characters/locked/flork_locked_blink_half.png) | `107×122` | `(28, 23, 134, 144)` | `144` | `21.41%` | 眨眼中间过渡帧基准 |
| [`flork_locked_blink_closed.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/characters/locked/flork_locked_blink_closed.png) | `107×122` | `(28, 23, 134, 144)` | `144` | `21.48%` | 闭眼瞬间关键帧 |
| [`flork_locked_focus_lick.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/characters/locked/flork_locked_focus_lick.png) | `107×122` | `(28, 23, 134, 144)` | `144` | `21.85%` | 切石前专注神态母版（轻微前倾 `lean_top_x=1.2`） |
| [`flork_locked_reach_arm.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/characters/locked/flork_locked_reach_arm.png) | `137×122` | `(20, 23, 156, 144)` | `144` | `21.93%` | 右臂前探取石（左臂后平举衡定，三指清晰张开） |
| [`flork_locked_hold_gem.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/characters/locked/flork_locked_hold_gem.png) | `95×120` | `(45, 25, 139, 144)` | `144` | `22.30%` | 浅蹲抱持切开翡翠展示（`crouch_y=2.5`，双臂绕环托举不穿模） |

**连续性与不穿模硬规定**：
1. 任何头部微倾（`lean_top_x`）、呼吸（`breath_y`）或浅蹲（`crouch_y`）均以髋线（`sy=92.8`）与头顶（`sy=16.8`）之间做柔和位移插值，双足与地面接触像素锁在 **`y=144`**。
2. 抱持或拿起桌面原石/玉石时，双臂绕弧位于宝石前后层关系正确、手端收口清楚、宝石必须先于前手/绕臂绘制，不得被躯干白色填充层裁切或穿模。

---

## 八、严禁出现的视觉退化（Forbidden Deviations）

对照展示详见 [`flork_character_lock_sheet.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/previews/flork_character_lock_sheet.png) 第三栏，以下现象**一票否决**：

1. **禁止回退旧版 `96×96` + `1px` 细线体系**：缩放至桌面尺寸后极易出现断线、轮廓虚弱、头身方瘪与丢手指。
2. **禁止滑向“早期形变 C 版”的肥蛋肚与长鸭嘴**：严禁鼓肚、拉尖唇吻、或丢失躯干外侧独立双臂。
3. **禁止抗锯齿灰边与 AI 高清平滑**：任何灰阶半透明像素一律视为污染。
4. **禁止单帧直接缩放/旋转整张旧 PNG 充数**：动作变化必须重算轮廓与肢体弧线并维持 `3px` 等宽黑框；桌面 `0.557x`（~`68px` 实体高）最近邻缩比实测下，全轮廓须保持 **`3` 个完整闭合连通域**（主体一体+左右两眼），零断点。
