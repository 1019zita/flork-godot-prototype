# Flork Desktop Pet — Phase G2 集成与实机验证报告

## 1. 任务目标与总体达成情况

本阶段在完全保留 Phase G0 实机桌宠特性（`Godot 4.7.2.stable` `gl_compatibility`、无边框透明置顶不抢焦点窗口、`SetWindowRgn` 像素穿透、40 帧原切石序列与非均匀时长、原始仓库零修改）的基础上，建立了数据驱动通用动画系统并实装首套真实待机与归位动作：

- **通用动画注册与状态机**：交付 [`AnimationRegistry`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_registry.gd) 与升级版 [`FlorkAnimationController`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_controller.gd)、[`FlorkInteractionController`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/interaction_controller.gd)、[`FlorkPetWindow`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/pet_window.gd)，彻底消除对单个动作的硬编码状态枚举依赖。
- **真实 10 帧像素 Idle 循环 + 6 帧归位过渡**：交付 `idle`（`3,100 ms` 循环）与 `stone_cutting_return`（`850 ms` 过渡），同时将原 `stone_cutting`（`F01..F35`，`5,475 ms`）与 `stone_showcase`（`F36..F40`，`1,775 ms`，通过 `../stone_cutting/frames/` 零拷贝复用）规范接入注册表，**全 40 帧原 PNG 与 `timeline.json` 保持未改**。

## 2. 系统架构与状态机流转图

```mermaid
stateDiagram-v2
    [*] --> idle : reload_animation_registry / 启动自动循环
    idle --> stone_cutting : 左键 / 快捷键(Space/C) / 动态HUD[切石]
    idle --> custom_action : play_animation(id) / trigger.hotkey / 动态按钮

    stone_cutting --> stone_showcase : on_complete="stone_showcase" (F35->F36)
    stone_showcase --> stone_cutting_return : on_complete="stone_cutting_return" (F40->R01)
    stone_cutting_return --> idle : on_complete="idle" (sequence_completed)

    custom_action --> hold_paused : playback_mode=="hold" 末帧停驻
    custom_action --> idle : playback_mode=="one_shot" & on_complete="idle"
    hold_paused --> idle : return_to_idle() / stop_animation()
    hold_paused --> high_prio : new_priority > current_priority 或 force=true
    stone_cutting --> high_prio : interruptible=false 时仅更高priority可抢占
```

### 2.1 核心模块实现要点

1. **[`AnimationRegistry`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_registry.gd)**：自动遍历 `assets/animations/*/manifest.json`，校验 `id` 唯一性、`playback_mode`（`loop` / `one_shot` / `hold`）、`duration_ms > 0`、`canvas_size` 实测尺寸、路径安全边界及 `on_complete` 交叉引用；运行期遇到新增未经 Editor 导入的 PNG 时自动回退使用 `Image.load_from_file` 生成 `ImageTexture`。
2. **[`FlorkAnimationController`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_controller.gd)**：提供 `play_animation(id, force)`、`play_sequence(ids, force)`、`stop_animation()`、`return_to_idle()`、`get_available_animations()`、`is_animation_playing()`、`reload_animation_registry()`，并在每帧进入时触发 `animation_event` 与 `[FLORK_EVT]` 日志。
3. **[`FlorkInteractionController`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/interaction_controller.gd)**：自动为所有已注册动画（`4` 套正式动作在 `~51–59 ms` 内）离线/重载烘焙行极值凸包，动作链路 `stone_cutting -> stone_showcase -> stone_cutting_return` 使用联合凸包保证零跳变，并动态响应 `trigger.hotkey`。
4. **动态 UI 与菜单（[main.tscn](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scenes/main.tscn) / [`FlorkPetWindow`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/pet_window.gd)）**：HUD 测试栏左侧 `AnimButtons` 与右键/托盘 `PopupMenu` 自动按 `trigger.ui_visible` 与 `trigger.order` 生成按钮（含 `[待机]`、`[切石]` 与 `↻` 热重载按钮），状态栏实时显示 `[MODE] anim_id Fxx/yy`。

## 3. 自动化与实机检验结果

> 以下数据均在全部代码与资产定稿后实际运行观察并记录。

### 3.1 Headless 注册表、异常校验与无代码扩展套件（`test_g2_registry_and_sm.gd`）

| 测试项 | 验证内容 | 实测结果 |
| :--- | :--- | :--- |
| 正式注册表校验 | `idle`(10帧/`3100ms`), `stone_cutting`(35帧/`5475ms`), `stone_showcase`(5帧/`1775ms`), `stone_cutting_return`(6帧/`850ms`) | 通过，`errors=0` |
| 缺失 PNG 错误检测 | 指向不存在贴图 `NOT_EXISTS.png` | 报错拒绝并指明文件名 |
| 重复 ID 错误检测 | 两目录同时声明 `id="dup_id"` | 报错拒绝冲突项 |
| 无效时长错误检测 | 帧 `duration_ms=0` | 报错拒绝并指明帧号 |
| 不存在 `on_complete` 检测 | `on_complete="ghost_anim_xyz"` | 交叉校验报错并移出注册表 |
| `hold` 播放模式 | 临时 `_tmp_hold` 停驻在末帧 F02 不自动退出，由 `return_to_idle()` 退出 | 通过 |
| `priority` 与不可中断锁 | `stone_cutting`(10) 与 `_tmp_hold`(12) 屏蔽低/同优先级，允许高优先级 `_tmp_wave`(15) 抢占 | 通过 |
| `play_sequence` 串联 | 排队 `["_tmp_wave", "stone_cutting_return"]` 并完整回到 `idle` | 通过 |
| **零代码新增动作实证** | 运行期写入 `_tmp_wave/manifest.json`（含事件与热键 `G`），不改任何 `.gd`/`.tscn`，点击/调用重载后 HUD 自动增至 4 按钮、凸包自动烘焙、热键 `G` 触发播放与 `[FLORK_EVT]`、自动回到 `idle`；测后清理恢复 `4` 个正式动画 | 通过（临时目录已彻底删除） |
| Headless `--import` 与 `--bake-frames` | `res://resources/animations/stone_cutting_frames.tres` 烘培返回 `err=0` | 通过 |

### 3.2 Win32 实机桌面与视觉渲染测试（`run_g2_suite.py`）

| 测试维度 | 观察指标 | 实测结果 |
| :--- | :--- | :--- |
| 窗口合规与焦点隔离 | `480×280`, `WS_POPUP`, `WS_EX_TOPMOST`, `transparent_bg=true`, `no_focus=true`, 前台焦点未抢占 | 通过 |
| **Idle 连续循环稳定性** | 实机连续静置 ~9.8s | 完整完成 **`3`** 轮 `idle_cycle_end` 周期；`ERROR` = `0` |
| 实机内存占用 | 连续 Idle 3+ 轮后 Win32 进程工作集与私有字节 | WorkingSet **`229.1 MB`** / Private **`194.8 MB`** |
| **像素级鼠标穿透** | `WindowFromPoint` 8×8 网格探测（避开系统输入指示叠加层） | `inside_pet_hits=38`, **`transp_leaks_to_pet=0`**, `transp_passed_to_desktop=26` |
| **全 56 帧像素防裁切** | 对 4 套正式动画全部 56 张 PNG 不透明像素对比生效多边形 | 检查 **`331,949`** px，被裁切 **`0`** px |
| 完整交互与动作链 | 点击角色触发 `idle -> cutting(F01..F35) -> showcase(F36..F40) -> return(F01..F06) -> idle` | 总耗时 **`8,049 ms`**，非均匀帧 (`500/300/400/400/800/600 ms`) 严格成立 |
| 中途锁与拖拽不中断 | 切石中重复点击打印 `trigger_ignored`；拖拽发出 `drag_started` 且动画继续完成 | 通过 |
| 右键菜单与纯净模式 | 右键正常弹出 `PopupMenu HWND`；`--clean-pet` 下 `hud_rect=[0,0,0,0]`；HUD 在正常模式下 `[18, 240, 444, 32]` 不越界；独立 `--auto-cut` 参数顺利触发全链路；测试结束后 Godot 残留进程 = `0` | 通过 |

- 实机 Viewport 对比图：[g2_live_runtime_sheet.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/g2_live_runtime_sheet.png)（单帧另存：[g2_idle_hud.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/g2_idle_hud.png)、[g2_return_f01.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/g2_return_f01.png)、[g2_clean_pet.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/g2_clean_pet.png)）

## 4. 说明与后续建议（Phase G3）

- 本阶段刻意未创建 `jade_polishing` 或 `greet_customer` 等拓展动作美术资产（仅在 [ANIMATION_MANIFEST_SCHEMA.md](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/ANIMATION_MANIFEST_SCHEMA.md) 中保留参考示例），亦未介入任何对话系统或 Tauri 原仓库代码（`c:\Users\ASUS\Desktop\flork` 保持原状）。
- 后续 Phase G3 可直接按 [ANIMATION_PIPELINE.md](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/ANIMATION_PIPELINE.md) 生产更多动作包，并可在事件回调 `animation_event` 上接入随机台词气泡、音效或轻量互动触发器。
