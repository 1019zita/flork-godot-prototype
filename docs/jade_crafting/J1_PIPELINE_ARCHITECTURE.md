# Phase J1：玉石加工系统数据驱动架构与动画调用设计（`J1_PIPELINE_ARCHITECTURE`）

> **文档状态**：Phase J1 架构设计交付物（纯设计文档，未创建任何实际 GDScript、JSON 配置文件或动画目录；未改动任何冻结基线）  
> **代码依据（`origin/main` `0188097`）**：
> - [`scripts/animation_controller.gd`](../../scripts/animation_controller.gd)（666 行，SHA-256 `e64bdd43...`）
> - [`scripts/animation_registry.gd`](../../scripts/animation_registry.gd)（336 行，SHA-256 `d1c26fbb...`）
> - [`scripts/interaction_controller.gd`](../../scripts/interaction_controller.gd)（361 行，SHA-256 `0e69073d...`）
> - [`scripts/pet_window.gd`](../../scripts/pet_window.gd)（454 行，SHA-256 `1ff03927...`）
> - [`tools/build_stone_cutting_v3.py`](../../tools/build_stone_cutting_v3.py)（998 行，SHA-256 `ef3e95b3...`）
> - [`tests/test_stone_cutting_v3_qa.py`](../../tests/test_stone_cutting_v3_qa.py)（199 行，SHA-256 `968109a4...`）  
> **关联文档**：[J0_ASSET_INVENTORY.md](J0_ASSET_INVENTORY.md) · [J0_RESULT_MATERIAL_MAPPING.md](J0_RESULT_MATERIAL_MAPPING.md) · [J1_RECIPE_MATRIX.md](J1_RECIPE_MATRIX.md)

---

## 一、总体架构目标与四层解耦设计

本设计将既有独立动作 **Stone Cutting V3** 平滑升级为玉石加工经营系统的前置解石环节，同时严格满足四项底线原则：

1. **零侵入冻结基线**：不修改 `assets/animations/stone_cutting_v3_*`（12 目录 / 188 帧）、`stone_cutting_v2_*`、`idle`、G0/G2 原始动画、`assets/gems/` 与 `assets/props/`。
2. **保留独立切石模式**：`trigger_stone_cutting_v3()`、加权随机池、Debug 固定结果（`set_debug_fixed_showcase_v3()`）与自动 `Base → Showcase → Return → Idle` 链路保持 100% 原样可用。
3. **单一抽样源（Single-Sampling Invariant）**：一次切石产生的 `result_id` 必须同时驱动 V3 Showcase 动画播放与运行时材料实例生成，**严禁在展示与发料两个环节分别抽样**。
4. **严格四层数据驱动解耦**：静态目录、配方规则、动画绑定与运行时状态四层正交分离，未来新增材质、配方或加工动作时无需重写状态机。

```mermaid
flowchart LR
    subgraph Static["静态声明层 (Data Catalogs)"]
        M["1. Material Catalog\n材料目录与结果映射"]
        R["2. Recipe Catalog\n四类成品配方矩阵"]
        B["3. Animation Binding\n工序-动画-道具绑定"]
    end

    subgraph Runtime["运行时编排层 (Crafting Pipeline)"]
        S["4. Runtime Material State\nCraftingJobState / Inventory"]
        O["CraftingOrchestrator\n单次抽样与流程调度"]
    end

    subgraph Engine["既有冻结动画基座 (Godot)"]
        REG["AnimationRegistry\n一级目录扫描 manifest.json"]
        CTRL["FlorkAnimationController\nplay_sequence / _sequence_queue"]
    end

    M --> O
    R --> O
    B --> O
    O <--> S
    O --> CTRL
    REG --> CTRL
```

### 1.1 第一层：Material Catalog（材料目录）

职责：统一描述原石、切石结果材料、中间坯料、可回收边角料、废石与最终成品的静态元数据，并承担 **`result_id → material_id`** 的外部映射（弥补 V3 Manifest `result_meta` 中不含 `output_asset`/`material_id` 的现状）。

核心字段：
- `material_id`：全局唯一材料 ID（如 `mat_deep_oldmine_block`、`mat_imperial_cut_boulder`）
- `asset_id`：对应 `J0_ASSET_INVENTORY.md` 中的唯一静态图 ID（及相对路径 `asset_path`）
- `material_type`：材质语义（与 V3 `result_meta.material_type` 对齐，如 `deep_oldmine_jade`）
- `material_state`：9 态枚举之一（`RAW_UNCUT` / `RAW_WINDOWED` / `HALF_CUT` / `CUT_SHOWCASE_CRUSTED` / `ROUGH_BLOCK_SKINNED` / `PREFORM_POLISHED` / `FINISHED_PRODUCT` / `BYPRODUCT_USABLE` / `WASTE_SCRAP`）
- `quality_tier`：品级（`rare` / `great` / `good` / `common` / `scrap`）
- `source_result_ids`：可产出该材料的 V3 `result_id` 列表（支持空数组表示须经二级加工产出）
- `requires_pre_processing`：布尔值，明确标记是否属于“展示带皮态/开窗态，必须先去皮分料才能进入成品配方”
- `eligible_recipes`：合法下游 `recipe_id` 白名单（废料类严格只允许清扫/拆解类配方）

### 1.2 第二层：Recipe Catalog（成品配方目录）

职责：声明每条成品或处置路线的输入约束、中间工序、成品输出、副产物与外部配件消耗。

核心字段：
- `recipe_id`：唯一配方 ID（如 `rcp_bangle_deep_round`、`rcp_cabochon_imperial`）
- `category`：`bangle` | `pendant_plaque` | `cabochon_ring_bead` | `carving_ornament` | `showpiece` | `disposal`
- `input_materials`：数组，支持多备选材料或“主料 + 数量”（如手串需 ≥4 份 `mat_jade_splinters` 或 1 份 `mat_vivid_emerald_ingot`）以及 `required_state` 校验
- `external_accessories`：非玉石外部装配件声明（如 `ext_gold_ring_setting`、`ext_mahogany_stand`、`ext_gold_bail_red_cord`），与玉石材料解耦
- `processing_stages`：有序 `stage_id` 数组（引用第三层 Animation Binding）
- `output_product`：产出成品 `material_id` / `asset_id`（废料处置可为 `null`）
- `byproducts`：确定性或概率性副产物数组（含 `material_id`、`count`、`probability`，如镯芯 `byprod_bangle_core_*`、`scrap_jade_splinters`、`scrap_crust_chips`、`scrap_table_debris`）

### 1.3 第三层：Animation Binding（工序与动画绑定层）

职责：将抽象工艺阶段 `stage_id` 映射到具体的 Godot `animation_id`、桌面工具占用、状态迁移与衔接策略。

核心字段：
- `stage_id`：工艺阶段唯一标识（如 `stage_cut_rough`、`stage_polish_fine`、`stage_clean_stall`）
- `animation_id`：对应 `assets/animations/<animation_id>/manifest.json` 的一级目录名；对于切石展示等分支阶段，支持模板表达式 `stone_cutting_v3_showcase_{result_id}`
- `workstation_type`：桌面工具组归属（`cutter` / `inspection` / `marking` / `coring` / `carving` / `polishing` / `mounting` / `cleaning` / `display`），用于自动判断是否需要插入**工位切换（Handoff）**或**工具收回（Return）**
- `required_props`：该工序在桌面需要的道具 `asset_id` 列表
- `input_state` / `output_state`：本工序期望与产出的 `material_state`
- `next_stage`：默认下一阶段（可由配方 `processing_stages` 覆盖）

### 1.4 第四层：Runtime Material State（运行时材料与任务状态）

职责：追踪一次完整经营/加工会话的实时状态，确保跨多段动画播放过程中数据不丢失、不重复抽样。

核心字段：
- `job_id`：当前加工任务唯一 UUID / 递增编号
- `run_mode`：`STANDALONE_CUT`（独立切石演示）| `CRAFTING_CONTINUOUS`（切后连贯加工）| `CRAFTING_FROM_INVENTORY`（从材料库起手加工）
- `sampled_result_id`：**唯一权威切石结果 ID**（由单次抽样写入，全链路只读）
- `sampled_showcase_anim_id`：与 `sampled_result_id` 严格一一对应的 V3 展示动画 ID
- `current_material_id`：当前在台面/工位处理的材料 ID
- `current_material_state`：当前材料的实时 `material_state`
- `current_recipe_id`：当前选定配方 ID（切后待选阶段可为 `""`）
- `current_stage_index` / `current_stage_id`：当前正在执行或等待执行的工序索引与 ID
- `pending_byproducts`：本任务累计待入库的副产物清单
- `final_product_id`：任务完成后的最终产物 `material_id`（未完成为 `""`）
- `pipeline_status`：`IDLE` → `CUTTING` → `SHOWCASING` → `AWAITING_RECIPE` → `PROCESSING_STAGE` → `FINISHING_SHOWCASE` → `RETURNING` → `COMPLETED` / `ABORTED`

---

## 二、单一抽样不变式（Single-Sampling Guarantee）与独立模式兼容

### 2.1 现有控制器抽样路径审计（现状）

经逐行核查 [`scripts/animation_controller.gd`](../../scripts/animation_controller.gd)，当前存在 **两条** 触发 Stone Cutting V3 的代码路径，其抽样时机截然不同：

1. **推荐主入口 `trigger_stone_cutting_v3()`（第 197–207 行）**：
   - 先调用 `sample_stone_cutting_v3_showcase()`（同时兼容 `_debug_fixed_showcase_v3_id` 固定分支与 `_showcase_v3_weights` 加权随机）；
   - 将结果拼成 `seq = ["stone_cutting_v3_base", sampled_id, followup]`；
   - 调用 `play_sequence(seq, false)`，把 `sampled_id` 和 `followup` 压入 `_sequence_queue`；
   - 当 `stone_cutting_v3_base` 播完时，`_on_sprite_animation_finished()` 先命中第 623 行 `if not _sequence_queue.is_empty():`，直接弹出预先抽好的 `sampled_id`，**不会执行第 629 行的兜底重抽**。
2. **UI 按钮 / 热键 `B` 直接入口（`pet_window.gd:164`、`interaction_controller.gd:354`）**：
   - 调用 `play_animation("stone_cutting_v3_base", false)`，导致 `_sequence_queue` 为空；
   - 当 `stone_cutting_v3_base` 播完后落入 `animation_controller.gd:629` 的 `if finished_id == "stone_cutting_v3_base":`，此时才调用 `sample_stone_cutting_v3_showcase()` 并把 `followup`（`stone_cutting_v3_return`）压入队列。

### 2.2 加工模式如何保证“一次抽样、动画与发料严格同源”

**强制规约（设计提议）**：加工编排器（`CraftingOrchestrator`）在启动含切石前置的任务时，**绝不调用 `play_animation("stone_cutting_v3_base")` 单独起播，也绝不自行新建第二套随机数发生器**，而是执行如下原子步骤：

```mermaid
sequenceDiagram
    participant U as 玩家/触发器
    participant O as CraftingOrchestrator
    participant C as FlorkAnimationController
    participant R as AnimationRegistry
    participant S as CraftingJobState

    U->>O: start_cutting_for_craft(raw_material_id, mode)
    O->>C: sample_stone_cutting_v3_showcase() [唯一一次抽样!]
    Note over C: 自动尊重 Debug 固定分支与当前权重表
    C-->>O: sampled_anim_id (如 stone_cutting_v3_showcase_deep_oldmine)
    O->>R: get_animation(sampled_anim_id)["result_meta"]["result_id"]
    R-->>O: result_id = "deep_oldmine"
    O->>S: 写入 sampled_result_id="deep_oldmine" + 查表生成初始 MaterialInstance
    alt 模式 A：连贯加工 (需切后选配方或已知配方)
        O->>C: play_sequence(["stone_cutting_v3_base", sampled_anim_id, next_craft_or_wait_anim])
        Note over C: _sequence_queue 非空 → 跳过 base 兜底重抽 & 拦截 showcase.on_complete
    else 模式 B：两段解耦 (切完入库再加工)
        O->>C: play_sequence(["stone_cutting_v3_base", sampled_anim_id, "stone_cutting_v3_return"])
        Note over C: 播完 Return 回 Idle，同时 S 将同一 result_id 对应材料正式入库
    end
```

**关键收益**：
- **100% 杜绝二次抽样**：因为 `play_sequence()` 保证了 `stone_cutting_v3_base` 结束时 `_sequence_queue` 必非空，所以 `animation_controller.gd:629` 绝不会再次触发 `sample_stone_cutting_v3_showcase()`。
- **Debug 固定分支自动穿透**：测试人员调用既有 `set_debug_fixed_showcase_v3("deep_oldmine")` 时，加工系统的展示动画与产出材料天然 100% 同步命中 `deep_oldmine`。
- **独立模式零破坏**：原有点击桌宠 / 按 `Space`/`C` 调用的 `trigger_primary_action()` → `trigger_stone_cutting_v3()` 保持原代码路径不变；只有当用户显式开启“加工经营模式”或通过加工入口触发时，才由 `CraftingOrchestrator` 接管。
- **附注（控制器现状细节）**：`animation_controller.gd:132` 声明 `play_sequence(anim_ids: Array[String], force: bool = false)`，而第 204 行传入了 `PackedStringArray`；未来 `CraftingOrchestrator` 应显式构造强类型 `Array[String]` 调用 `play_sequence()`，避免 GDScript 严格类型模式下的隐式转换告警。

---

## 三、动画调用架构的深度约束与 `Return` / `Handoff` 方案论证

### 3.1 `FlorkAnimationController` 实际执行优先级（代码实证）

在 `scripts/animation_controller.gd` 第 607–666 行 `_on_sprite_animation_finished()` 中，单段动画播完后的真实优先级顺序为：

| 优先级 | 判定条件（代码行号） | 实际行为 | 对加工流水线的意义 |
|---:|---|---|---|
| **1** | `current_playback_mode == "loop"`（L608） | 直接 `return`（Godot 自动循环） | `idle` 永不触发完成事件 |
| **2** | `current_playback_mode == "hold"`（L611–620） | 停在末帧、`_is_holding = true`、发 `animation_finished(id, "hold_paused")` 并 `return` | **重要陷阱**：`hold` 播完**不会弹出 `_sequence_queue`**，且 `play_animation()` 会在 L121 清空队列；因此若用 `hold` 实现“切后等待选配方”，`hold` 必须是该次 `play_sequence()` 的**最后一个元素**，待玩家选完配方后再发起下一段 `play_sequence()` |
| **3** | `not _sequence_queue.is_empty()`（L623–627） | `pop_front()`、发 `"chained"`、启动下一段并 `return` | **核心复用抓手**：严格覆盖 `stone_cutting_v3_base` 兜底重抽（L629）及所有 Manifest 的 `on_complete`（L650）！**无需修改任何 V3 Manifest 即可阻止自动跳转 `stone_cutting_v3_return`** |
| **4** | `finished_id == "stone_cutting_v3_base"` / `v2_base`（L629–647） | 仅在队列为空时兜底抽样并续播 | 独立按钮/热键直接播 `base` 时的兼容兜底 |
| **5** | `anim_meta["on_complete"]`（L649–660） | 队列为空时按 Manifest 声明跳转；若为 `"idle"` 则回待机并发 `sequence_completed` | 加工流水线的**末段归位动画**只需在自身 Manifest 设 `"on_complete": "idle"`，播完即自动干净收尾并触发 `sequence_completed` |

### 3.2 帧级实证：为什么不能直接把 `stone_cutting_v3_return` 当作全流程结尾？

通过实查冻结帧 PNG 与 `tools/build_stone_cutting_v3.py`（L550–856），获得以下不可辩驳的画面证据：

1. **`stone_cutting_v3_base/frames/F056.png`**：切石机 `prop_stone_cutter` 停在桌面右侧 `(274, 86)`，Flork 双手捧着切后原石位于桌面左中侧。
2. **`stone_cutting_v3_showcase_*/frames/F001.png .. F012.png`**：
   - 全程 12 帧均把 **`prop_stone_cutter` 静态烤制在桌面右侧 `(274, 86)`**；
   - 末帧 `F012.png` 中：Flork 垂手站立（`neutral_closed`），**切出的玉石仍停留在桌面左中侧 `(226, 138)`**，**切石机仍在桌面右侧 `(274, 86)`**。
3. **`stone_cutting_v3_return/frames/F001.png .. F012.png`**：
   - `F001.png` 中桌面左侧的玉石**已凭空消失**，画面仅剩右侧的 `prop_stone_cutter`，Flork 弯腰双手扶住切石机；
   - `F005–F008` Flork 将 `prop_stone_cutter` 搬离桌面收到右后方；
   - `F009–F012` 为空桌面 + 自然站立，与 `idle/frames/F001.png` 头部中心偏差 ≤ 5 px 无缝衔接。

### 3.3 三种 Return / Handoff 架构方案对比与裁决

基于上述帧证据与控制器机制，对三种候选方案进行严格评估：

| 方案 | 具体做法 | 可行性判定 | 帧与代码依据 |
|---|---|---|---|
| **方案 1：在完整加工流水线末尾复用 `stone_cutting_v3_return`** | `V3 Base → V3 Showcase → 打磨/雕刻/展示 → V3 Return → Idle` | **不可行（明确否决）** | `V3 Return F001–F008` 硬编码了桌面右侧的 `prop_stone_cutter`；若前一段是抛光/雕刻/托盘展示（桌上已无切石机），末尾接 `V3 Return` 会导致**切石机凭空闪现再被收走**，严重违反“禁止道具凭空闪现”的铁律（`ACTION_GROUP_AUTHORING_GUIDE.md` 一.2） |
| **方案 2：两段式库存解耦（`V3 Return` 仅负责收切石机，加工从空桌起步）** | 阶段一：`V3 Base → V3 Showcase → V3 Return → Idle`（同时材料入库）；<br>阶段二（从 `Idle` 起播）：`[选料上桌 → 各加工工序 → 成品展示 → 专用工具归位] → Idle` | **完全可行（零过渡新帧、MVP 成本最低）** | 100% 复用冻结的 `V3 Return` 完成“收切石机回空桌”，且完美匹配“切完后玩家慢慢看仓库、选配方再加工”的桌宠经营节奏；唯一瑕疵是 `Showcase F012 → Return F001` 时玉石会像原版一样瞬间收起（视作收入库位） |
| **方案 3：连贯流水线专用 `Handoff` + 分工位 `Return`** | `V3 Base → V3 Showcase → craft_handoff_from_cut`（收切石机但保留玉石/托盘在桌）→ `craft_wait_recipe_select (hold)` / 后续加工工序 → **`craft_workbench_return`**（收当前加工工具回空桌）→ `Idle` | **推荐为正式完整形态（体验最连贯）** | 利用 `_sequence_queue` 优先于 `on_complete` 的机制，**无需改动 V3 Manifest** 即可在 `Showcase F012` 后接入 `craft_handoff_from_cut`：精准承接 `F012`“左玉石 + 右切石机”的画面，自然收走切石机并把玉石留在桌中进入下一工序；最终由各工位共用的 `craft_workbench_return` 收起托盘/工具回 `Idle` |

**最终架构建议（分阶段演进，两套模式并存）**：
- **J2/J3 第一阶段（MVP 垂直切片）**：优先落地方案 2（**库存解耦两段式**），因为切石后直接复用冻结的 `stone_cutting_v3_return`，零额外 Handoff 帧即可跑通“切石 → 单一 `result_id` 入库 → 选配方 → 打磨/雕刻/展示 → `craft_workbench_return` → `idle`”闭环。
- **J3/J4 增强阶段（无缝连贯加工模式）**：新增 `craft_handoff_from_cut`（10–12 帧）与 `craft_wait_recipe_select`（`hold` 模式），通过 `play_sequence()` 队列拦截 `on_complete`，支持“切完不离桌、直接收切石机转入加工”的无缝演出。
- **关于分工位收回动作的建议**：不建议为 10+ 种工序分别画 10 套独立 `return` 动画（资产膨胀过高）；建议按**桌面工具大类**收敛为最多 **3 套归位动作**：
  1. 既有 `stone_cutting_v3_return`（冻结，专用收切石机）；
  2. 新增 `craft_workbench_return`（通用收起桌面托盘/小型手工具如抛光布、刻刀、记号笔、喷壶、放大镜，回空桌接 `idle`）；
  3. 规划中 `cleaning_stall`（戴手套扫除碎石废渣回空桌接 `idle`，天然兼任废料/粗切后收尾）。

### 3.4 `AnimationRegistry` 一级目录约束与碰撞穿透 / 测试联动注意事项

1. **严守一级扁平目录约束（硬约束）**：
   - 经核查 [`scripts/animation_registry.gd`](../../scripts/animation_registry.gd) 第 30–49 行，`scan_directory()` 仅遍历 `assets/animations/` 下的一级子目录并读取 `assets/animations/<subdir>/manifest.json`，**不进行递归扫描**。
   - 因此，所有新增加工动画必须直接平铺于 `assets/animations/<action_id>/manifest.json`（推荐统一前缀 `craft_*`、`jade_*`、`stone_*`），**严禁创建 `assets/animations/crafting/bangle/...` 之类的嵌套子目录**。
   - 同时须保持 `canvas_size: [480, 280]`、`logical_size: [480, 280]`、`anchor: "bottom_center"`、全帧硬 Alpha `{0, 255}` 及 `FLORK_BASE_X = 258` 对齐 `idle`。
2. **鼠标穿透凸包联动**：
   - [`scripts/interaction_controller.gd`](../../scripts/interaction_controller.gd) 第 56–100 行在注册表加载时会自动为每个新注册的 `anim_id` 预烘焙 Alpha 凸包，并在 `state_changed` 时通过 `_polygons_by_anim[aid]` 自动切换穿透区。
   - 唯一需注意：纯内部串联子段（如 `craft_handoff_from_cut`、`craft_workbench_return`）应在 `manifest.json` 的 `trigger` 中设 `"ui_visible": false`、`type: "chain"`，避免挤爆顶部测试 HUD 按钮栏和右键菜单。
3. **既有 QA 回归测试边界提示（重要工程预警）**：
   - 核查 [`tests/test_stone_cutting_v3_qa.py`](../../tests/test_stone_cutting_v3_qa.py) 第 43–77 行发现，`test_01_frozen_baseline_and_v2_untouched_vs_origin_main` 目前将整个 `scripts/`、`scenes/`、`assets/gems/`、`assets/props/` 纳入了相对于 `origin/main` 零改动的检查列表。
   - 未来进入 **J2（新动画目录）** 时不会触发该测试失败（因为 `assets/animations/craft_*` 不在受保护白名单内）；但进入 **J3（新增加工脚本与新半成品/道具素材）** 时，需在正式立项后将该冻结保护测试升级为**文件级白名单（保护既有冻结文件，而非封死整个 `scripts/` 或 `assets/gems/` 新增文件）**，或在独立命名空间目录（如 `data/jade_crafting/`、`crafting/`）下组织新增模块并同步更新冻结清单。

---

## 四、推荐工程目录结构（设计提议，当前均未创建）

```text
flork-godot-prototype/
├── assets/
│   ├── animations/                                # 【硬约束：仅允许一级目录！】
│   │   ├── idle/                                  # [FROZEN]
│   │   ├── stone_cutting_v3_base/                 # [FROZEN] 复用
│   │   ├── stone_cutting_v3_showcase_<10个>/      # [FROZEN] 复用
│   │   ├── stone_cutting_v3_return/               # [FROZEN] 独立模式与两段式复用
│   │   ├── stone_inspection/                      # [NEW - J2] 鉴石选料（沿用 Handoff 规划名）
│   │   ├── jade_polishing/                        # [NEW - J2] 精磨抛光（沿用 Handoff 规划名）
│   │   ├── cleaning_stall/                        # [NEW - J2] 清理废石碎渣（沿用 Handoff 规划名）
│   │   ├── craft_decrust_trim/                    # [NEW - J2] 去皮分料修方
│   │   ├── craft_mark_outline/                    # [NEW - J2] 记号笔画线定型
│   │   ├── craft_product_showcase/                # [NEW - J2] 成品托盘展示
│   │   ├── craft_workbench_return/                # [NEW - J2] 通用加工台归位回 Idle
│   │   ├── craft_handoff_from_cut/                # [NEW - J3] 切后连贯收切石机转工位
│   │   ├── craft_wait_recipe_select/              # [NEW - J3] 切后等待选配方 (hold)
│   │   ├── craft_bangle_coring/                   # [NEW - J4] 手镯掏芯
│   │   ├── craft_carve_rough/                     # [NEW - J4] 玉雕粗雕
│   │   ├── craft_carve_detail/                    # [NEW - J4] 精细雕刻
│   │   ├── craft_drill_hole/                      # [NEW - J4] 平安扣/吊坠/珠子打孔
│   │   ├── craft_string_mount/                    # [NEW - J4] 穿绳/配扣/串珠/装座
│   │   └── craft_ring_inlay/                      # [NEW - J4] 18K 金蛋面镶嵌
│   └── gems/                                      # 既有 49 件只读冻结；未来 J2/J3 新增素材建议放独立子目录
│       └── crafting_intermediates/                # [FUTURE - J2/J3] 新增中间坯料（不覆写既有目录）
├── data/
│   └── jade_crafting/                             # [FUTURE - J3] 数据驱动静态配置表（本轮不创建）
│       ├── material_catalog.json                  # 第一层：Material Catalog & V3 结果映射
│       ├── recipe_catalog.json                    # 第二层：Recipe Catalog 四类配方矩阵
│       └── animation_bindings.json                # 第三层：Animation Binding 工序绑定表
├── scripts/
│   ├── animation_controller.gd                    # [FROZEN] 仅在 J3 评审后做向后兼容最小扩展（或外挂编排器）
│   ├── animation_registry.gd                      # [FROZEN] 零修改
│   └── crafting/                                  # [FUTURE - J3] 新增独立加工模块
│       ├── crafting_catalog_loader.gd             # 加载并交叉校验三份 JSON 配置
│       ├── crafting_state.gd                      # 第四层：Runtime Material State & Inventory
│       └── crafting_orchestrator.gd               # 单次抽样、队列编排与状态机驱动
└── docs/
    └── jade_crafting/                             # [本轮唯一写操作产出目录]
        ├── J0_ASSET_INVENTORY.md
        ├── J0_RESULT_MATERIAL_MAPPING.md
        ├── J1_RECIPE_MATRIX.md
        └── J1_PIPELINE_ARCHITECTURE.md
```

---

## 五、四层数据 Schema 示例（仅文档示例，本轮不创建 JSON 文件）

### 5.1 Material Catalog 示例（`material_catalog.json`）

```json
{
  "schema_version": "1.0",
  "result_to_material_map": {
    "imperial_round": {
      "primary_material_id": "mat_imperial_cut_boulder",
      "quantity": 1,
      "auto_byproducts": []
    },
    "split_pair": {
      "primary_material_id": "mat_split_pair_imperial",
      "quantity": 1,
      "auto_byproducts": [{ "material_id": "mat_waste_table_debris", "quantity": 1 }]
    },
    "dud_plain": {
      "primary_material_id": "mat_waste_dud_rock",
      "quantity": 1,
      "auto_byproducts": [{ "material_id": "mat_waste_crust_chips", "quantity": 1 }]
    },
    "deep_oldmine": {
      "primary_material_id": "mat_deep_oldmine_block",
      "quantity": 1,
      "auto_byproducts": []
    }
  },
  "materials": [
    {
      "material_id": "mat_imperial_cut_boulder",
      "display_name": "带皮帝王绿明料切块",
      "asset_id": "split_face_showpiece",
      "hold_asset_id": "split_holdable_half",
      "asset_path": "assets/gems/rough_stones/split_face_showpiece.png",
      "material_type": "imperial_jade",
      "material_state": "CUT_SHOWCASE_CRUSTED",
      "quality_tier": "rare",
      "requires_pre_processing": true,
      "pre_process_recipe_id": "rcp_pre_decrust_imperial",
      "eligible_recipes": ["rcp_pre_decrust_imperial"]
    },
    {
      "material_id": "mat_vivid_emerald_ingot",
      "display_name": "去皮鲜阳绿方砖坯",
      "asset_id": "proc_vivid_emerald_ingot",
      "asset_path": "assets/gems/processed_stones/proc_vivid_emerald_ingot.png",
      "material_type": "vivid_green_core",
      "material_state": "ROUGH_BLOCK_SKINNED",
      "quality_tier": "great",
      "requires_pre_processing": false,
      "eligible_recipes": [
        "rcp_cabochon_imperial",
        "rcp_pendant_plaque",
        "rcp_pendant_leaf",
        "rcp_bead_bracelet"
      ]
    },
    {
      "material_id": "mat_waste_dud_rock",
      "display_name": "白灰干垮废石",
      "asset_id": "split_pair_dud_gray",
      "asset_path": "assets/gems/rough_stones/split_pair_dud_gray.png",
      "material_type": "plain_gray_rock",
      "material_state": "WASTE_SCRAP",
      "quality_tier": "scrap",
      "requires_pre_processing": false,
      "eligible_recipes": ["rcp_dispose_dud_scrap"]
    }
  ]
}
```

### 5.2 Recipe Catalog 示例（`recipe_catalog.json`）

```json
{
  "schema_version": "1.0",
  "recipes": [
    {
      "recipe_id": "rcp_cabochon_imperial",
      "display_name": "高鼓帝王绿大蛋面",
      "category": "cabochon_ring_bead",
      "confidence": "VERIFIED",
      "input_materials": [
        {
          "accepted_material_ids": ["mat_imperial_core_block", "mat_vivid_emerald_ingot", "mat_multifacet_jade_block"],
          "required_state": "ROUGH_BLOCK_SKINNED",
          "quantity": 1
        }
      ],
      "external_accessories": [],
      "intermediate_assets": ["proc_polished_oval_preform"],
      "processing_stages": [
        "stage_portion_small",
        "stage_round_cabochon",
        "stage_polish_fine",
        "stage_display_finish"
      ],
      "output_product": {
        "material_id": "mat_prod_cabochon_imperial",
        "asset_id": "prod_cabochon_imperial",
        "quantity": 1
      },
      "byproducts": [
        { "material_id": "mat_jade_splinters", "asset_id": "scrap_jade_splinters", "quantity": 1, "probability": 1.0 },
        { "material_id": "mat_waste_table_debris", "asset_id": "scrap_table_debris", "quantity": 1, "probability": 1.0 }
      ]
    },
    {
      "recipe_id": "rcp_bangle_deep_round",
      "display_name": "老坑浓绿经典圆条镯",
      "category": "bangle",
      "confidence": "VERIFIED",
      "input_materials": [
        {
          "accepted_material_ids": ["mat_deep_oldmine_block"],
          "required_state": "ROUGH_BLOCK_SKINNED",
          "quantity": 1
        }
      ],
      "external_accessories": [],
      "intermediate_assets": ["proc_bangle_slab_deep", "proc_bangle_ring_rough_deep"],
      "processing_stages": [
        "stage_inspect_select",
        "stage_slice_slab",
        "stage_mark_outline",
        "stage_core_bangle",
        "stage_shape_rim",
        "stage_polish_coarse",
        "stage_polish_fine",
        "stage_wash_clean",
        "stage_display_finish"
      ],
      "output_product": {
        "material_id": "mat_prod_bangle_deep_round",
        "asset_id": "prod_bangle_deep_round",
        "quantity": 1
      },
      "byproducts": [
        { "material_id": "byprod_bangle_core_deep", "asset_id": "TBD_proc_bangle_core_disc", "quantity": 1, "probability": 1.0 },
        { "material_id": "mat_jade_splinters", "asset_id": "scrap_jade_splinters", "quantity": 1, "probability": 0.6 },
        { "material_id": "mat_waste_table_debris", "asset_id": "scrap_table_debris", "quantity": 1, "probability": 1.0 }
      ]
    }
  ]
}
```

### 5.3 Animation Binding 示例（`animation_bindings.json`）

```json
{
  "schema_version": "1.0",
  "stage_bindings": [
    {
      "stage_id": "stage_cut_rough",
      "animation_sequence_template": [
        "stone_cutting_v3_base",
        "stone_cutting_v3_showcase_{result_id}"
      ],
      "workstation_type": "cutter",
      "required_props": ["prop_stone_cutter"],
      "input_state": "RAW_UNCUT",
      "output_state": "DYNAMIC_FROM_RESULT_MAP",
      "next_stage": "stage_handoff_from_cut"
    },
    {
      "stage_id": "stage_handoff_from_cut",
      "animation_id": "craft_handoff_from_cut",
      "workstation_type": "handoff_cutter_to_bench",
      "required_props": ["prop_stone_cutter", "prop_jade_tray"],
      "input_state": "ANY_CUT_RESULT",
      "output_state": "PRESERVED",
      "next_stage": "stage_wait_recipe"
    },
    {
      "stage_id": "stage_polish_fine",
      "animation_id": "jade_polishing",
      "workstation_type": "polishing",
      "required_props": ["prop_jade_tray"],
      "input_state": "PREFORM_POLISHED",
      "output_state": "PREFORM_POLISHED",
      "next_stage": "stage_display_finish"
    },
    {
      "stage_id": "stage_display_finish",
      "animation_id": "craft_product_showcase",
      "workstation_type": "display",
      "required_props": ["prop_jade_tray"],
      "input_state": "FINISHED_PRODUCT",
      "output_state": "FINISHED_PRODUCT",
      "next_stage": "stage_return_workbench"
    },
    {
      "stage_id": "stage_return_workbench",
      "animation_id": "craft_workbench_return",
      "workstation_type": "return_to_idle",
      "required_props": [],
      "input_state": "ANY",
      "output_state": "IDLE",
      "next_stage": ""
    }
  ]
}
```

### 5.4 Runtime Material State 示例（运行时内存/存档对象）

```json
{
  "job_id": "craft_20261118_00042",
  "run_mode": "CRAFTING_CONTINUOUS",
  "pipeline_status": "PROCESSING_STAGE",
  "sampled_result_id": "split_pair",
  "sampled_showcase_anim_id": "stone_cutting_v3_showcase_split_pair",
  "current_material_id": "mat_vivid_emerald_ingot",
  "current_material_state": "ROUGH_BLOCK_SKINNED",
  "current_recipe_id": "rcp_cabochon_imperial",
  "current_stage_index": 2,
  "current_stage_id": "stage_polish_fine",
  "pending_byproducts": [
    { "material_id": "mat_waste_crust_chips", "quantity": 1 },
    { "material_id": "mat_jade_splinters", "quantity": 1 }
  ],
  "final_product_id": ""
}
```

---

## 六、动画复用清单与新增动作清单

### 6.1 现有动画复用清单（零修改）

| 现有动画目录（一级） | 现状状态 | 加工系统中的复用角色 | 调用约束 |
|---|---|---|---|
| `idle` | `FROZEN` | 全系统默认待机与任务收尾落点 | 所有最终归位动画末帧须与其头部水平对齐（误差 ≤ 5 px） |
| `stone_cutting_v3_base` | `FROZEN` | 加工前置解石主动作（56 帧 / 8,400 ms） | 必须经 `play_sequence()` 串联，严禁空队列直调导致二次抽样 |
| `stone_cutting_v3_showcase_<10个>` | `FROZEN` | 切石开料即时反馈演出（各 12 帧 / 2,510 ms） | 由单次抽样结果精确指定；连贯模式下靠 `_sequence_queue` 抑制其 `on_complete` |
| `stone_cutting_v3_return` | `FROZEN` | ① 独立切石模式归位；② 两段式加工方案的切后收切石机归位 | **严禁**接在非切石机加工阶段末尾 |
| `stone_cutting` / `v2_*` | `FROZEN` | 历史兼容保留，不参与新加工系统 | 只读零修改 |

### 6.2 新增动作清单（供 J2+ 分批排期，全为一级目录）

| 优先批次 | 建议一级目录 / `animation_id` | `playback_mode` | 对应 `stage_id` | 核心调用现有道具与缺失道具提示 | 与 `NEW_SESSION_HANDOFF.md` 衔接 |
|---:|---|---|---|---|---|
| **P0 (J2 MVP)** | `stone_inspection` | `one_shot` | `stage_inspect_select` | 现有：`prop_flashlight`、`prop_magnifier`、`bubble_checking`、`fx_green_sparkle` | 直接对齐 Handoff 规划批次 1 |
| **P0 (J2 MVP)** | `jade_polishing` | `one_shot` | `stage_polish_fine` / `coarse` | 现有：`proc_polished_oval_preform`、`fx_green_sparkle`；建议补画抛光布/抛光轮 | 直接对齐 Handoff 规划批次 2 |
| **P0 (J2 MVP)** | `cleaning_stall` | `one_shot` (`on_complete: "idle"`) | `stage_clean_stall` | 现有：`prop_work_glove`、`scrap_table_debris`、`split_pair_dud_gray`、`fx_stone_dust` | 直接对齐 Handoff 规划批次 5 |
| **P0 (J2 MVP)** | `craft_decrust_trim` | `one_shot` | `stage_skin_and_split` / `stage_portion_small` | 现有：`prop_stone_cutter`、`prop_work_glove`、`fx_stone_dust`、`scrap_crust_chips` | 解决 `imperial_round`/`split_pair`/`windowed_good` 带皮转净肉关键断层 |
| **P0 (J2 MVP)** | `craft_product_showcase` | `one_shot` | `stage_display_finish` | 现有：`prop_jade_tray`、`fx_green_sparkle`、`bubble_wow` / `bubble_looks_good` | 成品托盘统一展示帧（未来可用动态贴图叠层或分品类变体） |
| **P0 (J2 MVP)** | `craft_workbench_return` | `one_shot` (`on_complete: "idle"`) | `stage_return_workbench` | 现有：`prop_jade_tray`（收起托盘与手工具回空桌） | 加工流水线统一收尾回 `idle` |
| **P1 (J3 连贯)** | `craft_handoff_from_cut` | `one_shot` | `stage_handoff_from_cut` | 承接 V3 Showcase `F012`（收切石机，保留左侧玉石并垫托盘） | 实现方案 3 连贯加工核心桥梁 |
| **P1 (J3 连贯)** | `craft_wait_recipe_select` | `hold` | `stage_wait_recipe` | 现有：`prop_jade_tray`、`bubble_waiting` | 切后等待玩家选择加工配方 |
| **P1 (J3 扩展)** | `craft_mark_outline` | `one_shot` | `stage_mark_outline` | 现有：`prop_marker_body`、`prop_marker_cap`（拔盖画线） | 覆盖 A/B/D 三大类画线工序 |
| **P1 (J3 扩展)** | `craft_wash_rinse` | `one_shot` | `stage_wash_clean` | 现有：`prop_spray_bottle`、`fx_green_sparkle` | 覆盖手镯/玉雕清洗增亮 |
| **P1 (J3 扩展)** | `craft_salvage_sort` | `one_shot` | `stage_salvage_sort` | 现有：`cut_half_moss_broke`、`prop_work_glove`、`scrap_jade_splinters` | 覆盖 `cracked_mixed` 敲解分拣 |
| **P2 (J4 专精)** | `craft_bangle_coring` / `craft_bangle_shaping` | `one_shot` | `stage_core_bangle` / `stage_shape_rim` | 需新增套筒掏芯钻与手镯粗环/镯芯素材 | 解锁 A 类完整手镯工艺 |
| **P2 (J4 专精)** | `craft_carve_rough` / `craft_carve_detail` | `one_shot` | `stage_carve_rough` / `stage_carve_fine` | 需新增微雕笔/刻刀与粗雕坯素材 | 解锁 B 类雕件（叶/豆）与 D 类（貔貅/白菜） |
| **P2 (J4 专精)** | `craft_drill_hole` / `craft_string_mount` | `one_shot` | `stage_drill_hole` / `stage_string_cord` / `stage_string_beads` / `stage_mount_stand` | 需新增打孔针、红绳/金扣、红木底座素材 | 解锁 B/C/D 装配收尾工序 |
| **P2 (J4 专精)** | `craft_ring_inlay` | `one_shot` | `stage_inlay_setting` | 需新增空 18K 金戒托与镶嵌钳素材 | 解锁 `rcp_ring_inlaid` 二级镶嵌 |

---

## 七、后续阶段开发依赖路线图（J2 → J5）

```mermaid
flowchart TD
    J01["Phase J0/J1 (本轮已完成)\n资产盘点 / 结果映射 / 配方矩阵 / 架构定稿"]
    DEC["研究者评审与关键决策拍板\n(解决 3 项 UNRESOLVED 与方案选型)"]
    J2A["Phase J2-A：首批核心静态补齐\n去皮/手镯/雕刻中间坯 + 核心工具道具"]
    J2B["Phase J2-B：P0 动画动作组制作\nstone_inspection / jade_polishing / cleaning_stall\ncraft_decrust_trim / craft_product_showcase / craft_workbench_return"]
    J3["Phase J3：数据配置与运行编排层\ndata/jade_crafting/*.json + scripts/crafting/*\n单次抽样联调 + 两段式垂直切片验收"]
    J4["Phase J4：连贯模式与四类专精扩展\ncraft_handoff_from_cut / wait(hold) + 手镯掏芯/雕刻/打孔/镶嵌"]
    J5["Phase J5：经营循环整合\ngreet_customer / celebrate_sale / 标牌定价与库存存档"]

    J01 --> DEC
    DEC --> J2A
    DEC --> J3
    J2A --> J2B
    J2B --> J3
    J3 --> J4
    J4 --> J5
```

| 阶段 | 前置依赖 | 核心交付 | 验收门禁 |
|---|---|---|---|
| **J2（P0 静态补齐 + 首批动画）** | 研究者确认本文第八节决策项 | 补齐首批高优先中间坯与工具图；制作 6 组 P0 一级目录动画 | 全部新帧 `480×280` 硬 Alpha `{0,255}`、`focus_smile` 规范、`test_stone_cutting_v3_qa.py` 全绿、Godot `--import` 0 ERROR |
| **J3（数据层 + 垂直切片代码）** | J2 完成至少 1 条端到端动作组（推荐：帝王绿蛋面线 + 废石清扫线） | 落地 `data/jade_crafting/*.json` 与 `scripts/crafting/*`，打通单次抽样 → 材料生成 → 选配方 → 加工 → 成品入库 | 独立 V3 模式回归 100% 保留；单次抽样 500 次一致性自动化测试通过；升级 `test_01` 为文件级冻结校验 |
| **J4（连贯 Handoff + 四类专精）** | J3 垂直切片稳定 | 补齐 `craft_handoff_from_cut`、`craft_wait_recipe_select (hold)` 及 A/B/C/D 专精动作与配件素材 | 四类全配方（含解冻后的高冰/双色/散珠）可完整演绎 |
| **J5（摊位经营闭环）** | J4 完成 | 接入 `greet_customer`、`celebrate_sale`、`prop_payment_sign` 与价格/品级标签系统 | 完整桌宠“切石 → 加工 → 展示 → 售卖 → 清洁”日常循环 |

---

## 八、尚需研究者确认的关键决策事项（Open Decisions）

在进入 Phase J2 动画制作或 Phase J3 代码实现前，需由研究者明确以下 **7 项决策**：

1. **`icy_slice` 严重视觉-语义错位裁决（`UNRESOLVED #1`）**：
   - 现状：V3 `stone_cutting_v3_showcase_icy_slice` 冻结动画实际绘制了褐皮绿面石板 `proc_cut_single_slab.png`，而仓库中真正的高冰飘花 `proc_icy_blue_flower.png` 与纯高冰 `proc_icy_clear_crystal.png` 未接入 V3，导致 `prod_bangle_icy_clear.png` 断链。
   - 决策选项：**A.** 数据层按语义将 `icy_slice` 映射至 `mat_icy_blue_flower`（容忍 V3 展示图视觉旧债，留待 V4 修复）；**B.** 严格尊重 V3 实图，`icy_slice` 映射为绿面切板，另为高冰料开辟独立获取途径（如高阶开窗鉴石或新增 V4 切石分支）。
2. **`prod_bangle_two_tone`（绿+黄翡双色镯）原料缺口裁决（`UNRESOLVED #2`）**：
   - 现状：全仓无任何黄翡/黄加绿原石或半成品素材。
   - 决策选项：**A.** 在 J2 新增 1 套黄加绿原石/半成品素材并接入后续扩展池；**B.** 暂将该成品标记为“远期/特殊事件解锁”，首版不纳入基础配方池。
3. **`prod_round_beads_set`（含紫罗兰珠的 4 色散珠）缺紫料裁决（`UNRESOLVED #3`）**：
   - 现状：该图含 1 颗明显紫珠（27 px 紫色），而 `proc_pastel_spring_cube.png` 实测 0 紫色，全仓无紫料源。
   - 决策选项：**A.** 新增紫罗兰/真春彩半成品（或修正未来春彩素材）以支撑混色散珠；**B.** 新增单一翠绿色散珠图 `prod_green_beads_set` 承接纯绿边角料，将混色 `prod_round_beads_set` 保留为高阶混料合成产物。
4. **`cracked_mixed`（裂纹杂色瑕疵料）拆解回收策略**：
   - 确认 `cut_half_moss_broke` 是作为纯废料直接走 `cleaning_stall`，还是允许经 `craft_salvage_sort` 低概率/固定拆出微量 `scrap_jade_splinters` 以区别于 `dud_plain`。
5. **成品展示动画的渲染架构选择（预烘帧 vs 动态叠层）**：
   - 现有 `FlorkAnimationController` 是单 `AnimatedSprite2D` 预烘全画面帧（`480×280`）。16 种成品若逐一预烘独立展示目录，将新增 16 个动画目录；若在 J3 为 `PetScene` 增加一个受动画帧事件（`manifest.json` 的 `frames[].events`）驱动的 **`OverlayGemSprite` 子节点**，即可用 1 组通用 `craft_product_showcase` 动画动态承载全部 16 件成品与半成品，大幅降低 J2 动画资产量。需确认是否允许在 J3 引入该动态叠层节点。
6. **切石转加工的交互节奏选型**：
   - 确认 MVP 优先采用 **方案 2（库存解耦两段式：切完播 `V3 Return` 入库，玩家随时从仓库选料开做）**，还是直接制作 `craft_handoff_from_cut` + `craft_wait_recipe_select` 走 **方案 3（切后不离桌连贯加工）**。
7. **分支基线与后续 J2 开工基线**：
   - 本次四份 J0/J1 文档已基于 `origin/main`（`0188097`）切出独立审阅分支 `docs/jade-crafting-j0-j1` 推送供审阅（原本地旧分支 `jade_crafting_design` 与本地 `main` 仍停留于 `f48ec40`）；确认验收合并后，请在对齐 `origin/main` 的基础上再开启 J2 独立开发分支。
