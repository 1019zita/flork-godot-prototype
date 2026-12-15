# Phase A0：Flork 像素主体规格升级实验包

本独立实验目录用于完成 **Flork 桌宠主体像素规格升级选型（含静态 + 真逐帧动态对比）**，未改动正式 Tauri 工程（`c:\Users\ASUS\Desktop\flork`）或 Godot G2 原型（`C:\Users\ASUS\Desktop\Flork-Godot-Prototype`）内的任何资产与代码。

## 核心文档导航
- 规格参数定义与绘图标准：[SPECIFICATION.md](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/SPECIFICATION.md)
- A / B / C 对比分析与推荐结论（含 8 个核心问题答复）：[COMPARISON_AND_RECOMMENDATION_REPORT.md](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/COMPARISON_AND_RECOMMENDATION_REPORT.md)
- **C-SVG 严格依 `flork.svg` 重绘说明与对照结果**：[C_STRICT_SVG_REDRAW_REPORT.md](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/C_STRICT_SVG_REDRAW_REPORT.md)
- 可复现实验生成脚本：[generate_a0_experiment.py](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/scripts/generate_a0_experiment.py) ｜ **C-SVG 严格重绘脚本**：[generate_c_strict_svg.py](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/scripts/generate_c_strict_svg.py)

## 严格依 `flork.svg` 重绘 C-SVG 专项展板（最新）
1. 原型参考 vs 上轮 C vs 严格 C-SVG 四姿对比：[08_c_strict_svg_comparison.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/08_c_strict_svg_comparison.png)
2. `4x` 超清细节与 F05 舔唇特写检查：[09_c_strict_svg_closeup_4x.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/09_c_strict_svg_closeup_4x.png)
3. 桌面缩比不断线 & 摊位实景协调测试：[10_c_strict_desk_fit.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/10_c_strict_desk_fit.png)
4. 严格 C-SVG 四组动作对比与 GIF：
   - [board_c_strict_idle_loop.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_c_strict_idle_loop.png) ｜ [compare_c_strict_idle_loop.gif](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_c_strict_idle_loop.gif)
   - [board_c_strict_reach_out.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_c_strict_reach_out.png) ｜ [compare_c_strict_reach_out.gif](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_c_strict_reach_out.gif)
   - [board_c_strict_hold_object.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_c_strict_hold_object.png) ｜ [compare_c_strict_hold_object.gif](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_c_strict_hold_object.gif)
   - [board_c_strict_expressions.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_c_strict_expressions.png) ｜ [compare_c_strict_expressions.gif](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_c_strict_expressions.gif)

## 横向视觉审阅展板（`boards/`）
1. 静态 4 姿（`1x` 原图 + `2x` 清晰放大）总览：[01_static_comparison_1x_2x.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/01_static_comparison_1x_2x.png)
2. `4x` 超清细节、吻部前凸与 F05 舔唇特写：[05_4x_closeup_comparison.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/05_4x_closeup_comparison.png)
3. 桌面缩比清晰度与轮廓连通性实测：[06_downscale_clarity_test.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/06_downscale_clarity_test.png)
4. 现有赌石摊桌面组件实景匹配度预览：[07_desk_context_preview.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/07_desk_context_preview.png)
5. 四组动作逐帧分解连拍板：
   - [board_idle_loop.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_idle_loop.png) ｜ 同步动图 [compare_idle_loop.gif](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_idle_loop.gif)
   - [board_reach_out.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_reach_out.png) ｜ 同步动图 [compare_reach_out.gif](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_reach_out.gif)
   - [board_hold_object.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_hold_object.png) ｜ 同步动图 [compare_hold_object.gif](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_hold_object.gif)
   - [board_expressions.png](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/board_expressions.png) ｜ 同步动图 [compare_expressions.gif](file:///C:/Users/ASUS/Desktop/Flork-Phase-A0-Spec-Experiment/boards/compare_expressions.gif)

## 各版本独立资产目录
- `version_A_128/`：保守轻升版（`128×128 px` | `1px~1.5px` 描边）— 含 `static/` 及 4 组动画 `1x`/`4x` GIF 与逐帧 PNG
- `version_B_144/`：**推荐标准软萌 Flork**（`144×144 px` | 均匀 `2px` 描边）— 含 `static/` 及 4 组动画 `1x`/`4x` GIF 与逐帧 PNG
- `version_C_160/`：初版厚线软糯团子版（`160×160 px` | `3px` 厚实描边）— 含 `static/` 及 4 组动画 `1x`/`4x` GIF 与逐帧 PNG
- `version_C_strict_svg_160/`：**严格依 `flork.svg` 重绘的固定 C 规格版**（`160×160 px` | 忠实 `flork.svg` + `3px` 轮廓与棒臂三指）— 含 `static/`（含 SVG 原参照）及 4 组动画 `1x`/`4x` GIF 与逐帧 PNG
