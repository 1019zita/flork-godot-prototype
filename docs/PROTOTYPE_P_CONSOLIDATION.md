# Prototype P 收编记录

> 完成日期：2026-10-03
> 分支：`prototype/physics-feel`
> 原型基线：`f48ec40463648c9f4f342be4df71ca385be8e60c`

## 人工结论

用户已亲手确认 Prototype P 核心手感合格，Soft 最符合目标体验。后续增加了幅度受限的躯干弹簧：torso 可轻微弯曲和拉长，head 与 face 保持刚性。这个结论只验证鼠标拖拽、猛甩、急停、反向、松手余摆及手感，不代替正式 Phase 1 的窗口平台矩阵、Phase 2 的资源 pipeline、Phase 3 的状态机或 Phase 4 的正式 fling/落下验收。

## 最终确认参数

运行时唯一事实来源是 `public/assets/manifests/flork.rig.json`。

| 参数 | Soft（默认） |
|---|---:|
| limb springHz | 2.2 |
| limb dampingRatio | 0.92 |
| gravity | 1050 |
| maxStretch | 1.32 |
| maxSpeed | 210 |
| timeScale | 0.95 |
| torsoSpringHz | 3.2 |
| torsoDampingRatio | 0.68 |
| torsoFlex | 0.55 |
| torsoStretch | 0.65 |
| fixed timestep | 1/120 s |
| max steps/frame | 6 |
| max frame delta | 50 ms |
| pointer sample window | 120 ms / 12 samples |
| max release speed | 650 units/s |

Medium 与 Wild 仅保留为开发调参对照，不是已确认产品默认值。

## 收编结果

| Prototype 内容 | 处置 | 正式位置 |
|---|---|---|
| runtime rig mapping、anchors、hit region | 收编并改写为 JSON/schema | `public/assets/manifests/flork.rig.json`、`schemas/rig-manifest.schema.json` |
| 原型 SVG runtime 副本 | 重写为规范 ID 和 transform wrappers | `public/assets/rigs/flork.svg` |
| 四肢 damped spring | 收编 | `src/physics/limbs/damped-spring-limb-solver.ts` |
| 躯干弹簧与 rigid head 分离 | 收编 | `src/physics/body/body-spring-solver.ts`、runtime rig |
| fixed-step loop 与数值工具 | 收编 | `src/physics/shared/` |
| pointer capture 与速度样本 | 拆分收编 | `src/input/gesture/drag-pointer-controller.ts`、`pointer-velocity-sampler.ts` |
| Tauri 已验证窗口能力 | 收编为接口与 adapter | `src/shell/window/`、`src-tauri/` |
| tuning panel | 保留为 dev-only | `src/devtools/physics-tuning/` |
| 原型 app/controller | 重写为最小正式装配 | `src/app/flork-pet-app.ts` |

## 已删除的一次性代码

- `prototype/physics-feel` 工程入口与重复 build scaffold。
- `prototype-rig-manifest.ts` 硬编码 manifest。
- `/runtime/flork.prototype.svg` 临时资源路径。
- `prototype-rig-manifest.json` 持久化文件名和旧 Tauri command 名。
- `PhysicsFeelPrototype`、`LimbPhysicsSystem`、`DragInput` 等 prototype 命名。

## 资产安全

原始美术 `老板本体/flork.svg` 未修改，其 SHA-256 保持：

`2E9FDFBFF6E96869A2E1BC4700FB71F1B99AE406D882F6B8020BF020FA69B7FA`

`assets-source/flork/flork_master.svg` 是该文件的字节一致副本。runtime SVG 的 ID 规范化、head/torso clip 分离只发生在 `public/assets/rigs/flork.svg`。

## 自动验证边界

当前最小测试覆盖 finite-number guard、最大 limb 长度/速度、release residual motion、sleep/wake、body pivot/形变上限，以及 30/60/120 FPS pointer 轨迹速度估计。手感结论来自用户人工试玩；自动测试不声称证明“好玩”。
