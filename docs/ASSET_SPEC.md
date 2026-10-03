# FlorkPet 资源规范

> 状态：Phase 0 设计基线；Prototype P runtime rig 与正式 manifest 已收编，完整转换 pipeline 仍留在 Phase 2。

## 1. 目标

资源必须满足三个条件：

1. Flork 的 body、face、左右手、左右腿是可独立寻址、独立变换的 SVG DOM 对象。
2. 摊位、石头、工具和粒子是独立资源，可由行为组合，而不是烘焙进整张角色图。
3. 美术原稿可以继续在 Inkscape 等工具中编辑；运行时文件经过规范化和自动校验。

## 2. 当前素材盘点（2026-10-02）

当前工作区除参考仓库外共有 7 个文件，全部为静态 SVG；没有 PNG/JPG/GIF/WebP，没有内嵌 `<animate>`、脚本、视频、位图或 `foreignObject`。

| 当前位置 | 文件 | 当前情况 | 计划映射 |
|---|---|---|---|
| `老板本体/` | `flork.svg` | 512×512；`viewBox 0 0 135.46667 135.46667`；已有 BODY/FACE/左右手/左右腿图层 | `assets-source/flork/flork_master.svg` |
| `走动/` | `00.svg`–`03.svg` | 4 个同尺寸静态帧；`00.svg` 与 `02.svg` 内容完全相同；内部 docname 编号不一致 | 只作姿势参考或 clip 输入，不直接按文件名当真 |
| `摊位/` | `桌子.svg` | 600×800；`viewBox 0 0 122.96271 163.95029` | `assets-source/stall/table.svg` |
| `工具/` | `小石.svg` | 30×30；语义是石头而非工具 | `assets-source/stones/pebble_01.svg` |
| `检查原石/` | 空 | 尚无放大镜/观察动作资产 | 后续 `tools/magnifier.svg` 等 |
| `磨石头/` | 空 | 尚无 grinder 资产 | 后续 `tools/grinder.svg` |
| `切石头/` | 空 | 尚无 cutter 资产 | 后续 `tools/cutter.svg` |
| `粒子/` | 空 | 尚无粒子资产 | 后续 `particles/*.svg` |
| `拖动晃晃/` | 空 | 不需要 dragged 帧；由实时物理生成 | 不建立预制 dragged 序列 |

`flork.svg` 当前图层名称：`01_BODY`、`02_FACE`、`03_ARM_L`、`04_ARM_R`、`05_LEG_L`、`06_LEG_R`、`07_PROPS`、`08_EFFECTS`、`00_GUIDES`。Phase 2 可以利用它们做一次性映射，但 runtime ID 必须改为稳定、语义化、与编辑器排序无关的名字。

## 3. 源资源与运行时资源

```text
assets-source/                       # 人工编辑，保留 Inkscape 元数据
├─ flork/flork_master.svg
├─ stall/table.svg
├─ stones/
├─ tools/
└─ particles/

public/assets/                       # 构建输入，由导出/校验流程产生
├─ rigs/flork.svg
├─ props/stall_table.svg
├─ props/magnifier.svg
├─ props/grinder.svg
├─ props/cutter.svg
├─ stones/raw_stone_*.svg
├─ stones/pebble_*.svg
├─ particles/jade_chip.svg
└─ manifests/
   ├─ assets.json
   ├─ flork.rig.json
   ├─ stall.scene.json
   ├─ stones.json
   └─ particles.json
```

规则：

- `assets-source` 是美术事实来源；`public/assets` 是运行时事实来源。
- 运行时转换不得回写源文件。
- 构建产物可重建，不在转换中加入手工不可追溯修改。
- 文件名只使用小写 ASCII、数字和下划线；语义 ID 使用 `snake_case`。

### 3.1 Prototype P 的临时映射例外

该例外已于 2026-10-03 关闭：临时 TypeScript manifest 与 `prototype/physics-feel/public/runtime` 已删除。原始 SVG 字节一致复制为 `assets-source/flork/flork_master.svg`，规范化 runtime 位于 `public/assets/rigs/flork.svg`，正式数据位于 `public/assets/manifests/flork.rig.json`，schema 位于 `schemas/rig-manifest.schema.json`。源 SHA-256 为 `2E9FDFBFF6E96869A2E1BC4700FB71F1B99AE406D882F6B8020BF020FA69B7FA`。

以下文字保留为当时允许范围；不再是当前运行路径。

Prototype P 可以在 `prototype/physics-feel/public/runtime/flork.prototype.svg` 保存 `老板本体/flork.svg` 的原型副本，并用简化 manifest 建立以下映射：

```text
01_BODY  → body
02_FACE  → face
03_ARM_L → arm_left
04_ARM_R → arm_right
05_LEG_L → leg_left
06_LEG_R → leg_right
```

原型 loader 可以按现有 `inkscape:label` 定位图层，或只在 runtime 副本中补充临时语义 ID；两种方式都不得回写、移动或重命名源 SVG。开始和结束 Prototype P 时记录源文件 hash，验收要求 hash 不变。

该简化 manifest 只需要 `sourceLabel/elementId`、`anchorLocal`、`restVector/restLength`、`minLength/maxLength` 与最小 physics 参数。它不替代本文件第 6 节的正式 rig manifest，也不允许绕过 Phase 2 的 ID 清理、pivot/socket 标定、schema 校验和可重复导出。Prototype P 完成后，临时 SVG 和 manifest 均按 `收编 / 重写 / 丢弃` 记录处置。

## 4. SVG 通用规范

### 4.1 必须满足

- 必须有精确 `viewBox`；不依赖固定像素宽高参与布局。
- 根背景透明，不绘制整幅透明矩形。
- 所有需要操纵的 group/path 有稳定、唯一 ID。
- 同一文档及合并后的 scene 中 ID 不冲突。运行时 ID 使用资源前缀，例如 `flork__arm_left`、`stall__table`。
- 不内嵌 JavaScript、事件 handler、远程 URL、字体、视频或 `foreignObject`。
- 不用 `<image>` 嵌入位图来替代可编辑角色部件。
- 不让 CSS class 名承担业务含义；状态机引用 manifest 中的 part/slot/clip ID。
- path 的视觉样式应使用 SVG presentation attributes 或局部 class；不得污染全局页面样式。
- 所有 `transform` 的基准在导出时规范化，避免编辑器生成多层未知矩阵。

### 4.2 可以保留在源文件、应从 runtime 剥离

- Inkscape/Sodipodi 命名空间与工作区元数据。
- guides、网格、隐藏草稿、编辑器 docname。
- 无用 defs、空 group、未引用 clipPath/mask/filter。
- 与 runtime ID 无关的自动编号。

### 4.3 内联方式

角色和交互道具必须以内联 SVG 插入 DOM；不能使用 `<img>`，否则无法直接寻址内部部件。粒子模板可定义为 `<symbol>`，通过预分配的 `<use>` 节点复用。

## 5. Flork rig 结构

runtime SVG 的语义结构：

```xml
<svg id="flork__rig" viewBox="0 0 135.46667 135.46667">
  <g id="flork__root">
    <g id="flork__body_space">
      <g id="flork__leg_left_pivot"><g id="flork__leg_left" /></g>
      <g id="flork__leg_right_pivot"><g id="flork__leg_right" /></g>
      <g id="flork__body" />
      <g id="flork__arm_left_pivot"><g id="flork__arm_left" /></g>
      <g id="flork__arm_right_pivot"><g id="flork__arm_right" /></g>
      <g id="flork__face" />
      <g id="flork__prop_slots" />
      <g id="flork__effect_slots" />
    </g>
  </g>
</svg>
```

这是语义层级，不要求重画 path。关键是 pivot wrapper 与 visual group 分离：animation 写 animation wrapper，physics 写 physics wrapper，二者不可同时覆盖同一个 `transform` 属性。

建议实际 transform stack：

```text
part_slot
└─ animation_transform
   └─ physics_transform
      └─ visual_paths
```

## 6. Rig manifest

锚点、长度和物理参数放在独立 JSON，不藏在 SVG path 或代码常量中。

当前 manifest 已实测写入四条 limb 的 `elementId`、`physicsElementId`、`anchorId`、`anchorLocal`、`restTipLocal`、`minLengthRatio`，并集中包含 Soft 参数、fixed step、sleep、torso limits 和 pointer sampling。body/head 的运行时分离通过两个 clip wrapper 完成：`flork__torso` 接受轻微弹簧形变，`flork__head` 与 face 保持刚性。完整数值以 `public/assets/manifests/flork.rig.json` 为准，避免在文档复制第二份运行时事实。

```json
{
  "schemaVersion": 1,
  "id": "flork",
  "svg": "../rigs/flork.svg",
  "viewBox": [0, 0, 135.46667, 135.46667],
  "rootPart": "body",
  "parts": {
    "body": { "elementId": "flork__body" },
    "face": { "elementId": "flork__face" },
    "arm_left": {
      "elementId": "flork__arm_left",
      "anchorLocal": [37.0, 63.0],
      "restAngle": 0.7,
      "restLength": 29.0,
      "minLength": 22.0,
      "maxLength": 38.0,
      "dragHitRadius": 4.0,
      "springHz": 6.0,
      "dampingRatio": 0.95,
      "mass": 1.0,
      "maxSpeed": 900.0,
      "maxForce": 22000.0
    }
  },
  "sockets": {
    "hand_left": { "part": "arm_left", "local": [0, 28] },
    "hand_right": { "part": "arm_right", "local": [0, 28] },
    "face_center": { "part": "face", "local": [0, 0] },
    "pebble_emitter": { "part": "body", "local": [18, 30] }
  },
  "hitRegions": [
    { "id": "body", "shape": "ellipse", "center": [67, 67], "radius": [28, 36] }
  ]
}
```

上例保留为未来字段示例，不是当前 manifest 的镜像。当前四肢 anchors、rest tips 和 Soft physics 已由 Prototype P 可视化调参与人工手感验证确认；Phase 2 仍须建立可重复导出、schema 自动校验和未来 socket/道具字段。

### 6.1 部件字段

| 字段 | 含义 |
|---|---|
| `elementId` | runtime SVG 内唯一 ID |
| `anchorLocal` | 相对 body root 的关节锚点 |
| `restAngle` | 自然姿势角度（rad） |
| `restLength` | anchor 到肢体末端的自然长度 |
| `minLength/maxLength` | 软长度约束 |
| `dragHitRadius` | 选中该肢体的逻辑半径 |
| `springHz` | 弹簧自然频率，建议初始 4–8 Hz |
| `dampingRatio` | 阻尼比，建议初始 0.9–1.1 |
| `mass` | 视觉等效质量，默认 1 |
| `maxSpeed/maxForce` | 防止 pointer 瞬移造成数值爆炸 |

`fixedDt`、最大 step、sleep threshold 属于 runtime physics 配置，不应复制到每个 SVG 或每条肢体记录。

## 7. Scene、道具和石头

### 7.1 摊位 scene manifest

```json
{
  "schemaVersion": 1,
  "id": "stall",
  "bounds": [0, 0, 220, 210],
  "layers": ["back", "actor", "counter", "tools", "front", "effects"],
  "slots": {
    "flork": { "layer": "actor", "position": [72, 72] },
    "stone": { "layer": "counter", "position": [128, 126] },
    "magnifier": { "layer": "tools", "position": [102, 78] },
    "grinder": { "layer": "tools", "position": [144, 116] },
    "cutter": { "layer": "tools", "position": [160, 110] }
  }
}
```

scene 决定空间和层级；behavior 决定何时把什么资源装入 slot；animation 决定其运动。三者不能合并成一个“支摊大 SVG”。

### 7.2 石头资源

- 原石：`raw_stone_01`、`raw_stone_02`……
- 普通结果：`bad_stone_01`……
- 出绿结果：`green_stone_01`……
- 小石粒子：`pebble_01`、`pebble_02`、`pebble_03`。
- 翡翠碎屑：`jade_chip_01`……

结果分类写在 `stones.json`，不从文件名字符串切割推断：

```json
{
  "id": "raw_stone_01",
  "asset": "../stones/raw_stone_01.svg",
  "revealVariants": {
    "bad_stone": "bad_stone_01",
    "green_stone": "green_stone_01"
  }
}
```

### 7.3 工具资源

每个工具保持独立 SVG，并提供 grip socket：

```json
{
  "id": "magnifier",
  "asset": "../props/magnifier.svg",
  "grip": [8.5, 26.0],
  "tip": [8.5, 4.0]
}
```

角色手部与工具 grip 对齐，不能靠每个动画里的魔法偏移重复修正。

## 8. 动画资源

### 8.1 选择原则

- CSS animation：无限、装饰性、无需精确完成事件的 blink/breathe。
- Web Animations API：一次性、可取消、需要 `finished`/cancel 的反应和工具动作。
- JS interpolation：由速度、物理、状态上下文驱动的 transform。
- 不在运行时通过整张 SVG 帧替换来实现拖拽。

### 8.2 Clip schema

```json
{
  "schemaVersion": 1,
  "id": "reaction_tap_surprised",
  "durationMs": 420,
  "interruptible": true,
  "channels": {
    "body": [
      { "offset": 0, "translate": [0, 0], "rotate": 0 },
      { "offset": 0.35, "translate": [0, -5], "rotate": -0.06 },
      { "offset": 1, "translate": [0, 0], "rotate": 0 }
    ],
    "face": [
      { "offset": 0, "variant": "normal" },
      { "offset": 0.2, "variant": "surprised" }
    ]
  },
  "markers": [
    { "at": 0.2, "event": "effect.emit", "payload": { "emitter": "surprise" } }
  ]
}
```

clip 只描述表现；状态转移不写入 clip。clip 完成只发 `animation.done`，由当前 behavior actor 决定下一状态。

### 8.3 当前走动帧的处理

现有 `走动/00.svg`–`03.svg` 可用于提取 pose/keyframe，但有两个已知问题：

- `00.svg` 与 `02.svg` 完全相同。
- 外部编号与内部 `sodipodi:docname` 不一致。

Phase 2/5 应基于视觉顺序重新命名为语义 pose 或转换为一个 `walk` clip；不得直接假设 `00 → 01 → 02 → 03` 就是正确循环。

## 9. 粒子资源与运行时

粒子资产只含外观和可选 origin；发射规则写在 emitter 配置：

```json
{
  "id": "shake_pebbles",
  "assets": ["pebble_01", "pebble_02", "pebble_03"],
  "maxAlive": 18,
  "burst": [1, 3],
  "lifetimeMs": [450, 1100],
  "gravity": 900,
  "speed": [80, 260],
  "angularSpeed": [-8, 8]
}
```

- 粒子由 pool 复用，生命周期结束回收，不不断创建 DOM。
- 粒子只有位置、速度、旋转、缩放、透明度；不建立 XState actor。
- 发射器接收 rig socket 的 world transform。
- 生产默认对每个 emitter 和全局 alive 数设硬上限。

## 10. 坐标、缩放和命中

- 美术坐标：SVG viewBox unit。
- renderer 布局：CSS px。
- shell/显示器：明确区分 logical position 与 physical pixel。
- rig loader 保存 `viewBox → CSS bounds` 矩阵；所有 anchor/socket/hit region 先转到 CSS px，再通过窗口位置/DPR 转屏幕坐标。
- hit region 使用简化几何，而不是每帧读 path alpha。身体建议 ellipse/capsule，四肢建议 line capsule，道具建议 rect/polygon。
- 命中半径应随视觉缩放，不直接写屏幕物理像素常量。

## 11. 自动校验

Phase 2 的资源 validator 至少检查：

- JSON schema 版本、必填字段和数值范围。
- 文件存在、SVG 可解析、viewBox 合法。
- ID 在组合场景内唯一。
- manifest 引用的 element/socket/clip/asset 全部存在。
- 每个 limb 有 anchor、restLength、约束和有限数值。
- 禁止脚本、远程 URL、`foreignObject`、嵌入位图。
- 未引用资源和空 slot 给出 warning；破坏运行的引用给出 error。
- 关键截图回归：neutral rig、极限旋转、stall scene、粒子上限。

## 12. 美术交付清单

每个新 SVG 交付时应同时给出：

- 资源语义 ID 与类别。
- viewBox 与默认朝向。
- 需要操纵的 group ID。
- 角色部件的 pivot/anchor；工具的 grip/tip；粒子的视觉 origin。
- 正常 z-order 和遮挡关系。
- 可否换色、缩放、镜像；镜像时是否会导致文字/不对称细节错误。
- 若是结果石，所属结果类别。

未提供的信息由 Phase 2 rig inspector 标定后进入 manifest，不应散落为代码里的临时偏移。
