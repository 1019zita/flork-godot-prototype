# 出绿了！ / Green Hit

## 状态语义

高举出绿原石，另一只手扬起庆祝；出绿气泡与绿色星光形成清楚的胜利姿态。

这是可复用的静态关键姿态，不是已经完成的连续动作或正式业务状态机。

## 文件

- `scene.json`：从实际 Tauri 应用导出的完整状态；包含角色根变换、柔性 Rig 姿态、23 个道具的变换/可见性/图层及抓握点。
- `preview.png`：同一应用 WebView 的 760×700 截图；预览使用中性浅灰底以便看清黑色线条，仅隐藏开发 UI 和辅助线，不重新拼贴美术。原生窗口仍透明。
- 母版：`../baseline.scene-layout.json`；坐标归一化规则与恢复方法见 [总说明](../README.md)。

## 使用资产

- `table`：`table_gray_cloth.png`（table）。
- `digital_scale`：`digital_scale.png`（props）。
- `raw_stone_open_green`：`raw_stone_open_green.png`（held；hand_right 抓握）。
- `bubble_opened_green`：`bubble_opened_green.png`（props）。
- `fx_green_sparkle`：`effect_green_sparkle.png`（props）。

新增素材：无。全部复用 `assets/flork-asset-pack/png/handdrawn_v2/`；原始 SVG、PNG 不改写。

临时隐藏：`raw_stone`、`marker`、`flashlight`、`small_stool`、`hand_fan`、`magnifier`、`stone_cutter`、`jade_tray`、`jade_polished_imperial`、`jade_polished_light_green`、`jade_pebbles`、`bubble_waiting`、`bubble_looks_good`、`bubble_cutting`、`bubble_oops`、`fx_stone_dust`、`fx_sweat_drop`、`fx_dark_cloud`。隐藏不删除资源。

## 复用与后续动画

举石、短促庆祝与星光循环；保持石头与右手抓握。

开发模式在 Animation Playground 的 State 下拉框选择 `opened_green_success`，可独立预览、Save State、Restore Saved 和 Export JSON。返回 Custom 或 Reset 恢复母版，不覆盖全局布局 Save。程序化复用使用 `BossStateController.loadScene(sceneJson)`。

工程验证：本状态在原生 Tauri 中完成独立保存/恢复/导出及完整 JSON round-trip；图层与实际 DOM 一致。动作自然度仍保留人工审美确认，见 [验证记录](../QA.md)。
