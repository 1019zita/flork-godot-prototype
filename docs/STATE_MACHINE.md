# FlorkPet 状态机设计

> 状态：Phase 0 设计基线；Prototype 物理已收编，正式 Phase 3 状态机尚未开始。
> 实现建议：XState v5 + TypeScript；状态图负责合法性和编排，动画/物理/粒子由 actor/service 执行。

## 1. 设计目标

- 一个输入只先变成事件，不直接操纵动画。
- 用户交互可以可靠打断自主行为。
- 拖拽、fling、赌石流程和表情可以组合，但不会同时争抢同一 animation channel。
- 新行为通过注册 actor/state fragment 增加，不修改一个巨大的 `main.js` 或 `switch`。
- 随机和时间可注入，使测试可重现。
- 无 AI、断网或外部 adapter 失败时，本地状态机完整运行。

### 1.1 Prototype P 的状态机例外

Prototype P 是正式状态机之前的体验验证路径，不要求引入 XState、behavior registry、intent arbiter 或完整 gesture actor。它可以用最小控制器完成：

```text
pointer.down  → drag.start  → physics.wake
pointer.move  → drag.target
pointer.up    → drag.release
settled       → physics.sleep
parameter UI  → physics.parameters.changed / reset / preset
```

例外不允许跨越模块边界：drag input 只产生目标与 release samples，limb physics 只消费连续输入并输出 transform/sleep 状态，rig 只解析和应用 SVG 部件，shell 只管理窗口。`main.ts` 仅装配这些模块，不承载手势或物理算法。

Prototype P 的最小事件名不是正式协议，也不宣称 Phase 3 已完成。当前已收编 `DragPointerController`、`PointerVelocitySampler`、body/limb solver 和 dev-only tuning panel；它们仍由最小 app controller 装配。Phase 3 建立正式协议，Phase 4 再接入 gesture actor、orchestrator、channel owner、fling/落下与错误恢复。

## 2. 事件流

```mermaid
flowchart TD
    P[pointer / timer / shell / brain] --> N[normalize event]
    N --> G[gesture actor]
    G --> I[intent arbiter]
    I --> M[pet orchestrator]
    M --> B[behavior actor]
    M --> A[animation director]
    M --> PH[physics actors]
    M --> E[effect service]
    A -->|animation.done/cancelled| M
    PH -->|motion.landed/settled| M
    B -->|behavior.done/failed| M
```

只有 gesture actor 读取原始 pointer 序列；只有 shell adapter 读取 Windows 事件；只有 orchestrator 改变顶层状态。

## 3. 事件分类

### 3.1 原始输入事件

```text
pointer.down
pointer.move
pointer.up
pointer.cancel
clock.idle_tick
shell.display_changed
shell.resume
brain.intent_received          # Phase 10，可选
```

这些事件不能直接选择角色反应。

### 3.2 语义手势事件

```text
gesture.tap.pending
gesture.tap
gesture.double_tap
gesture.long_press
gesture.poke_combo             { count, tier }
gesture.drag.start
gesture.drag.move              { point, velocity }
gesture.drag.end               { point, velocity }
gesture.fling                  { velocity }
gesture.drag.cancel
gesture.shake_energy           { value, crossedThreshold }
```

### 3.3 行为/表现事件

```text
intent.request                 { behaviorId, priority, source }
behavior.started
behavior.done
behavior.failed
behavior.cancelled
animation.marker
animation.done
animation.cancelled
motion.landed
motion.settled
effect.emit
idle.level_changed
result.resolved                { kind, variant }
```

## 4. 手势识别 actor

手势 actor 与角色行为状态分离。它只持有 pointer 会话和短期点击历史。

```mermaid
stateDiagram-v2
    [*] --> ready
    ready --> pressed: pointer.down
    pressed --> dragging: move > threshold
    pressed --> longPressed: hold >= longPressMs
    pressed --> awaitingSecondTap: pointer.up before threshold
    awaitingSecondTap --> pressedSecond: pointer.down within doubleTapMs
    awaitingSecondTap --> ready: doubleTap timer / emit tap
    pressedSecond --> ready: pointer.up / emit double_tap
    pressedSecond --> dragging: move > threshold
    dragging --> ready: pointer.up / drag.end or fling
    dragging --> ready: pointer.cancel / drag.cancel
    longPressed --> ready: pointer.up or cancel
```

### 4.1 判定规则

- 初始建议：移动阈值 10 CSS px、双击窗口 300 ms、长按 600 ms；最终按 DPI/试用调校并放入配置。
- 第一击 release 后进入 `awaitingSecondTap`。若第二击在窗口内成立，取消 pending tap 并只发 `double_tap`；否则超时后发 `tap`。
- 长按 timer 在移动超过阈值时取消；长按已经触发后 release 不再发 tap。
- drag 开始后锁定 pointer capture，直到 up/cancel。
- fling 不能用总位移冒充速度。保存最近约 80–120 ms pointer samples，用加权斜率估算 px/s，过滤单个异常点并 clamp。
- 只有 drag end 速度超过阈值且有效样本足够时发 fling；否则发普通 drag end。
- shake energy 由短窗口内加速度和方向反转累积，持续衰减；它是连续信号，不是新的顶层状态。

### 4.2 连击

`tap` 被确认后进入 rolling combo counter：

- 默认窗口：2 秒。
- 默认 tier：3、5、8 次。
- tier 触发后记录已触发等级，同一窗口不重复触发低等级。
- double tap、long press、drag 不计普通 poke，除非以后行为配置明确声明。
- combo 只发送 `gesture.poke_combo`，由 reaction behavior 决定具体表情。

## 5. 顶层 orchestrator

顶层使用层级状态，而不是把每种组合展开成一张笛卡尔积状态表。

```mermaid
stateDiagram-v2
    [*] --> booting
    booting --> active: assets.ready
    booting --> faulted: assets.failed

    state active {
      [*] --> available
      available --> userControlled: gesture.drag.start
      userControlled --> airborne: gesture.fling
      userControlled --> recovery: gesture.drag.end
      airborne --> recovery: motion.landed
      recovery --> available: motion.settled

      state available {
        [*] --> free
        free --> reaction: tap/double/long/combo intent
        free --> autonomous: scheduler intent
        free --> stall: stall intent
        free --> sleeping: sleep intent
        reaction --> free: behavior.done
        autonomous --> free: behavior.done
        sleeping --> waking: interrupt
        waking --> free: behavior.done
        stall --> free: stall exit
      }
    }

    active --> suspended: shell.suspend
    suspended --> active: shell.resume
    active --> faulted: unrecoverable error
    faulted --> active: recovery succeeded
```

说明：

- `userControlled`、`airborne` 和 `recovery` 是最高表现占用状态，会暂停/取消低优先级 autonomous actor。
- `stall` 自己是复合状态，见第 8 节。
- tap reaction 不必停止 limb 余摆，但 animation director 会按 channel owner 解决冲突。
- `faulted` 显示最小可恢复形态，允许退出和重载资产；不进入随机行为。

## 6. Context：数据与状态分开

离散状态放 state node；连续数据放 context：

```ts
interface PetContext {
  idleSince: number;
  idleLevel: 0 | 1 | 2 | 3 | 4;
  recentBehaviors: Array<{ id: string; endedAt: number }>;
  cooldowns: Record<string, number>;
  activeBehaviorId?: string;
  activeChannels: Record<AnimationChannel, string>;
  combo: { count: number; expiresAt: number; highestTier: number };
  window: { x: number; y: number; displayId: string };
  pointer?: { id: number; x: number; y: number };
  motion: { vx: number; vy: number; grounded: boolean };
  stall?: { stoneId: string; lastResult?: StoneResult };
  rngSeed: number;
}
```

不应把这些信息做成状态节点：精确位置、速度、粒子数量、当前 SVG matrix、每条肢体 tip 坐标。它们属于 physics/render service。

## 7. Intent 仲裁

所有行为请求先变成 `Intent`：

```ts
interface Intent {
  id: string;
  behaviorId: string;
  source: 'user' | 'system' | 'idle' | 'brain';
  priority: number;
  createdAt: number;
  expiresAt?: number;
  interruptPolicy: 'never' | 'lower' | 'always';
  payload?: unknown;
}
```

优先级建议：

| 级别 | 类型 | 例子 |
|---:|---|---|
| 100 | 生命周期/安全 | shutdown、asset fault、display recovery |
| 90 | 用户直接控制 | drag、fling、cancel |
| 80 | 用户反应 | long press、double tap、poke combo、tap |
| 70 | 必须完成的恢复 | land、settle、wake |
| 60 | 明确外部 intent | Phase 10 的白名单请求 |
| 40 | 赌石序列内部步骤 | inspect→cut→reveal |
| 20 | 自主行为 | roam、stall、sleep |
| 10 | 装饰行为 | blink、ambient look |

仲裁规则：

1. `canStart(snapshot, intent)` 由行为自己声明前置条件。
2. 冷却、资源可用性、channel 冲突和当前状态必须同时通过。
3. 更高优先级可按当前 actor 的 interrupt policy 中断；同优先级默认排队或拒绝，不隐式覆盖。
4. 过期 intent 丢弃并记录原因。
5. state exit 必须先 cancel invoked actor，再释放 channel 和道具 slot。

代码中仍会有 guard 条件，但不会有一个中央函数枚举所有行为组合。模块化来自“注册 + actor 生命周期 + 命名 guard/action”，不是完全消灭条件判断。

## 8. 赌石摊子状态机

```mermaid
stateDiagram-v2
    [*] --> setup
    setup --> stallIdle: animation.done
    stallIdle --> inspect: choose inspect
    stallIdle --> grind: choose grind
    stallIdle --> cut: choose cut
    inspect --> stallIdle: behavior.done
    grind --> stallIdle: behavior.done
    cut --> resolving: cut marker
    resolving --> revealBad: result.resolved(bad_stone)
    resolving --> revealGreen: result.resolved(green_stone)
    revealBad --> reactBad: animation.done
    revealGreen --> reactGreen: animation.done
    reactBad --> stallIdle: behavior.done
    reactGreen --> stallIdle: behavior.done
    stallIdle --> teardown: exit requested
    teardown --> [*]: animation.done
```

约束：

- `result resolver` 是纯函数/注入 service；动画层不得随机决定结果。
- CUT clip 在 marker 处请求 resolve，避免结果过早显示；marker 超时有安全 fallback。
- reveal 与 reaction 分开，方便同一结果复用多种老板反应。
- 任一子状态被 drag 中断时执行统一 cleanup：取消 clip、卸下工具、保存/丢弃当前 stone 的规则必须显式定义。
- Phase 7 默认用户拖拽会退出当前赌石动作并回到安全 `stallIdle`；不做复杂断点续播，除非后来有明确需求。

### 8.1 行为定义例

```ts
export const inspectBehavior: BehaviorDefinition = {
  id: 'stall.inspect',
  priority: 40,
  cooldownMs: 12_000,
  canStart: (s) => s.matches({ active: { available: { stall: 'stallIdle' } } }),
  createActor: (input) => inspectMachine.provide({
    actors: { playClip: input.animation.playActor }
  })
};
```

每个 `inspect/grind/cut/reaction` 放在独立目录，并暴露同一 `BehaviorDefinition`；registry 聚合，orchestrator 不 import 它们的 DOM 实现。

## 9. idle 递进与自主调度

idle level 表示“多久没有有效用户交互”，不是一个具体动画：

| Level | 默认时间范围（可配置） | 候选行为 |
|---:|---|---|
| 0 | 0–30 s | breathe、blink、small look |
| 1 | 30–90 s | look around、短小整理动作 |
| 2 | 90 s–4 min | short roam、支摊候选 |
| 3 | 4–8 min | yawn、drowsy、低频摊位动作 |
| 4 | >8 min | sleep |

这只是初始调参区间，不是研究结论。调度器在候选集合中应用：

```text
eligible = registered behaviors
  ∩ allowed idle level
  ∩ state guards
  ∩ available assets
  ∩ cooldown expired
  ∩ channels available

weight = baseWeight
       × contextModifier
       × repetitionPenalty
       × timeOfDayModifier(optional local-only)
```

- 最近连续两次的行为降低权重，避免肉眼可见重复。
- 无 eligible 行为时保持 breathe，不强行启动。
- tap/double/long/drag 会更新 `idleSince`；纯装饰 blink 不更新。
- 从 sleep 接到任何需要表现的 intent 时，先执行 `wake`；drag 可以立即抓取并将 wake 缩短为安全过渡。

## 10. 动画、物理和状态的边界

### 10.1 Animation director

状态机发送：

```ts
animation.play({
  requestId,
  clipId,
  owner: behaviorId,
  channels,
  completion: 'event'
});
```

director 返回 `animation.done`、`animation.cancelled` 或 `animation.failed`。状态机不等待 DOM 的匿名 callback，也不读取 CSS class 判断状态。

### 10.2 Channel 所有权

逻辑 channel：

```text
locomotion | body | face | arm_left | arm_right |
leg_left | leg_right | prop | effect
```

正式 owner key 是 `(channel, layer)`，其中 `layer = animation | physics`。每个 key 同时只能有一个 owner；申请冲突 key 时必须先按优先级拒绝或取消旧 owner。DOM transform 组合顺序固定为：

```text
scene × rootMotion × partSlot × animationTransform × physicsTransform × visualGeometry
```

- drag physics 获得四肢 `(limb, physics)`；body 位置由 `(locomotion, physics)` 的 motion actor 管理。
- reaction 可占 `(face, animation)` / `(body, animation)`，同时保留不冲突的 limb physics transform。
- CUT 可占 `(prop, animation)` 和手臂 animation keys；drag 抢占前必须 cancel CUT、清理 cutter、释放这些 keys，再启动 physics owner。
- effect channel 只控制 emitter，不阻塞主体动画。
- state exit 的 cleanup 必须验证 owner token，避免旧 actor 释放新 actor 已获得的 key。

### 10.3 Physics actor

收编状态：solver 与 pointer sampling 已是正式模块，但 Physics actor、XState 事件接线和 channel ownership 尚未实现。现有接口证明连续数据无需逐帧进入状态机，不构成 Phase 3/4 验收。

physics 接收连续 target 和 mode，不接收业务名字：

```text
physics.drag.start(anchor, pointer)
physics.drag.target(point, timestamp)
physics.drag.release(velocity)
physics.mode.set(relaxed | active | airborne)
```

它输出 transforms 与少量离散事件：`motion.landed`、`motion.settled`、`physics.sleeping`。每帧位置不经过 XState，避免事件洪水。

## 11. 肢体物理状态

每条 limb 保存：

```text
anchorLocal, restVector, tipPosition, previousTipPosition,
tipVelocity, springHz, dampingRatio, minLength, maxLength
```

固定步进：

```text
target = anchorWorld + rotated(restVector)
error = target - tipPosition
k = (2πf)^2 * mass
c = 2ζ√(k*mass)
acceleration = (k*error - c*velocity + gravity*mass) / mass
velocity = clamp(velocity + acceleration*dt)
tip = tip + velocity*dt
tip = softProjectLength(anchor, tip, minLength, maxLength)
```

- body 跟指针/窗口；limb anchor 跟 body；tip 因惯性延迟。
- 快速反向时 target 改变而 velocity 延续，形成甩动。
- 松手不清零 velocity，target 回归 rest pose，阻尼产生短暂余摆。
- 位置误差和速度同时低于阈值后 sleep。
- 已验证配置为 `dt=1/120 s`、输入 frame delta 上限 50 ms、每帧最多 6 steps。达到 6 steps 后显式丢弃剩余 time debt，只保留小于一个 dt 的 accumulator。这牺牲极端卡顿期间的物理时间连续性，换取不会 spiral of death；pointer release 速度仍从 120 ms 内最多 12 个真实时间戳样本估算并 clamp 到 650 units/s。插值渲染、窗口位移和碰地属于正式 Phase 4。

### 为什么先不用 Verlet/完整 ragdoll

单段四肢只需视觉延迟、重力和余摆，阻尼弹簧参数最少且可解释。Verlet + distance constraints 适合多段软肢体；简化 ragdoll/Matter.js/Planck.js 适合碰撞、关节限位、摩擦、反弹和多动态物体。只有这些需求真实出现，才通过 `LimbPhysicsAdapter` 替换实现。

## 12. 快速晃动与粒子

shake detector 从 motion samples 计算：

```text
energy += |acceleration| * dt
energy += directionReversalBonus
energy *= exp(-decay * dt)
```

- 超过阈值只请求 `effect.emit(shake_pebbles)`，不切换顶层状态。
- emitter 自己执行 cooldown、burst 随机、全局粒子上限和回收。
- 粒子初速度 = body velocity 的一部分 + emitter 随机速度。
- 粒子不会影响 limb、窗口碰撞或开石结果。

## 13. 错误、超时与恢复

每个 invoked behavior 必须有：

- 正常 `done`。
- 外部 `cancel`。
- 超时 `failed(timeout)`。
- `finally` cleanup：release channels、cancel animations、remove props、clear timers。

恢复策略：

| 错误 | 恢复 |
|---|---|
| clip/asset 缺失 | 取消当前行为，回到 safe idle，开发环境显式报错 |
| physics 非有限值 | 重置为 rest pose，记录 fault，不继续传播 NaN |
| 窗口出屏 | clamp 到最近显示器工作区 |
| shell resume 时间跳跃 | 清空 time debt，重置 pointer session，保留安全状态 |
| behavior 超时 | cleanup 后回到调用者定义的 recovery state |
| 外部 intent 非法/过期 | 拒绝，不改变本地状态 |

## 14. 持久化边界

可以持久化：窗口位置、用户设置、是否置顶、音量/行为开关、最近使用的显示器、schema 版本。

默认不持久化：当前 pointer、半途 animation、肢体速度、活粒子、未完成 CUT 的临时状态、状态机 actor snapshot。异常退出后从 safe idle 启动，避免恢复到不可验证的组合状态。

## 15. 测试策略

### 15.1 Gesture

- fake clock 覆盖 tap/double/long 边界前后 1 ms。
- pointer cancel、丢失 release、多 pointer、超过阈值又返回原点。
- 加权速度估计与异常样本 clamp。

### 15.2 State machine

- 对每个注册行为验证 canStart、done、cancel、timeout 和 cleanup。
- 模型测试遍历关键转移，断言没有死状态和不可释放 channel。
- fixed seed 验证 idle 选择和 stone result 可重现。

### 15.3 Physics

当前 Consolidation 自动覆盖：finite-number guard、最大 limb length/speed、release residual motion、sleep/wake，以及同一线性 pointer 轨迹在 30/60/120 FPS 下的速度估计一致性。快速反向、frame spike、渲染插值和状态机中断仍由 Phase 4 补齐。

- 同一输入轨迹在不同 render FPS 下近似一致。
- NaN/Infinity guard、最大速度/长度、sleep/wake。
- 快速反向、release 余摆、frame spike 与 max steps。

### 15.4 集成

- 用户在 sleep、stall inspect、CUT reveal、idle roam 中开始拖拽。
- 最小化/恢复、显示器拔插、DPI 改变时 pointer session 安全取消。
- 连续反复交互后 actor、timer、animation、DOM 粒子数量回到基线。

## 16. 最小事件到表现示例

```text
pointer samples
→ gesture.fling { velocity }
→ arbiter accepts priority 90 intent
→ orchestrator: userControlled → airborne
→ motion actor receives release velocity
→ limb actor mode = airborne
→ shake energy crosses threshold
→ effect.emit(shake_pebbles)
→ motion.landed
→ recovery animation
→ motion.settled
→ safe available/free
```

```text
clock.idle_tick
→ scheduler selects stall.open
→ orchestrator: free → stall.setup
→ animation.done
→ stallIdle selects cut
→ CUT marker requests result resolver
→ result.resolved(green_stone)
→ revealGreen → reactGreen
→ behavior.done
→ stallIdle
```

这两条链路体现核心约束：输入不直接播动画，结果不由表现层决定，粒子不膨胀为业务状态，模块通过事件和 actor 生命周期组合。

## 17. 参考

- [XState v5：状态机、statecharts 和 actor](https://stately.ai/docs/xstate)
- [XState machine implementations 与模块化 state config](https://stately.ai/docs/machines)
- [Matter.js Engine（如未来需要通用求解器）](https://brm.io/matter-js/docs/classes/Engine.html)
- [Matter.js Constraint](https://brm.io/matter-js/docs/classes/Constraint.html)
- [Box2D simulation / fixed timestep](https://box2d.org/documentation/md_simulation.html)
- [Jakobsen, Advanced Character Physics（Verlet + constraints）](https://www.cs.cmu.edu/afs/cs/academic/class/15462-s13/www/lec_slides/Jakobsen.pdf)
- [Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/)
