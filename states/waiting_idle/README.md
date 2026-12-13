# 等客中 / Waiting

## 状态语义

摊后佛系等客，左手握蒲扇，原石和工具保留母版陈列。小凳放在桌边，状态安静，可继续接呼吸与摇扇循环。

这是可复用的静态关键姿态，不是已经完成的连续动作或正式业务状态机。

## 文件

- `scene.json`：从实际 Tauri 应用导出的完整状态；包含角色根变换、柔性 Rig 姿态、23 个道具的变换/可见性/图层及抓握点。
- `preview.png`：同一应用 WebView 的 760×700 截图；预览使用中性浅灰底以便看清黑色线条，仅隐藏开发 UI 和辅助线，不重新拼贴美术。原生窗口仍透明。
- 母版：`../baseline.scene-layout.json`；坐标归一化规则与恢复方法见 [总说明](../README.md)。

## 使用资产

- `table`：`table_gray_cloth.png`（table）。
- `raw_stone`：`raw_stone_gray_handdrawn.png`（props）。
- `digital_scale`：`digital_scale.png`（props）。
- `marker`：`marker_pen.png`（props）。
- `flashlight`：`flashlight_handdrawn.png`（props）。
- `small_stool`：`small_stool.png`（props）。
- `hand_fan`：`hand_fan.png`（held；hand_left 抓握）。
- `bubble_waiting`：`bubble_waiting_handdrawn.png`（props）。

新增素材：无。全部复用 `assets/flork-asset-pack/png/handdrawn_v2/`；原始 SVG、PNG 不改写。

临时隐藏：`magnifier`、`stone_cutter`、`raw_stone_open_green`、`jade_tray`、`jade_polished_imperial`、`jade_polished_light_green`、`jade_pebbles`、`bubble_looks_good`、`bubble_cutting`、`bubble_opened_green`、`bubble_oops`、`fx_stone_dust`、`fx_sweat_drop`、`fx_green_sparkle`、`fx_dark_cloud`。隐藏不删除资源。

## 复用与后续动画

轻微呼吸、缓慢摇扇；保持佛系长停顿。

开发模式在 Animation Playground 的 State 下拉框选择 `waiting_idle`，可独立预览、Save State、Restore Saved 和 Export JSON。返回 Custom 或 Reset 恢复母版，不覆盖全局布局 Save。程序化复用使用 `BossStateController.loadScene(sceneJson)`。

工程验证：本状态在原生 Tauri 中完成独立保存/恢复/导出及完整 JSON round-trip；图层与实际 DOM 一致。动作自然度仍保留人工审美确认，见 [验证记录](../QA.md)。
