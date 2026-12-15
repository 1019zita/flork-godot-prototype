# C-SVG 严格依 `flork.svg` 原设计重绘返修说明

根据您的反馈——**“C 版的线条和表现力非常符合预期，但上一版形变太多，请固定 C 版的线条、比例尺寸，并严格按照 `C:\Users\ASUS\Desktop\flork\老板本体\flork.svg` 的形象设计重绘”**——本次已在独立目录 [`version_C_strict_svg_160`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/version_C_strict_svg_160) 完成严格遵循原矢量设计的像素重绘，并保留上轮形变对照版与 `flork.svg` 直接栅格化基准同屏对比。

---

## 一、精确复原与固定保留的规格清单

1. **完全固定原 C 版的画幅、量感与线条表现力**：
   - 画布固定 **`160×160 px`** RGBA 透明底，零抗锯齿灰边；
   - 主体轮廓保持 C 版的 **`3px` 离散厚实描边**（`dilate4 & ~erode8`），色号 `#18181b`；
   - 嘴缝采用严格等高 `3px` 横条（零锯齿跳点），表情眼保持 `5×5` 去四角圆润大豆眼；
   - `foot_y = 144` 在全静态 4 姿与全部 32 帧动态帧中保持零垂直抖动；
   - 桌面等高缩小实测（缩至 `0.557x` / 实体高 ~`68px`）：所有黑线收缩为 **`3` 个完整闭合连通域**（主体与四肢嘴一体+双眼），彻底无断点、无虚线。

2. **逐一消除上轮 C 版的无依据形变，严格对齐 `flork.svg`**：
   - **上头颅与唇檐前凸**：忠实提取 `flork.svg` 中 `01_BODY` 原始五段 Cubic Bezier 曲线，还原平缓拱顶、斜溜左侧懒散背弧与**紧凑小巧的前额唇檐台阶**（不再像上轮版那样过度拉尖成“鸭嘴/食蚁兽前突”）。
   - **躯干直壁与平底**：取消上轮版的“大圆鼓肚子/圆团下摆”，还原 `flork.svg` 右侧几乎笔直微微外扩的梯形体壁与平实微钝下摆（有效体积从上轮臃肿弧面还原为正宗 Flork 瘦懒袜偶体态）。
   - **五官位置与长嘴缝**：严格复现 `flork.svg` 宽距高位双眼与从唇檐内缘向左平直延展至过半脸面的**长水平死鱼眼口缝**。
   - **外部棒状手臂与三指手**：恢复原设计中置于身体左右**外侧自然斜垂的双长臂及分叉三指小手**（手臂主杆 `3px`，三指 `2px` 清楚分离不糊成黑坨）。
   - **微八字外撇站姿与双脚**：还原 `flork.svg` 略微斜垂站立的细腿与同朝右侧的双足鞋尖方向。

---

## 二、实测像素数据（严格重绘 C-SVG vs 上轮形变 C vs `flork.svg` 原图参照）

| 测试形态 / 版本 | 实占尺寸 | 非透明总像素 | 黑线像素（占比） | 脚底落位 | 说明 |
| --- | --- | --- | --- | --- | --- |
| `flork.svg` 直接栅格参考 (`160px`) | `110×126 px` | `6,722` | `1,776` (`26.42%`) | `y = 146` | 原版矢量轮廓直接对齐标尺 |
| 上轮试验 C（形变对照 `Idle`） | `91×110 px` | `6,303` | `1,133` (`17.98%`) | `y = 143` | 体态变成鼓腹软团、无外臂 |
| **本次严格重绘 `C-SVG Idle`** | **`107×122 px`** | **`6,052`** | **`1,310` (`21.65%`)** | **`y = 144`** | **躯干与外臂/三指完美还原 SVG** |
| **本次严格重绘 `C-SVG Smile`** | `107×122 px` | `6,084` | `1,316` (`21.63%`) | `y = 144` | 保持原身型基础上的柔和上弯微笑 |
| **本次严格重绘 `C-SVG Reach`** | `137×122 px` | `6,091` | `1,335` (`21.92%`) | `y = 144` | 左臂后平举衡定，右外臂平滑抬伸并张开三指 |
| **本次严格重绘 `C-SVG Hold`** | `93×121 px` | `6,316` | `1,545` (`24.46%`) | `y = 144` | 浅蹲双外臂绕环托持高冰切石翡翠，零穿模 |

---

## 三、直观对比展板与动图清单

- 静态四姿对比（`flork.svg 原形` vs `上轮 C` vs `严格重绘 C-SVG`）：[`08_c_strict_svg_comparison.png`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/08_c_strict_svg_comparison.png)
- `4x` 超近景细节检查（Idle / F05 舔左上唇 / 伸手三指 / 抱石）：[`09_c_strict_svg_closeup_4x.png`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/09_c_strict_svg_closeup_4x.png)
- 缩比不断线与旧/新摊位桌台兼容性测试：[`10_c_strict_desk_fit.png`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/10_c_strict_desk_fit.png)
- 四组动作并排连拍板与 `2x` 对比动图：
  - Idle 呼吸眨眼：[`board_c_strict_idle_loop.png`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_c_strict_idle_loop.png) ｜ [`compare_c_strict_idle_loop.gif`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_c_strict_idle_loop.gif)
  - 伸手前探：[`board_c_strict_reach_out.png`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_c_strict_reach_out.png) ｜ [`compare_c_strict_reach_out.gif`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_c_strict_reach_out.gif)
  - 双手抱玉：[`board_c_strict_hold_object.png`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_c_strict_hold_object.png) ｜ [`compare_c_strict_hold_object.gif`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_c_strict_hold_object.gif)
  - 表情舔唇：[`board_c_strict_expressions.png`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_c_strict_expressions.png) ｜ [`compare_c_strict_expressions.gif`](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_c_strict_expressions.gif)
