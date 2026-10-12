# FlorkPet Decision Register

> 根目录索引；详细背景和验收规则以链接的文档为准。

| ID | 决策 | 状态 | 依据 |
|---|---|---|---|
| `DEC-001` | 使用 Tauri 2 + WebView2 + TypeScript/Vite；Electron 为明确回退 | 已确认，Phase 1 gate 待验收 | [ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| `DEC-002` | 角色使用 inline SVG DOM，body/head/face/四肢独立寻址 | 已验证并收编 | [ASSET_SPEC.md](docs/ASSET_SPEC.md)、[flork.rig.json](public/assets/manifests/flork.rig.json) |
| `DEC-003` | 四肢使用自写 damped spring，不引入 Matter.js/Planck.js | 已验证并收编 | [PROTOTYPE_P_CONSOLIDATION.md](docs/PROTOTYPE_P_CONSOLIDATION.md) |
| `DEC-004` | Soft 作为默认 physics 参数；torso 轻微弹簧，head 保持刚性 | 用户已确认 | [flork.rig.json](public/assets/manifests/flork.rig.json) |
| `DEC-005` | assets-source 与 runtime assets 分离，源 SVG 不回写 | 已确认并执行 | [ASSET_SPEC.md](docs/ASSET_SPEC.md) |
| `DEC-006` | 正式行为使用模块化 state machine / actor；当前尚未实现 | 设计确认，待 Phase 3 | [STATE_MACHINE.md](docs/STATE_MACHINE.md) |
| `DEC-007` | 工作区中的窗口穿透实验不纳入 Phase 1，回退后按 ADR-001 重做 | 已执行 | [ACTIVE_TASKS.md](ACTIVE_TASKS.md)、[ADR-001](docs/decisions/ADR-001-window-shell.md) |
| `DEC-008` | 穿透机制采用整窗 `setIgnoreCursorEvents` 切换，位置源为后端全局光标轮询；否决 WM_NCHITTEST/HTTRANSPARENT | 已确认，待实机 gate | [ADR-001 §4.1](docs/decisions/ADR-001-window-shell.md) |
