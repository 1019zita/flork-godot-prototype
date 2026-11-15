# Flork Mouth = Head Opening 几何重构与视觉交付报告 (V4)

> **任务定位**：定向纠正 Flork Mouth = Head Opening 几何，交付高保真嘴型视觉样例，不覆盖已有 V2/V3 资产与动画，不直接合并 main。  
> **分支**：`fix/flork-mouth-geometry-v4`（基于 `origin/main` commit `89e29a7` 创建）  
> **最高视觉标准**：[`references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png`](file:///C:/Users/ASUS/.gemini/antigravity/worktrees/flork/fix_flork_mouth_geometry/references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png)  
> **综合全景看板**：[`docs/screenshots/v4_mouth_preview/FLORK_MOUTH_V4_SHOWCASE.png`](file:///C:/Users/ASUS/.gemini/antigravity/worktrees/flork/fix_flork_mouth_geometry/docs/screenshots/v4_mouth_preview/FLORK_MOUTH_V4_SHOWCASE.png)  

---

## 一、根因剖析与原图差异记录 (Root Cause & Differential Analysis)

### 1. 既有实现（旧版 Atlas / V3）缺陷根因
- **3 点尖锐折线硬编码**：
  - `talking`: `[(117, 43), (104, 48), (113, 53)]`
  - `yelling`: `[(117, 40), (94, 47), (111, 56)]`
  - 仅用单条折线连接 3 个顶点，在内侧产生一个尖锐刺眼的锋利内角（V 形楔口）。
- **下颌解剖结构缺失**：下唇直接从最深顶点斜切回身体，没有下唇底面（Lower Lip Shelf），导致下巴萎缩收缩成“鸟喙/剪刀裂口”。
- **清理不彻底 (Clear Leak)**：`clear_head_mouth_area` 仅擦除到 `x=110`，而原图闭嘴口缝延伸至 `x=118`，导致旧黑线残留在嘴唇边缘。
- **舔舌浮空粘连**：`focus_lick` 直接在闭合或 V 口外部贴粉色多边形，破坏了“嘴是头部缺口”的物理通透本质。

### 2. 权威原图 vs 旧版 Atlas vs V4 重构差异对照

| 维度 | 权威原图 (`FLORK_MOUTH_EXPRESSION_LOGIC.png`) | 旧版 Atlas (`FLORK_EXPRESSION_ATLAS.png`) | V4 重构交付 (`tools/flork_mouth_v4.py`) |
|---|---|---|---|
| **嘴型本质** | 向右侧前方完全张开的 C/U 形深腔 | 单条折线构成的闭合三角形尖刺裂口 | 真正的向右 C/U 形深腔，内外部透明通透 |
| **上唇特征** | 短小自然前伸，上唇内壁微凹平滑切入 | 上唇檐被拉平成直尖角 | 自然前伸短唇檐 + 二阶贝塞尔微内凹切线 |
| **内嘴角转折** | 平滑流畅的圆润弧线 (C 弧 / Hairpin Curve) | 极尖锐的单点 V 形折点（无圆角） | 连续 C/U 形圆弧过渡 (`r = 3.2~6.5px`)，彻底消灭尖角 |
| **下颌运动 (Jaw Drop)** | 下颌显著向下沉，下唇水平向右前伸形成清晰下巴底面 | 下颌无下沉运动，下唇斜缩回体内 | 下唇由内嘴角向右平展走出一截清晰下颌线，下沉 6~12px |
| **下巴与身体连接** | 下巴最右侧钝角折下，垂直顺接身体右侧边缘 | 轮廓线直接在脖颈处断裂或形成裂缝 | 下巴外角折向下方垂直顺接 `(111, 63)`，与右臂 (y=60) 完美吻合 |
| **Focus Lick 舌头** | 舌根深入嘴腔内部，舌身自然向右上探出舔上唇 | 像外部贴了一块粉色橡皮膏 | 舌根在嘴腔深处 `(104, 49)`，向外向上伸舔 `(117, 42)`，带暗部与轮廓 |
| **Alpha 通透性** | 嘴腔内部与背景通透连通 | 内部挖空粗糙，与线条边缘偶有断层 | 统一数学镂空，硬 Alpha `{0, 255}`，零半透明模糊 |

---

## 二、几何重构数学模型与统一绘制入口 (`draw_head_opening`)

在 `tools/flork_mouth_v4.py` 中重构统一函数：
```python
def draw_head_opening(
    im: Image.Image,
    lip_top: Tuple[float, float],
    corner_inner: Tuple[float, float],
    corner_r: float,
    chin_tip: Tuple[float, float],
    neck_connect: Tuple[float, float] = (111.0, 63.0),
    lip_curve_drop: float = 0.5,
    jaw_curve_drop: float = 0.0,
    clear_eyes: bool = True
) -> Tuple[Image.Image, List[Tuple[int, int]]]
```

### 几何路径拆解
1. **上唇内切段**：从 `lip_top` 经二阶贝塞尔曲线平滑凹入连接至内嘴角上切点 `(cx, cy - r)`。
2. **内嘴角 C 弧**：以 `(cx, cy)` 为圆心，从 90° 顺畅旋转至 270°（朝左凸出），提供 `r = 3.2 ~ 6.5px` 的圆润内壁。
3. **下唇水平展出段**：从下切点 `(cx, cy + r)` 沿水平/轻微下凹弧向右前伸至下巴外角 `chin_tip`。
4. **下巴垂直颈部连接段**：从 `chin_tip` 垂直折向下顺接至身体右边缘基准点 `neck_connect = (111, 63)`，确保颈部绝对无断线。
5. **Alpha Mask 镂空**：在多边形内侧与右侧空间逐行清空为完全透明 `(0, 0, 0, 0)`。
6. **3px 连续纯黑硬描边**：沿点集绘制 `width=3, joint="curve"` 的纯黑 `#18181B` 硬轮廓。

---

## 三、方案 A / B / C 开口强度探索与视觉评测

为精准响应人工反馈，针对 `talking` 与 `yelling` 制作了三种不同开口强度方案：

| 方案编号 | Talking 规格 | Yelling 规格 | 视觉表现与风格评测 |
|---|---|---|---|
| **方案 A<br>(紧凑适中型 / Compact)** | • 外口垂直跨度: `14px`<br>• 内角顶点深度: `x = 102`<br>• 内角圆弧半径: `r = 3.2px`<br>• 下颌下沉: `4px` (沉至 y=52) | • 外口垂直跨度: `24px`<br>• 内角顶点深度: `x = 95`<br>• 内角圆弧半径: `r = 4.8px`<br>• 下颌下沉: `9px` (沉至 y=57) | • 整体嘴型收敛克制，适合微表情与轻度对话<br>• 下颌有下沉但幅度偏保守 |
| **方案 B<br>(标准经典型 / Balanced Classic)<br>★ 强烈推荐基准** | • 外口垂直跨度: `18px`<br>• 内角顶点深度: `x = 99`<br>• 内角圆弧半径: `r = 4.0px`<br>• 下颌下沉: `6px` (沉至 y=54) | • 外口垂直跨度: `28px`<br>• 内角顶点深度: `x = 91`<br>• 内角圆弧半径: `r = 5.5px`<br>• 下颌下沉: `10px` (沉至 y=58) | • **最完美贴合权威参考图比例！**<br>• Talking 嘴腔开朗自然，下巴平展舒展<br>• Yelling 仰头大张，下颌深度下沉，大 C 腔体极具原版神韵 |
| **方案 C<br>(夸张开阔型 / Expressive Wide)** | • 外口垂直跨度: `22px`<br>• 内角顶点深度: `x = 96`<br>• 内角圆弧半径: `r = 4.8px`<br>• 下颌下沉: `8px` (沉至 y=56) | • 外口垂直跨度: `32px`<br>• 内角顶点深度: `x = 87`<br>• 内角圆弧半径: `r = 6.5px`<br>• 下颌下沉: `12px` (沉至 y=60) | • 张力极强，外口大张，内嘴角深入两眼左侧<br>• 极度夸张，适合极端大喊大叫演出 |

---

## 四、重点专项表情实现分析

1. **`focus_lick`（切石专注舔唇）**：
   - 嘴型采用方案 B 优雅 C 形开口（`lip_top = (118, 43)`, `chin_tip = (114, 53)`）。
   - 舌根置于嘴腔内部深处 `(104, 49)`，自然向右上方探出至上唇檐 `(117, 42)`。
   - 舌肉填充 `#FB7185`，带 `#E11D48` 阴影和 `#18181B` 外圈。
   - 眼神配合：左眼 wink 半眯短线，右眼实心圆豆眼全神贯注凝视下方切石机。
2. **`laughing`（放声大笑 / LOL）**：
   - 采用深广笑口 C 腔（`lip_top = (118, 39)`, `corner_inner = (93, 47)`, `r = 5.0px`, `chin_tip = (114, 57)`）。
   - 双眼交叉闭合 `><` 狂笑眼，两侧环绕震动欢笑声波，下颌下沉大开。
3. **`shocked`（极度震惊 / !!!）**：
   - 呈现“下巴掉地”的大下颌拉长张大嘴（`lip_top = (117, 39)`, `corner_inner = (91, 48)`, `r = 5.5px`, `chin_tip = (113, 59)`）。
   - 双眼睁大实心圆黑豆眼，头顶连续 3 个锯齿惊叹号 `!!!`。

---

## 五、右肩与右臂锚点安全性验证

- 在 V3 切石机动作中：`shoulder_r = (offset_x + int(112 * scale), offset_y + int(60 * scale))`。
- 在 160x160 基准下，右臂连接点位于 `(112, 60)` 附近。
- 方案 B 在 Yelling 下颌最大下沉至 `y=58` 时，下巴外角在 `(113, 58)` 处折向下方，垂直颈部轮廓线延伸至 `(111, 63)`：
  - 手臂连接点位于下巴折角下方的颈部外侧；
  - 手臂无论处于自然下垂、`hold_cutter`、`hold_gem` 还是 `press_lever` 姿态，均从身体侧线向外引出；
  - **手臂绝对不穿入口腔内部，两者之间无穿模、无悬空、无断线**。

---

## 六、回归测试与规范合规验证

运行 `python -m unittest tests/test_flork_mouth_v4.py`，全部 4 组单元测试 100% 通过：
1. **尺寸与硬 Alpha**：所有 15 种表情及方案 A/B/C 均为严格 `160x160`，Alpha 值完全属于 `{0, 255}`，零半透明羽化模糊。
2. **嘴腔通透性**：嘴腔内部点位及右侧背景点位 Alpha 严格为 0，与外部完全通透连通。
3. **颈部轮廓连续性**：下巴转折至颈部身体右侧在 `y=58..64` 每一行均存在纯黑 `#18181B` 轮廓像素，绝无断裂或破口。
4. **眼睛完整性**：所有表情的双眼轮廓清晰，未被嘴腔挖空截断。

---

## 七、交付文件清单

| 文件类型 | 相对路径 | 说明 |
|---|---|---|
| **核心重构代码** | `tools/flork_mouth_v4.py` | 统一 `draw_head_opening` 引擎与 15 种 V4 表情渲染器 |
| **全套生成脚本** | `tools/build_v4_mouth_showcase.py` | 自动化生成全套 160px、4x、Godot 场景、GIF 与大看板 |
| **单元测试套件** | `tests/test_flork_mouth_v4.py` | 涵盖尺寸、硬 Alpha、通透性、颈部连续性与眼睛完整性测试 |
| **规范文档更新** | `references/character/flork/FLORK_FACE_AND_MOUTH_GUIDE.md` | 修订第二章切口参数与轮廓差异对比说明 |
| **技术交付报告** | `docs/FLORK_MOUTH_GEOMETRY_V4_REPORT.md` | 本报告 |
| **综合全景看板** | `docs/screenshots/v4_mouth_preview/FLORK_MOUTH_V4_SHOWCASE.png` | 权威参考原图 vs 旧版尖 V vs A/B/C 大矩阵全景大图 |
| **过渡对照条带图** | `docs/screenshots/v4_mouth_preview/flork_transition_storyboard_strip.png` | A/B/C 三方案 neutral -> talking -> yelling 故事板对照 |
| **过渡动态 GIF** | `docs/screenshots/v4_mouth_preview/transition_A_160.gif`<br>`docs/screenshots/v4_mouth_preview/transition_B_160.gif`<br>`docs/screenshots/v4_mouth_preview/transition_C_160.gif` | 160px 原尺寸平滑循环过渡动图 |
| **4x 过渡动图** | `docs/screenshots/v4_mouth_preview/transition_A_4x.gif`<br>`docs/screenshots/v4_mouth_preview/transition_B_4x.gif`<br>`docs/screenshots/v4_mouth_preview/transition_C_4x.gif` | 4x 放大 (640x640) 像素级细节动图 |
| **重点表情动图** | `docs/screenshots/v4_mouth_preview/focus_lick_preview_160.gif`<br>`docs/screenshots/v4_mouth_preview/laughing_preview_160.gif`<br>`docs/screenshots/v4_mouth_preview/shocked_preview_160.gif` | focus_lick、laughing、shocked 160px 预览 GIF |
| **Godot 实际场景图**| `docs/screenshots/v4_mouth_preview/godot_scene_talking_B.png`<br>`docs/screenshots/v4_mouth_preview/godot_scene_yelling_B.png`<br>`docs/screenshots/v4_mouth_preview/godot_scene_focus_lick.png` 等 | 480x280 Godot 切石机工作台真实视距图 |
| **单张原图与 4x 图**| `docs/screenshots/v4_mouth_preview/*_160.png`<br>`docs/screenshots/v4_mouth_preview/*_4x.png` | 全方案独立高保真 PNG 资产 |
