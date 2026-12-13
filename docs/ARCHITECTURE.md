# FlorkPet 架构设计

> 状态：Phase 0 规划基线；Prototype P 已人工通过并完成收编；Phase 2 首轮 Workshop Scene 与 GSAP Animation Runtime 已实现
> 日期：2026-11-04
> 范围：Windows 桌面宠物；Phase 1 仍有人工 DPI gate，Phase 2 资源转换 pipeline 与 Phase 3 正式状态机仍未完成。

## 1. 结论

FlorkPet 选择 **Tauri 2 + Windows WebView2 + TypeScript/Vite + XState v5 + 内联 SVG DOM**。

- Tauri/Rust 只负责 Windows 壳、窗口位置、置顶、任务栏隐藏、鼠标命中/穿透、持久化与未来系统集成。
- Web renderer 负责角色、状态机、动画、轻量物理、粒子和行为内容。
- 第一版不用 React/Vue，不引入通用刚体引擎；保持 renderer 为普通 TypeScript 模块。
- 肢体拖拽采用自写的阻尼弹簧求解器。只有出现可靠碰撞、关节限位或多动态物体需求时，才评估 Verlet 或 Matter.js/Planck.js。
- Electron 是 Phase 1 的明确回退方案。如果 Tauri 在 Windows 11 主目标环境及拟支持的 Windows 10 候选环境上，无法稳定同时满足透明、置顶和动态鼠标穿透，先用验收证据决定切换，不在后续阶段反复补丁化。Windows 10 是否进入正式支持范围由 Phase 1 实测决定。

### 1.1 Prototype P：体验验证例外路径

正式 Phase 之前允许建立隔离的 `prototype/physics-feel/` 纵切原型，优先验证 Flork 被慢拖、猛甩、急停、反向和松开时的实际玩偶手感。该例外只放宽工程完整度，不推翻本文件的技术和边界决策：仍使用 Tauri 2/WebView2/TypeScript/Vite、inline SVG、独立 body/face/四肢、damped spring，以及 `shell / rig / drag input / limb physics` 分层。2026-10-03，用户已人工确认核心手感合格并选择 Soft 作为正式默认基线；随后完成 Prototype Consolidation。

收编后的正式模块位于 `src/physics/limbs`、`src/physics/body`、`src/input/gesture`、`src/shell/window`、`src/render/rig`、`src/render/workshop` 与 `src/animation`；参数和锚点进入 `public/assets/manifests/flork.rig.json`，开发工具进入 `src/devtools`。旧 prototype 入口、TypeScript 临时 manifest、临时资源路径和临时持久化命名已删除。处置细节见 [PROTOTYPE_P_CONSOLIDATION.md](PROTOTYPE_P_CONSOLIDATION.md)。

这一路径改变的是验证顺序，不改变正式架构：Phase 1 仍决定窗口壳能否成为生产基线；Phase 2 首轮已补齐可运行的 workshop scene、runtime rig、GSAP clip、attachment binding 和 dev playground，但可重复 asset pipeline 仍未完成；Phase 3 仍建立正式事件和状态机；Phase 4 再把已收编 solver 接入这些生命周期并实现正式 fling/落下。当前已有代码不代表这些 Phase 全部验收。

## 2. AI-Live-Overflow 的证据边界

研究基于本地克隆 `references/AI-Live-Overflow`，提交 `76a2664c862c83b95f3cf95de31c1b6669b4f6dc`。

它是一份 Android 架构蓝图，不是可直接构建的完整应用：除 LICENSE 外，仓库只有 README、7 份模块文档和 1 个 Kotlin 示例；没有 Gradle 工程、Manifest、`pet.html`、SVG/CSS/JavaScript、Supabase client 或 workflow。示例确实创建了透明 `TYPE_APPLICATION_OVERLAY` WebView，处理拖动、单击、双击和长按，再用 `evaluateJavascript` 调用约定的 `window.petEngine`；但 fling、连击、idle 递进、完整状态机、SVG 动画、Realtime、Battery、截图/前台 App 类都没有落地成仓库源码。

`docs/gesture-system.md` 中的 fling 片段也只是伪骨架：`dx/dy` 在 `ACTION_MOVE` 分支内声明，却在 `ACTION_UP` 分支使用，不能作为可编译实现照搬。因此本项目只提炼结构，不把 README 功能清单误认为经过验证的代码。

### 完整审查矩阵

| 文件 | 实际内容 | 证据分类 | 对 FlorkPet 的处理 |
|---|---|---|---|
| `README.md` | 产品愿景、功能清单、大脑/身体图、踩坑与目录说明 | 愿景 + 架构说明；不是完成证明 | 提炼职责边界；逐项以源码核验 |
| `docs/overlay-service.md` | Android 前台 Service、WindowManager、透明 WebView 骨架 | 文档骨架 | 只复用 native shell/Web renderer 分层 |
| `docs/gesture-system.md` | touch 分类图和 Kotlin 片段 | 文档骨架；fling 片段有作用域错误 | 重建 pointer actor、速度采样和手势互斥 |
| `docs/app-detection.md` | UsageStats 轮询示例 | Android 专属文档骨架 | 不进入核心；未来系统联动另设 adapter |
| `docs/screenshot-detect.md` | FileObserver 目录监听示例 | Android 专属文档骨架 | 不移植；Windows 如需另行设计并征得许可 |
| `docs/notification-whispers.md` | 前台通知定时换文案 | Android 专属文档骨架 | Windows 核心不需要常驻通知 |
| `docs/supabase-sync.md` | 建议表结构、REST POST、轮询示例 | 后端建议；无 Realtime client 实现 | Phase 10 只复用 adapter 思路，不预选 Supabase |
| `docs/ci-cd.md` | 待创建的 GitHub Actions APK 示例 | 构建建议；仓库中没有 workflow | Windows 在 Phase 11 单独设计 MSI/NSIS 流程 |
| `examples/ExampleOverlayService.kt` | 唯一源码；overlay、drag、tap/double/long、JS bridge、静态通知 | 局部实现；依赖缺失的 `pet.html` | 只作为边界和输入分类证据，不移植 Kotlin |

可抽查出处：仓库目录清单见 README 的 repository structure；Kotlin 示例在 `setupOverlay` 中加载不存在于仓库的 `file:///android_asset/pet.html`，在 `createTouchListener` 中只实现 drag/tap/double/long；gesture 文档的 `dx/dy` 分别出现在 `ACTION_MOVE` 与 `ACTION_UP` 片段。固定提交链接见第 12 节，链接可用 GitHub 行号继续定位。

### 真正值得复用的十项原则

1. **大脑与身体分离。** 桌宠是身体：显示、感知、接受控制；AI、人格、记忆和对话留在独立大脑中。无 AI 时身体也必须完整可用。
2. **原生壳与 Web 表现层分离。** 原生层掌管操作系统窗口和系统事件；Web 层掌管 SVG、动画和内容。
3. **先把原始输入分类为语义事件。** `pointermove` 不是行为；它经过手势识别后成为 `gesture.drag.move`、`gesture.fling` 等稳定事件。
4. **事件、状态和表现分离。** 输入只发送事件；状态机决定当前行为；动画/物理/effect adapter 执行结果。
5. **所有跨层通信使用窄接口。** Windows 壳不应知道“出绿”的动画细节，renderer 也不应直接操作 Win32 flag。
6. **idle 是逐级调度，不是单个定时器。** 互动会重置空闲等级；行为通过权重、冷却和前置条件选择。
7. **行为由注册表和 actor 生命周期组合。** 每个行为声明前置条件、优先级、冷却、资源和清理；中央控制器不枚举全部内容分支。
8. **动画、物理和效果是并列执行器。** 状态机决定意图；动画处理 clip，物理处理连续运动，粒子处理短生命周期视觉，不把每个粒子做成业务状态。
9. **实时输入用实时物理，叙事动作才用预制 clip。** 拖拽四肢响应速度和方向，不能用一张 dragged 帧假装；inspect/grind/cut 则适合可控 clip。
10. **平台事实优先。** 透明、命中、后台运行和打包都要在目标系统实测，不能从 API 存在推断稳定性。

### Android 专属、不能直接复用的部分

- `Service`、前台通知保活、`WindowManager.TYPE_APPLICATION_OVERLAY`、`SYSTEM_ALERT_WINDOW`。
- `MotionEvent`、`event.rawX/rawY` 和 Android View 的触摸拦截方式。
- `UsageStatsManager`、`FileObserver` 截图目录、Battery API、厂商电池白名单。
- Kotlin `Handler(Looper.getMainLooper())` 的线程切换方式。
- APK、Gradle、Android 权限与 ROM 兼容策略。
- 直接拼 JavaScript 字符串调用 WebView 的通信形式。FlorkPet 使用类型化 command/event bridge。

## 3. 技术方案比较

以下评分是截至 2026-10-02 的官方文档/API 桌面审查，不是本机性能实测。5 为更符合本项目；资源占用一项中 5 表示理论上更轻。评分只用于形成 Phase 1 假设，透明合成、鼠标穿透和资源占用仍必须实测。

| 评价项 | Tauri 2 + WebView2 | Electron | WPF/Win32 + WebView2 | Wails |
|---|---:|---:|---:|---:|
| 透明无边框、置顶、隐藏任务栏 | 5 | 5 | 5 | 4 |
| 桌宠外区域鼠标穿透 | 3 | 4 | 5 | 2 |
| SVG/HTML/CSS/JS | 5 | 5 | 5 | 5 |
| 实时修改 SVG 部件 | 5 | 5 | 5 | 5 |
| JS spring/Verlet/ragdoll | 5 | 5 | 5 | 5 |
| 拖拽与 fling | 4 | 5 | 3 | 4 |
| 粒子效果 | 5 | 5 | 5 | 5 |
| 常驻 CPU/RAM 潜力 | 4 | 2 | 4 | 4 |
| Codex 后续维护 | 4 | 5 | 2 | 3 |
| Windows 安装包 | 5 | 5 | 4 | 4 |
| 综合判断 | **首选** | 回退 | 命中控制上限最高 | 当前不选 |

### 3.1 为什么选 Tauri 2

Tauri 2 原生支持 `transparent`、`decorations: false`、`alwaysOnTop`、`skipTaskbar`，并提供 `setIgnoreCursorEvents`、`startDragging` 和 MSI/NSIS 打包。它复用系统 WebView2，不随应用捆一整套 Chromium，适合常驻型小应用。Rust 壳也允许在需要时加入很小的 Win32 命中测试插件，而不把全部产品写成 C++/COM。

限制必须正视：`setIgnoreCursorEvents` 是整窗开关，不会按透明像素自动穿透。Tauri 官方 issue 还记录了部分 Windows 10 机器上穿透切换无效，以及透明 + 置顶 + 频繁穿透切换偶发黑底/黑屏的报告。因此 Phase 1 是硬门槛，不能只验收“看起来透明”。

### 3.2 Electron 为什么不首选

Electron 的 `BrowserWindow` 直接提供 `transparent`、`frame: false`、`alwaysOnTop`、`skipTaskbar` 和 `setIgnoreMouseEvents(ignore, { forward: true })`，API 覆盖使它成为优先回退候选，但仍需通过与 Tauri 完全相同的 Phase 1 实测。代价是应用自带 Chromium/Node，安装体积、常驻内存、升级面和安全维护面更大。对一个单角色、单窗口、长期驻留的桌宠，这个成本只有在 Tauri 的透明/命中稳定性不过关时才值得承担。

### 3.3 其他方案为什么没有明显胜出

- **WinUI 3 + WebView2：** Microsoft 明确说明 WinUI 3 不支持透明背景，核心要求即受阻。
- **WPF + WebView2：** WPF 窗口透明与 Win32 命中控制很强，但标准 WebView2 有 airspace 问题；CompositionControl 又要求宿主转发输入并承担更多合成复杂度。
- **原生 Win32/C++ + WebView2 Composition Controller：** 能力上限最高，适合追求精确 `WM_NCHITTEST` 和 layered window；但 COM、消息循环、输入转发、DPI 和安装维护远超当前产品需要。
- **Wails：** Web 资产与 Go 后端简洁，但官方仍有 Windows 透明与 click-through 不能同时可靠工作的公开问题，未显示出超过 Tauri 的优势。
- **Godot：** 能完成透明窗口和物理，但会把 SVG DOM、CSS/WAAPI 与未来 Web 内容工作流变成二等公民，不符合本项目优先方向。

## 4. 总体架构

```mermaid
flowchart LR
    OS[Windows / pointer / timers] --> Shell[Tauri shell]
    Shell -->|typed native events| Bus[Event bus]
    DOM[DOM pointer events] --> Gesture[Gesture recognizer]
    Gesture -->|semantic events| Bus
    Future[Optional brain adapter] -->|external intent| Bus
    Bus --> Arbiter[Intent arbiter]
    Arbiter --> Machine[XState behavior machine]
    Machine --> Anim[Animation director]
    Machine --> Physics[Limb + motion physics]
    Machine --> Effects[Effect service]
    Anim --> Rig[Inline SVG rig]
    Physics --> Rig
    Effects --> FX[SVG use pool / optional canvas]
    Machine -->|window command| Shell
```

### 4.1 进程与信任边界

**Tauri shell**

- 创建一个透明、无边框、置顶、跳过任务栏的窗口。
- 保存/恢复窗口位置和用户设置。
- 提供受限命令：移动窗口、读取显示器工作区、切换穿透、退出、可选开机启动。
- Phase 1 若需要，加入 Windows 专用命中测试模块；不在 Rust 中写角色行为。
- 外部 AI 接口默认不存在；以后以 adapter 加入，任何远程数据先验证再转成内部事件。

**Web renderer**

- 内联加载 SVG，使 `body/face/arm_left/...` 保持 DOM 可寻址。
- 手势、状态机、行为注册、动画、物理和粒子彼此通过类型化接口通信。
- 不直接访问 Node API；Tauri capability 只开放实际需要的命令。

### 4.2 事件规范

所有输入先归一化为不可变事件：

```ts
type PetEvent = {
  id: string;
  type: string;                // 例如 gesture.drag.move
  at: number;                  // performance.timeOrigin + performance.now()
  source: 'pointer' | 'timer' | 'shell' | 'brain';
  payload: unknown;            // 由 type 对应的 schema 收窄
};
```

约束：

- 事件名使用 `domain.action.phase`，例如 `gesture.press.start`、`motion.landed`、`behavior.clip.done`。
- renderer 内统一使用 CSS 像素；跨 shell 边界明确物理像素、缩放因子和显示器坐标。
- 速度统一为 CSS px/s，时长统一为 ms，角度统一为 rad。
- 随机行为使用可注入的 seeded RNG；状态机测试不能依赖 `Math.random()`。
- 原始 `pointermove` 可被合并；状态转换事件不可丢弃。

## 5. 模块职责

| 模块 | 只负责 | 不负责 |
|---|---|---|
| `shell/window` | 窗口、显示器、穿透、持久位置 | 角色状态和动画 |
| `input/gesture` | pointer 序列 → tap/double/long/drag/fling/combo | 选择反应 |
| `core/events` | 类型、schema、事件分发 | 业务分支 |
| `behavior/machine` | 合法状态与转移 | DOM 操作 |
| `behavior/scheduler` | idle 候选、权重、冷却、打断优先级 | 播放动画 |
| `behavior/registry` | 行为定义与插件注册 | 全局 mega-switch |
| `animation/director` | clip、channel、混合、取消、完成事件 | 决定下一行为 |
| `physics/limbs` | 四肢弹簧、余摆、sleep | 角色业务状态 |
| `physics/motion` | fling、重力、落地、屏幕边界 | 手势分类 |
| `render/rig` | SVG part 解析、transform 应用 | 状态选择 |
| `effects` | 粒子池、发射器、生命周期 | CUT 结果判定 |
| `assets` | manifest/rig/clip 加载与校验 | 随机行为 |
| `integrations` | 可选外部状态 → 受控 intent | 直接改 DOM/状态 |

## 6. 模块化行为模型

行为不是散落的 `if/else`，而是注册项：

```ts
interface BehaviorDefinition {
  id: string;
  priority: number;
  cooldownMs: number;
  canStart(snapshot: PetSnapshot, intent: Intent): boolean;
  createActor(input: BehaviorInput): BehaviorActorLogic;
}
```

每个行为目录提供自己的 machine fragment/actor、animation clip 引用、音效或 effect 请求和测试。中央 orchestrator 只做优先级、合法性、打断与生命周期管理；它不知道 `inspect` 使用哪把放大镜，也不知道 `greenStone` 发多少碎屑。

优先级从高到低：生命周期/错误恢复 → 用户正在拖拽 → fling/落地 → 直接点击反应 → 外部显式 intent → 剧情序列 → idle 调度。低优先级行为只能在高优先级行为释放占用的 channel 后开始。

## 7. 窗口和点击穿透方案

透明桌宠不能把“透明”当成“可穿透”。Phase 1 采用两层策略：

1. 窗口边界始终尽量贴合当前角色/摊位活动范围，避免一个全屏透明 WebView。
2. renderer 每帧只在几何变化时发布简化 hit regions（圆、胶囊、矩形或多边形），而不是传 alpha bitmap。
3. shell 根据全局光标位置与 hit regions 切换窗口级 ignore，或在 Windows 插件中处理等价的命中逻辑。
4. 拖拽开始后锁定交互，直到 release/cancel；不能因为指针瞬间离开视觉轮廓而丢失拖拽。
5. hit region 坐标经过 DPR、窗口位置和多显示器缩放转换。

如果该策略在验收矩阵中产生黑底、抖动、输入丢失或无法恢复交互，优先尝试一个小型 Win32 命中插件；仍不稳定则按 Phase 1 gate 切换 Electron，而不是把不确定性带入动画阶段。

## 8. 渲染、动画、物理和效果

- 角色与可交互道具用**内联 SVG DOM**。`<img src="...svg">` 只允许用于完全静态且不需操纵的装饰。
- `transform` 由嵌套 group 分层：窗口/场景 transform → body root → part pivot → animation transform → physics transform。
- 首轮实现使用 GSAP 作为可取消 clip 的 timeline backend：`AnimationDirector` 统一创建唯一 active timeline，`JointController` 负责受控 joint 的 kill/reset；后续正式状态机仍通过窄接口调用 director。
- channel owner 的正式键为 `(part, layer)`。`layer` 只有 `animation` 和 `physics`；每个键同时只有一个 owner。逻辑 channel 是 `locomotion`、`body`、`face`、`arm_left`、`arm_right`、`leg_left`、`leg_right`、`prop`、`effect`。
- 组合顺序固定为 `scene × rootMotion × partSlot × animationTransform × physicsTransform × visualGeometry`。普通 clip 只写 animation layer；limb solver 只写四肢 physics layer。
- 拖拽开始会先取消占用冲突四肢 animation layer 的低优先级行为，再由物理 owner 接管对应 physics layer；脸、非冲突道具和点击表情仍可独立播放。
- 少量石屑优先使用预创建的 SVG `<symbol>/<use>` 池。只有性能证据显示 DOM 粒子成为瓶颈时，才把纯视觉粒子换成透明 canvas。

物理固定步长已验证基线：`1/120 s`，每帧最多 6 个 step，输入 frame delta 上限 50 ms；弱设备降到 `1/60 s` 仍须另行实测。若达到 step 上限，显式丢弃剩余 time debt，只保留一个 step 内的 accumulator，避免 spiral of death。pointer 速度由带时间戳的真实样本计算，不从被丢弃的模拟时间反推。渲染插值仍留到正式 Phase 4。详细方案见 [ASSET_SPEC.md](ASSET_SPEC.md) 和 [STATE_MACHINE.md](STATE_MACHINE.md)。

## 9. 建议目录结构

```text
flork/
├─ docs/
│  ├─ ARCHITECTURE.md
│  ├─ ROADMAP.md
│  ├─ ASSET_SPEC.md
│  └─ STATE_MACHINE.md
├─ references/
│  └─ AI-Live-Overflow/          # 只作研究证据，不参与构建
├─ assets-source/                # 美术原稿，保留 Inkscape 信息
│  ├─ flork/
│  ├─ stall/
│  ├─ stones/
│  ├─ tools/
│  └─ particles/
├─ public/assets/                # 构建期导出的 runtime SVG + manifest
│  ├─ rigs/
│  ├─ props/
│  ├─ stones/
│  ├─ particles/
│  └─ manifests/
├─ src/
│  ├─ app/
│  ├─ core/events/
│  ├─ input/gesture/
│  ├─ behavior/
│  │  ├─ machine/
│  │  ├─ scheduler/
│  │  ├─ registry/
│  │  └─ behaviors/
│  │     ├─ idle/
│  │     ├─ roam/
│  │     ├─ sleep/
│  │     ├─ stall/
│  │     ├─ inspect/
│  │     ├─ grind/
│  │     ├─ cut/
│  │     └─ reactions/
│  ├─ animation/
│  ├─ physics/
│  │  ├─ body/
│  │  ├─ limbs/
│  │  └─ shared/
│  ├─ render/rig/
│  ├─ shell/window/
│  ├─ devtools/physics-tuning/   # 仅开发环境
│  ├─ effects/
│  ├─ assets/
│  ├─ integrations/
│  └─ config/
├─ src-tauri/
│  └─ src/
│     ├─ window/
│     ├─ hit_test/
│     ├─ persistence/
│     └─ commands/
└─ tests/
   ├─ state-machine/
   ├─ gesture/
   ├─ physics/
   └─ smoke/
```

原始中文素材目录未移动或重命名。Prototype Consolidation 已把 `老板本体/flork.svg` 字节一致地复制到 `assets-source/flork/flork_master.svg`，并生成当前 runtime rig；Phase 2 仍需补齐可重复转换和全量校验流程。

## 10. 性能与稳定性预算

- 单窗口、单 WebView2 environment；不为气泡、摊位或粒子创建额外 WebView。
- 空闲时无持续物理 step；静止肢体进入 sleep，粒子池无活动时停止 RAF。
- pointer move 只保留最新目标和短样本队列，不把每个 move 变成状态机事件。
- 所有行为计时使用 monotonic clock；系统睡眠恢复后丢弃过大的时间债。
- 目标基线由 Phase 1/11 实测确定；在没有测量前不承诺固定 RAM 数字。
- 默认离线、无遥测、无外部网络。Phase 10 的 AI/外部状态联动必须可关闭，并独立于本地行为。

## 11. 已知风险与决策门

| 风险 | 何时解决 | 通过标准 |
|---|---|---|
| 实时四肢物理僵硬、缺少玩偶感 | **已通过** | 用户已确认核心手感合格，Soft 为默认基线 |
| Tauri 透明 + 置顶 + 动态穿透在特定 Win10/GPU 黑底 | Phase 1 | 目标矩阵稳定运行并记录证据 |
| 高 DPI/多显示器坐标错误 | Phase 1/4 | 100/125/150% 缩放拖拽和命中正确 |
| 当前 SVG ID/图层不完全规范 | Phase 2 | runtime manifest 校验通过 |
| 动画与物理抢写同一 transform | Phase 2/4 | 分层 transform/channel 所有权测试通过 |
| 状态组合爆炸 | Phase 3 | 状态图、优先级和事件契约测试通过 |
| 通用物理库过重 | **已关闭当前风险** | 自写 damped spring 已通过手感验收并收编；暂不引入通用物理库 |
| 外部 AI 让本地宠物失效 | Phase 10 | 断网/未配置时全部本地行为仍可运行 |

## 12. 参考资料

### AI-Live-Overflow（固定提交）

- [README：大脑/身体分离与功能蓝图](https://github.com/Vael-KY/AI-Live-Overflow/blob/76a2664c862c83b95f3cf95de31c1b6669b4f6dc/README.md)
- [Overlay service 文档](https://github.com/Vael-KY/AI-Live-Overflow/blob/76a2664c862c83b95f3cf95de31c1b6669b4f6dc/docs/overlay-service.md)
- [Gesture system 文档：`dx/dy` 作用域与 fling 骨架](https://github.com/Vael-KY/AI-Live-Overflow/blob/76a2664c862c83b95f3cf95de31c1b6669b4f6dc/docs/gesture-system.md#L52-L79)
- [App detection 文档](https://github.com/Vael-KY/AI-Live-Overflow/blob/76a2664c862c83b95f3cf95de31c1b6669b4f6dc/docs/app-detection.md)
- [Screenshot detection 文档](https://github.com/Vael-KY/AI-Live-Overflow/blob/76a2664c862c83b95f3cf95de31c1b6669b4f6dc/docs/screenshot-detect.md)
- [Notification whispers 文档](https://github.com/Vael-KY/AI-Live-Overflow/blob/76a2664c862c83b95f3cf95de31c1b6669b4f6dc/docs/notification-whispers.md)
- [Supabase sync 文档](https://github.com/Vael-KY/AI-Live-Overflow/blob/76a2664c862c83b95f3cf95de31c1b6669b4f6dc/docs/supabase-sync.md)
- [CI/CD 文档](https://github.com/Vael-KY/AI-Live-Overflow/blob/76a2664c862c83b95f3cf95de31c1b6669b4f6dc/docs/ci-cd.md)
- [唯一 Kotlin 示例：加载缺失的 `pet.html`](https://github.com/Vael-KY/AI-Live-Overflow/blob/76a2664c862c83b95f3cf95de31c1b6669b4f6dc/examples/ExampleOverlayService.kt#L59-L70)
- [唯一 Kotlin 示例：实际手势实现范围](https://github.com/Vael-KY/AI-Live-Overflow/blob/76a2664c862c83b95f3cf95de31c1b6669b4f6dc/examples/ExampleOverlayService.kt#L76-L144)

### 选型与实现约束

- [Tauri 2 configuration](https://v2.tauri.app/reference/config/)
- [Tauri 2 Window API](https://v2.tauri.app/reference/javascript/api/namespacewindow/)
- [Tauri Windows installer / WebView2 install modes](https://v2.tauri.app/distribute/windows-installer/)
- [Tauri issue #13070：透明区域 hitbox + ignore cursor 方案](https://github.com/tauri-apps/tauri/issues/13070)
- [Tauri issue #15947：Windows 透明/穿透黑底报告](https://github.com/tauri-apps/tauri/issues/15947)
- [Electron BrowserWindow API](https://www.electronjs.org/docs/latest/api/browser-window)
- [Electron custom window interactions](https://www.electronjs.org/docs/latest/tutorial/custom-window-interactions)
- [Microsoft WebView2 process model](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/process-model)
- [Microsoft WebView2 performance guidance](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/performance)
- [Microsoft：WinUI 3 WebView2 的透明背景限制](https://learn.microsoft.com/en-us/microsoft-edge/webview2/platforms/winui3-windows-app-sdk)
- [XState v5 documentation](https://stately.ai/docs/xstate)
- [XState modular state configs](https://stately.ai/docs/machines#modularizing-states)
