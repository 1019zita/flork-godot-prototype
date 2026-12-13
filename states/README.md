# Flork 赌石摊老板状态包

## 交付范围

8 个可复用的静态关键姿态，接入现有 Tauri 桌宠和开发 Animation Playground。它们是后续动画与状态机编排的基础，不代表已完成切石、磨石机械动画、营业调度或 Phase 3 业务状态机。

2026-11-07 姿态修正：全部状态满足"肘部自然弯曲方向（禁止反折）+ 头部刚性跟随（身体弯、头稳定）"约束，`waiting_idle` 蒲扇移至身前桌沿，`cutting_stone` 左手改为撑桌。修正记录见 [QA.md](QA.md) §6。

| 状态 | 语义 | 场景 / 预览 / 说明 |
|---|---|---|
| `waiting_idle` | 摊后等客、握扇发呆 | [目录](waiting_idle/) |
| `checking_stone` | 前倾举镜看料 | [目录](checking_stone/) |
| `cutting_stone` | 双手送料、切割机与静态石屑 | [目录](cutting_stone/) |
| `marking_stone` | 右手持笔、左手扶料 | [目录](marking_stone/) |
| `polishing_jade` | 托盘与成品玉石的简化加工场景 | [目录](polishing_jade/) |
| `opened_green_success` | 举起绿石、庆祝出绿 | [目录](opened_green_success/) |
| `failed_cut` | 灰石、垂手、乌云与失落气泡 | [目录](failed_cut/) |
| `closing_shop` | 托腮、垂扇、成品归盘 | [目录](closing_shop/) |

每个目录均有 `scene.json`、`preview.png`、`README.md`。JSON 保存完整角色根变换、5 个柔性 Rig 参数、23 个场景对象的资产路径、变换、可见性、实际图层及手持道具抓握点。预览为实际 Tauri WebView 的 760×700 截图；为了显示黑色线条临时使用中性浅灰底并隐藏开发 UI，截图后移除该样式，原生窗口仍透明。

## 权威母版与坐标

`baseline.scene-layout.json` 是此前从用户 Save 捕获的母版记录，不是恢复默认布局。保留桌子 `(70, 98.52, 1.42, 0)`、原石 `(71.78, 64.35, 1, 0)`、电子秤 `(26.32, 73.57, 1, 0)`、记号笔 `(95.57, 63.93, 1, 12)` 与手电筒 `(114, 67, 1, 0)`。

该历史保存格式的角色位置是 rig-local 偏移 `(-1.73, -0.86)`。`boss-state-schema.ts` 只在读取这份捕获记录时加上角色枢轴 `(71, 68.5)`，得到布局编辑器使用的绝对枢轴 `(69.27, 67.64)`；不改写捕获 JSON 或用户磁盘保存。

开发模式优先加载 `load_scene_layout` 返回的最新持久化布局；没有磁盘保存时使用上述捕获母版。本轮最终实测该命令返回 `null`，交付快照因此使用捕获母版。状态可临时隐藏无关道具或因动作平移原石，但不会重设已有物件缩放；返回母版会恢复全部原有布局。新增的状态道具仅复用现有 PNG，没有新增或重绘美术。

## 预览、保存、恢复

1. 运行 `pnpm tauri dev`。Animation Playground 的 State 下拉框可独立选择 8 个状态；开发入口也支持 `?state=<id>`。
2. `Save State` 只保存当前状态到当前 WebView origin 的 `flork_boss_state_v1:<id>`，与全局布局 `Save All` 分离。
3. `Restore Saved` 恢复当前所选状态自己的快照；`Export JSON` 导出完整场景，而不是只导出截图。
4. 选择 `Custom` 或点击 `Reset` 返回加载时的母版；布局编辑器的对象 Reset 和 Reset All 也以加载的母版为准。
5. 播放 Idle/Reach/Pickup/Place 会先退出静态状态；选择静态状态会取消原 GSAP Timeline，避免多个写入者争夺角色与道具。

## 程序化复用

运行时定义：`src/animation/boss-states/boss-states.ts`；完整场景接口：`boss-state-schema.ts`；控制器：`boss-state-controller.ts`。

- `BossStateController.apply(id)`：从当前母版派生内置姿态。
- `exportScene()`：导出当前完整场景。
- `loadScene(value)`：载入本目录 `scene.json` 的已解析 JSON；调用方提供文件读取。
- `reset()`：退出状态、清除抓握、恢复母版。

当前 UI 的 Restore Saved 读取同源状态存储，不是文件选择器；独立 JSON 的程序化加载路径已在实际 Tauri 中以同一 `loadScene` 路径逐个验证。生产模式不显示调试界面，也不执行开发用 `?state=` 参数。

## 验证与边界

本轮工程及截图证据见 [QA.md](QA.md)。8 份场景均完成载入后的完整 JSON round-trip；原始 SVG 和 37 个 handdrawn_v2 PNG 哈希保持不变。动作自然度与最终审美仍留给人工确认，不以构建或单元测试代替。
