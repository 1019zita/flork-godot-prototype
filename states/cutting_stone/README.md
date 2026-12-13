# 切石中 / Cutting Stone

## 状态语义

双手扶料送向右侧切割机，刀口石屑与额侧汗滴强调紧张感。仅将原石平移到进刀处，不改其保存尺寸。

这是可复用的静态关键姿态，不是已经完成的连续动作或正式业务状态机。

## 文件

- `scene.json`：从实际 Tauri 应用导出的完整状态；包含角色根变换、柔性 Rig 姿态、23 个道具的变换/可见性/图层及抓握点。
- `preview.png`：同一应用 WebView 的 760×700 截图；预览使用中性浅灰底以便看清黑色线条，仅隐藏开发 UI 和辅助线，不重新拼贴美术。原生窗口仍透明。
- 母版：`../baseline.scene-layout.json`；坐标归一化规则与恢复方法见 [总说明](../README.md)。

## 使用资产

- `table`：`table_gray_cloth.png`（table）。
- `raw_stone`：`raw_stone_gray_handdrawn.png`（props）。
- `digital_scale`：`digital_scale.png`（props）。
- `stone_cutter`：`stone_cutter_handdrawn.png`（props）。
- `bubble_cutting`：`bubble_cutting.png`（props）。
- `fx_stone_dust`：`effect_stone_dust.png`（props）。
- `fx_sweat_drop`：`effect_sweat_drop.png`（props）。

新增素材：无。全部复用 `assets/flork-asset-pack/png/handdrawn_v2/`；原始 SVG、PNG 不改写。

临时隐藏：`marker`、`flashlight`、`small_stool`、`hand_fan`、`magnifier`、`raw_stone_open_green`、`jade_tray`、`jade_polished_imperial`、`jade_polished_light_green`、`jade_pebbles`、`bubble_waiting`、`bubble_looks_good`、`bubble_opened_green`、`bubble_oops`、`fx_green_sparkle`、`fx_dark_cloud`。隐藏不删除资源。

## 复用与后续动画

缓慢送料、刀轮与石屑循环；后续另做机械接触与切割时序。

开发模式在 Animation Playground 的 State 下拉框选择 `cutting_stone`，可独立预览、Save State、Restore Saved 和 Export JSON。返回 Custom 或 Reset 恢复母版，不覆盖全局布局 Save。程序化复用使用 `BossStateController.loadScene(sceneJson)`。

工程验证：本状态在原生 Tauri 中完成独立保存/恢复/导出及完整 JSON round-trip；图层与实际 DOM 一致。动作自然度仍保留人工审美确认，见 [验证记录](../QA.md)。
