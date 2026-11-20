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
- `status`：材料可用状态（`ACTIVE` 活跃可用 / `DISABLED` 禁用 / `UNRESOLVED` 未裁决），作为抽样前合规池构建的硬准入条件之一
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
- `material_match_confidence`：材料与成品色系/视觉匹配可信度（`VERIFIED` / `PROPOSED` / `UNRESOLVED`）
- `process_chain_confidence`：完整工艺链（中间坯料、关键工具、外部配件）静态素材完备度可信度（`VERIFIED` / `PROPOSED` / `UNRESOLVED`）
- `confidence`：综合可信度（保留兼容字段，严格取 `min(material_match_confidence, process_chain_confidence)`）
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

### 2.1 现有控制器抽样路径审计（现状与三大核心缺陷）

经逐行核查 [`scripts/animation_controller.gd`](../../scripts/animation_controller.gd)，当前存在 **两条** 触发 Stone Cutting V3 的代码路径，其抽样时机截然不同：

1. **推荐主入口 `trigger_stone_cutting_v3()`（第 197–207 行）**：
   - 先调用 `sample_stone_cutting_v3_showcase()`（同时兼容 `_debug_fixed_showcase_v3_id` 固定分支与 `_showcase_v3_weights` 加权随机）；
   - 将结果拼成 `seq = ["stone_cutting_v3_base", sampled_id, followup]`；
   - 调用 `play_sequence(seq, false)`，把 `sampled_id` 和 `followup` 压入 `_sequence_queue`；
   - 当 `stone_cutting_v3_base` 播完时，`_on_sprite_animation_finished()` 先命中第 623 行 `if not _sequence_queue.is_empty():`，直接弹出预先抽好的 `sampled_id`，**不会执行第 629 行的兜底重抽**。
2. **UI 按钮 / 热键 `B` 直接入口（`pet_window.gd:164`、`interaction_controller.gd:354`）**：
   - 调用 `play_animation("stone_cutting_v3_base", false)`，导致 `_sequence_queue` 为空；
   - 当 `stone_cutting_v3_base` 播完后落入 `animation_controller.gd:629` 的 `if finished_id == "stone_cutting_v3_base":`，此时才调用 `sample_stone_cutting_v3_showcase()` 并把 `followup`（`stone_cutting_v3_return`）压入队列。

**关键缺陷审计：Review Fix 03 识别的三大准入漏洞（代码实证）**：
核查 `animation_controller.gd:215-280` 与 `L316-324`，现有控制器逻辑在独立桌宠模式下具有容错性，但直接引入加工系统时存在以下三大致命隐患：
- **缺陷一（Debug 固定分支绕过合规池）**：在 `sample_stone_cutting_v3_showcase()` 第 245–253 行中，只要设置了 `_debug_fixed_showcase_v3_id`，控制器**仅检查 `registry.has_animation(candidate)`**，完全不检查该分支在 Material Catalog 中是否存在映射、主材料及副产物是否处于 `ACTIVE` 状态、静态资源是否存在。若加工模式直接沿用该方法，测试人员指定的 Debug 分支将彻底绕过所有业务准入检查，造成画面强制播出但数据层无料可发（或发废料）的严重脱节。
- **缺陷二（副产物缺乏完整准入校验）**：在 `get_showcase_v3_pool()` 第 228–241 行中，控制器仅收集了动画层元数据；即便上游配置了 `result_to_material_map`，若仅校验 `primary_material_id`，则 `auto_byproducts` 数组中的副产物物料是否存在、是否 `ACTIVE`、数量是否合法正整数、对应 PNG 资产是否存在均处于**校验盲区**。一旦副产物配置损坏，发料结算时必将发生运行时空指针或脏数据写入。
- **缺陷三（Followup Animation 多级兜底掩盖配置错误）**：在 `_get_showcase_v3_followup()` 第 316–324 行中，若 Manifest 显式配置了 `followup_animation` 但该动画在注册表中不存在，控制器会依次静默回退到 `on_complete` → `stone_cutting_v3_return` → `idle`。这种多级隐式兜底会导致 Manifest 中的拼写错误（如手抖配错名）被完全掩盖；同时，若 Manifest 中同时配置了互不兼容的 `followup_animation` 与 `on_complete`，现有逻辑无法识别冲突。在冻结基线中，当前 10 个 V3 Showcase Manifest 均显式声明了 `result_meta.followup_animation = "stone_cutting_v3_return"` 与 `manifest.on_complete = "stone_cutting_v3_return"`，若加工系统不加区分地直接沿用，将导致连贯加工工位交接动作无法接入。

### 2.2 加工模式如何保证“一次抽样、动画与发料严格同源”

**强制规约（设计提议）**：加工编排器（`CraftingOrchestrator`）在启动含切石前置的任务时，**绝不调用 `play_animation("stone_cutting_v3_base")` 单独起播，也绝不自行新建第二套未受控的随机数发生器**，而是执行如下 10 步原子流程：

```mermaid
sequenceDiagram
    participant U as 玩家/触发器
    participant O as CraftingOrchestrator
    participant M as MaterialCatalog
    participant R as AnimationRegistry
    participant C as FlorkAnimationController
    participant S as CraftingJobState

    U->>O: start_cutting_for_craft(raw_material_id, mode)
    Note over O: 【第 1-2 步】执行 14 项全要素硬准入校验，构建当前模式专属的 Eligible Showcase Pool
    O->>R: 查询所有 stone_cutting_v3_showcase_* 动画、Manifest 及 pipeline_next_animation 候选
    O->>M: 交叉校验 result_id 映射、主副材料 ACTIVE 状态、正整数类型安全与静态资源三层完整性
    alt Eligible Showcase Pool 为空
        O-->>U: 返回结构化错误 ERR_NO_ELIGIBLE_SHOWCASE (Fail-Closed, 绝不启动 Base)
    else Eligible Showcase Pool 非空 (全部候选 100% 具备物料闭环与模式专属后续动画)
        Note over O: 【第 3-4 步】检查控制器非忙碌态 & 校验 Debug 固定分支合规性
        alt Debug 分支已设置但不在 Eligible Pool 中
            O-->>U: 返回错误 ERR_DEBUG_SHOWCASE_NOT_ELIGIBLE (严禁切换随机, 严禁绕过播放)
        else Debug 合规或正常随机
            Note over O: 【第 5-6 步】执行唯一一次抽样，固化权威三元组
            O->>C: sample_eligible_showcase_v3(eligible_pool) [唯一一次抽样!]
            Note over C: 复用控制器受控 RNG, 严格在 Eligible Pool 内部抽样
            C-->>O: 返回唯一权威 sampled_anim_id, sampled_result_id, pipeline_next_animation
            Note over O: 【第 7 步】构造 draft_job 内存草稿 (零库存扣减、零材料入库)
            O->>S: stage_draft_job(sampled_result_id, material_manifest, pipeline_next_animation)
            alt 模式 A：连贯加工 (MODE_CONTINUOUS，显式编排 craft_handoff_from_cut)
                Note over O: 【第 8 步】启动动画序列 (显式序列编排优先于 Manifest on_complete)
                O->>C: play_sequence(["stone_cutting_v3_base", sampled_anim_id, pipeline_next_animation])
                Note over C: _sequence_queue 非空 → 拦截 base 兜底重抽 & 拦截 showcase.on_complete
            else 模式 B：两段解耦 (MODE_DECOUPLED，切完入库复用 stone_cutting_v3_return)
                O->>C: play_sequence(["stone_cutting_v3_base", sampled_anim_id, pipeline_next_animation])
            end
            alt play_sequence 返回 true
                Note over O: 【第 9 步】原子提交 active_job = draft_job，扣减原石，置 CUTTING 态
                O->>S: commit_job()
                Note over O: 【第 10 步】Showcase 播完后原子结算主材料与全部副产物入库，队列顺畅衔接 pipeline_next_animation
            else play_sequence 返回 false (被抢占/阻断)
                Note over O: 【回滚】丢弃 draft_job，零扣原石，返回 ERR_CONTROLLER_BUSY
                O->>S: rollback_draft()
            end
        end
    end
```

**关键收益**：
- **全要素前置准入消除随机失败**：抽样前对动画、元数据、主材料、副产物及物理资产执行 14 项硬准入校验，彻底杜绝运行时因材料缺失导致的偶发性任务崩溃。
- **Debug 固定分支与随机分支同权合规**：Debug 固定分支必须 100% 属于合规候选池，未合规时直接拒止，杜绝“调试期能播、运行期报错”的隐形 Bug。
- **100% 杜绝二次抽样与双 RNG 冲突**：建议 J3 抽象 `sample_eligible_showcase_v3(eligible_pool)` 接口，直接注入控制器现有的受控 RNG（`_showcase_v3_rng`），严禁创建第二套随机数发生器。
- **独立模式零破坏**：原有点击桌宠 / 按 `Space`/`C`/`B` 调用的原版交互保持原有代码路径不变；仅加工流水线接入此严格契约。

### 2.3 抽样前合规池（Eligible Showcase Pool）与单次抽样不变式（最终准入闭环）

与独立演示模式不同，加工系统将切石结果与库存、资产和配方强绑定。为彻底杜绝“盲目抽样抽中无效分支后被迫任务失败”的运行期缺陷，必须将安全校验移至抽样发生之前，并确立不可动摇的单次抽样不变式：

#### 2.3.1 三项核心准入缺陷与修复设计契约（Review Fix 03 核心规范）

##### P1-01：Debug 固定分支必须经过 Eligible Pool
- **统一准入约束**：加工模式在执行抽样前，必须首先完成 `Eligible Showcase Pool` 的构建与全要素校验。
- **严格在池校验**：若测试人员或开发环境设置了 Debug 固定分支（`_debug_fixed_showcase_v3_id != ""`）：
  - 必须校验该目标分支是否**完整存在于已构建的 `Eligible Showcase Pool` 中**；
  - 若目标分支不在合规池中（如该分支未映射物料、物料为 `DISABLED`/`UNRESOLVED`、或对应副产物配置损坏），**直接中止流程并返回结构化错误代码 `ERR_DEBUG_SHOWCASE_NOT_ELIGIBLE`**；
  - **严禁**自动降级切换为随机抽样；
  - **严禁**绕过合规校验直接强行播放 Base 或 Showcase 动画；
  - **同权原则**：Debug 固定分支与普通随机分支共享同一套准入规则，没有任何特权跳过材料与资产检查。
- **接口与 RNG 规范**：
  - 建议 J3 提供独立的加工模式抽样接口：`sample_eligible_showcase_v3(eligible_pool: Array[Dictionary]) -> Dictionary`；
  - 该接口必须继续复用 `FlorkAnimationController` 现有的受控伪随机发生器 `_showcase_v3_rng`（尊重已设置的随机种子），**严禁创建第二套随机数发生器**；
  - 保留原有独立桌宠模式下 `sample_stone_cutting_v3_showcase()` 的既有逻辑，完全不破坏原桌宠交互与调试功能。

##### P1-02：副产物完整准入、数量严格类型安全与三层资源校验
仅校验 `primary_material_id` 不足以为发料事务提供安全背书。每个候选分支必须同时通过以下 10 项严密校验方可入池：
1. `primary_material_id` 必须在 `material_catalog.materials` 中存在明确注册；
2. 主材料状态必须显式为 `ACTIVE`（处于 `DISABLED` 或未裁决 `UNRESOLVED` 态均直接拒止）；
3. **主材料产出数量严格正整数安全检查**：统一执行 `typeof(quantity) == TYPE_INT and quantity >= 1` 规则（具体代码为 `typeof(primary_entry.get("quantity")) == TYPE_INT and primary_entry.get("quantity") >= 1`，严禁使用 `int(quantity) >= 1`，杜绝浮点数截断或字符串隐式转换掩盖非法数据）；
4. `auto_byproducts` 必须为合法 `Array`（若无副产物则必须为合法空数组 `[]`，不可为 `null` 或未定义）；
5. 数组中每一个副产物的 `material_id` 均必须在 `material_catalog.materials` 中存在明确注册；
6. 数组中每一个副产物材料的状态均必须显式为 `ACTIVE`；
7. **副产物产出数量严格正整数安全检查**：数组中每一个副产物均必须满足 `typeof(quantity) == TYPE_INT and quantity >= 1` 规则（具体代码为 `typeof(byprod_entry.get("quantity")) == TYPE_INT and byprod_entry.get("quantity") >= 1`）；
8. 每个参与产出的材料（主材料与所有副产物）必须在 Material Catalog 中声明了非空且合法的 `asset_id`；
9. **静态资产三层完整性校验**：每个材料声明的资源路径（统一采用 `res://` 约定）必须完整通过以下三层检验：
   - **第一层：文件物理存在性检查（File Existence Check）**：`FileAccess.file_exists(res_path) == true`，确保底层工程磁盘或 PCK 文件系统存在该物理文件；
   - **第二层：Godot 资源加载与解码检查（Resource Load & Decode Check）**：`ResourceLoader.load(res_path) != null`（或 `Image.load_from_file(...)` 成功），确保非 0 字节空文件、非损坏二进制，PNG 头部与数据流可被正常解码为纹理；
   - **第三层：PNG Alpha 与尺寸规范检查（Alpha & Dimension Specification Check）**：图像尺寸对齐标准规范，像素透明度严格符合 `{0, 255}` 硬 Alpha 规范，杜绝半透明抗锯齿脏边缘或尺寸形变；
10. 不允许存在任何重复、悬空、递归或未裁决的产出物料引用。

**产出数量（Quantity）严格类型安全规约（7 种边界条件判定）**：
为防止代码中类型强转（如 `int("1")`、`int(1.5) -> 1`）隐式掩盖非法数据，系统对主材料及所有副产物的 `quantity` 执行如下不可妥协的判定矩阵：

| 序号 | 测试输入 | 类型判定结果 | 准入判定 | 处置说明 |
|---:|---|---|---|---|
| **1** | `quantity = 1`（或 `> 1` 整数） | `typeof == TYPE_INT` 且 `>= 1` | **通过 (PASS)** | 合法正整数，正常准入 |
| **2** | `quantity = 0` | `typeof == TYPE_INT` 但 `< 1` | **拒绝 (FAIL)** | 非正数，拒加入池，记 `ERR_INVALID_OUTPUT_QUANTITY` |
| **3** | `quantity = -1`（负整数） | `typeof == TYPE_INT` 但 `< 1` | **拒绝 (FAIL)** | 负数非法，拒加入池，记 `ERR_INVALID_OUTPUT_QUANTITY` |
| **4** | `quantity = 1.5`（浮点数） | `typeof == TYPE_FLOAT != TYPE_INT` | **拒绝 (FAIL)** | 浮点数非法，严禁隐式整型截断，记 `ERR_INVALID_OUTPUT_QUANTITY` |
| **5** | `quantity = "1"`（数字字符串） | `typeof == TYPE_STRING != TYPE_INT` | **拒绝 (FAIL)** | 字符串非法，严禁隐式类型转换，记 `ERR_INVALID_OUTPUT_QUANTITY` |
| **6** | `quantity = null`（空指针） | `typeof == TYPE_NIL != TYPE_INT` | **拒绝 (FAIL)** | 空值非法，拒加入池，记 `ERR_INVALID_OUTPUT_QUANTITY` |
| **7** | `quantity` 字段缺失（未声明） | 获取默认值为 `null`，类型不符 | **拒绝 (FAIL)** | 字段缺失，拒加入池，记 `ERR_INVALID_OUTPUT_QUANTITY` |

**准入检查层级区分与运行时异常处理**：
- **静态资产三层准入检查**：在合规池构建阶段完成物理存在、资源解码与规范校验，任何一层失败则该候选分支**不得入池**；
- **材料目录准入检查**：在合规池构建阶段完成 ID 注册、状态字段与严格正整数检查，失败则该候选分支**不得入池**；
- **运行时资源加载失败**：若在抽样通过后的运行时发生罕见底层 IO 损坏或内存耗尽，编排器必须**立即触发 Fail-Closed 两阶段事务回滚（Rollback）**，向 UI 汇报环境异常，**绝对不允许在加载失败时重新抽样或补抽**！

新增结构化错误分类：
- `ERR_PRIMARY_MATERIAL_INVALID`：主材料未注册、状态非 ACTIVE 或元数据损坏；
- `ERR_BYPRODUCT_MATERIAL_INVALID`：副产物未注册、状态非 ACTIVE 或副产物列表格式非法；
- `ERR_MATERIAL_ASSET_MISSING`：主材料或副产物的 PNG 物理资产文件缺失、无法读取或损坏；
- `ERR_INVALID_OUTPUT_QUANTITY`：主材料或副产物的产出数量为 0、负数、浮点数、字符串或非整型。

##### P1-03：Followup 概念三层拆分、模式编排与严格决议契约
当前系统存在关键架构冲突：十个已冻结的 V3 Showcase Manifest 均已显式声明了 `result_meta.followup_animation = "stone_cutting_v3_return"` 与 `manifest.on_complete = "stone_cutting_v3_return"`。若简单规定“显式声明不可覆盖”，连贯加工模式将永远无法接入 `craft_handoff_from_cut`；若允许隐式覆盖，又将破坏 Manifest 配置的权威性。

为彻底厘清后续动作的控制边界，确立以下**三层概念分离与编排契约**：

1. **三层概念清晰拆分**：
   - **`manifest_followup`（原始资产声明）**：冻结在各个 V3 Showcase `manifest.json` 中的只读字段（目前 10 个分支均为 `"stone_cutting_v3_return"`）。这是资产层对单段动画自身完整性的静态描述，**绝不修改、不覆写任何冻结 Manifest**。
   - **`standalone_followup`（独立模式后续动作）**：在独立切石桌宠模式下（快捷键 B、桌宠点击、无工单单播），控制器忠实执行 `manifest_followup`，即调用 `stone_cutting_v3_return` 收走切石机并回归 `idle`，保持原桌宠交互零破坏。
   - **`pipeline_next_animation`（加工模式专属编排后续）**：加工编排器（`CraftingOrchestrator`）根据当前业务模式在构建合规池时显式决议并绑定的权威后续动作：
     - **两段解耦模式（`MODE_DECOUPLED`）**：`pipeline_next_animation = "stone_cutting_v3_return"`（切完收切石机，玉石入库，回桌待机）；
     - **连贯加工模式（`MODE_CONTINUOUS`）**：`pipeline_next_animation = "craft_handoff_from_cut"`（切完不离桌，收走切石机但保留玉石在工位，转入选配方/后续加工）。

2. **显式序列编排（Explicit Sequence Orchestration）机制**：
   - 连贯加工模式采用 `craft_handoff_from_cut`，是通过编排器发起的**显式序列调用**实现的：
     `controller.play_sequence(["stone_cutting_v3_base", sampled_anim_id, pipeline_next_animation], false)`；
   - 经代码实证（Section 3.1 优先级 3），只要 `_sequence_queue` 非空，控制器在 Showcase 播完时会优先弹出队列中的下一段动画（`craft_handoff_from_cut`），从而自然拦截并覆盖 Manifest 自身的 `on_complete`（优先级 5）；
   - **规约定性**：该行为属于高级加工系统主动发起的**显式外部工作流调度（Explicit Sequence Orchestration）**，绝不属于底层的隐式回退或配置篡改，亦无需触动冻结资产 Manifest。

3. **严格准入规则（拒绝入池与确定性保证）**：
   - **模式上下文池构建**：`build_eligible_showcase_v3_pool(mode: CraftingMode)` 构建合规池时必须传入当前业务模式，或为候选条目明确保存经过严格验证的模式专属后续动作；
   - **模式目标动画缺失直接拒止**：若当前模式决议出的 `pipeline_next_animation` 在 `AnimationRegistry` 中不存在（例如连贯模式下 `craft_handoff_from_cut` 尚未注册），**该分支严禁入池，抛出结构化错误 `ERR_FOLLOWUP_ANIM_NOT_FOUND`**，严禁静默回退到 `return` 或 `idle`；
   - **Manifest 内部冲突严密检测**：若 Manifest 自身声明的 `manifest_followup` 与 `on_complete` 互相冲突且非空（例如一个写 `stone_cutting_v3_return`，另一个写其他不匹配动画），**判定为配置冲突，禁止入池，抛出 `ERR_FOLLOWUP_CONFIG_CONFLICT`**；
   - **单一确定性不变式**：在任何指定业务模式下，Eligible Pool 中的每个候选分支必须拥有且仅拥有**唯一的、已注册的、确定的 `pipeline_next_animation`**，绝不允许在同一模式下存在两个不确定或未决的后续流向。

> [!IMPORTANT]
> **最终 Followup 契约**：Eligible Showcase Pool 中的每一个候选分支，必须在入池前即具备**当前业务模式下唯一、明确、已注册、无冲突的最终 `pipeline_next_animation`**。

#### 2.3.2 统一合规准入检查矩阵（Unified Admission Matrix）

在构建 `Eligible Showcase Pool` 时，加工编排器必须针对每个候选展示分支依次执行以下 **14 项全要素硬准入检查**。任何一项检查失败，该分支立即被剔除出合规池，并记录结构化诊断：

| 序号 | 检查层级 | 检查内容 | 准入硬指标与规约 | 失败判定与结构化错误码 |
|---:|---|---|---|---|
| **1** | **Animation Registry** | Showcase 动画注册 | `registry.has_animation(anim_id) == true` | 剔除入池，记 `ERR_ANIMATION_NOT_REGISTERED` |
| **2** | **Manifest Integrity** | Manifest 结构完整性 | `manifest.json` 文件存在、JSON 合法且包含必要字段 | 剔除入池，记 `ERR_MANIFEST_INVALID` |
| **3** | **Result Metadata** | `result_meta` 字典有效性 | `typeof(meta.get("result_meta")) == TYPE_DICTIONARY` 且非空 | 剔除入池，记 `ERR_RESULT_META_INVALID` |
| **4** | **Result Identity** | `result_id` 显式非空 | `str(rmeta.get("result_id", "")) != ""`（严禁字符串截断推导） | 剔除入池，记 `ERR_MISSING_RESULT_ID` |
| **5** | **Material Mapping** | `result_id` 材料映射存在 | `result_id` 在 `material_catalog.result_to_material_map` 中存在 | 剔除入池，记 `ERR_UNMAPPED_RESULT_ID` |
| **6** | **Primary Material** | 主材料注册与状态 | 主材料在 `materials` 中注册且 `status == "ACTIVE"` | 剔除入池，记 `ERR_PRIMARY_MATERIAL_INVALID` |
| **7** | **Primary Quantity** | 主材料产出数量合法 | `typeof(primary_entry.get("quantity")) == TYPE_INT and primary_entry.get("quantity") >= 1`（严格正整数，拒止浮点/字符串/null） | 剔除入池，记 `ERR_INVALID_OUTPUT_QUANTITY` |
| **8** | **Byproducts List** | 副产物数组合法性与状态 | `auto_byproducts` 为合法 Array，每个副产物物料注册且 `status == "ACTIVE"` | 剔除入池，记 `ERR_BYPRODUCT_MATERIAL_INVALID` |
| **9** | **Byproduct Quantity**| 副产物产出数量合法 | 每个副产物 `typeof(byprod_entry.get("quantity")) == TYPE_INT and byprod_entry.get("quantity") >= 1`（严格正整数，拒止浮点/字符串/null） | 剔除入池，记 `ERR_INVALID_OUTPUT_QUANTITY` |
| **10**| **Asset Binding** | 产出物料资产绑定明确 | 主材料与所有副产物均包含非空有效的 `asset_id` | 剔除入池，记 `ERR_MATERIAL_ASSET_MISSING` |
| **11**| **Asset Availability**| 静态资产三层完整性 | 物理存在（`FileAccess.file_exists`）、资源正常解码（`ResourceLoader.load`）、硬 Alpha 与尺寸合规 | 剔除入池，记 `ERR_MATERIAL_ASSET_MISSING` |
| **12**| **Branch Weight** | 分支权重合法性 | 权重配置合法（`float(weight) > 0.0`） | 剔除入池，记 `ERR_INVALID_WEIGHT` |
| **13**| **Followup Animation**| 模式专属后续动画合规 | 模式专属 `pipeline_next_animation` 已注册；Manifest 内部无冲突；严禁隐式回退 | 剔除入池，记 `ERR_FOLLOWUP_ANIM_NOT_FOUND` 或 `ERR_FOLLOWUP_CONFIG_CONFLICT` |
| **14**| **Debug Override** | Debug 指定分支在池验证 | 若启用 Debug 指定，该目标分支必须属于上述 1–13 项校验通过的合规池 | 拒止启动，直接返回 `ERR_DEBUG_SHOWCASE_NOT_ELIGIBLE` |

#### 2.3.3 单次抽样不变式（Single-Sampling Invariants）

在合规候选池建立完成后，整个切石加工链路必须无条件遵守以下单次抽样不变式：

1. **Eligible Pool 为空：直接返回结构化错误，禁止启动 Base**：
   若合规候选池为空（`eligible_pool.is_empty()`，例如所有分支均未配置物料映射或物料被全部禁用），编排器**直接返回结构化错误代码 `ERR_NO_ELIGIBLE_SHOWCASE`**，**绝对禁止启动 `stone_cutting_v3_base`**（无论是单播还是压入序列），不扣减任何原石库存，不产生任何脏状态。
2. **Eligible Pool 非空：只允许抽样一次**：
   在合规池非空的前提下，**只允许在 Eligible Showcase Pool 内部执行唯一一次加权随机抽样**（或命中通过 14 项准入的合法 Debug 固定分支）。
3. **抽样结果成为本次任务唯一权威 `result_id`**：
   该次抽样产出的 `sampled_result_id` 与 `sampled_anim_id` 立即成为本次加工任务**唯一且不可篡改的权威结果**。
4. **展示动画、材料生成和后续任务全部复用该结果**：
   随后的展示动画调用、库存材料生成、配方匹配及副产物结算必须 100% 全部复用该结果，杜绝任何分流计算或脱节发料。
5. **不允许因抽样后校验失败而重新抽样**：
   由于合规池已在抽样前完成了 100% 的静态与逻辑准入校验，池内每个候选分支均具备完整的材料与动画闭环。**系统绝对不允许在抽样后再因“材料映射失败”等原因触发重抽**（如遇运行时硬件或不可抗力致命异常，直接按 Fail-Closed 终止并回滚，严禁循环重抽）。
6. **不允许回退为单播 Base**：
   在任何校验失败、抽样失败或动画启动被抢占时，**绝对禁止**照搬独立模式 `animation_controller.gd:201-202` 的回退逻辑 `play_animation("stone_cutting_v3_base", false)`！空队列单播 `base` 会在播完时落入 `animation_controller.gd:629` 触发控制器的兜底二次抽样，彻底破坏“单次抽样”不变式，导致画面播出了开料结果而加工状态机既无任务又无对应材料。

#### 2.3.4 全流程 10 步调用链、Fail-Closed 门禁与两阶段提交 / 回滚策略

**加工模式 10 步标准化调度调用链**：
1. **构建 Eligible Pool**：结合当前业务模式（两段解耦 / 连贯加工），读取注册表与材料目录，对所有候选分支执行 14 项全要素硬准入校验（含严格正整数检查、三层资产完整性及模式专属 `pipeline_next_animation` 注册校验）；
2. **校验池状态**：检查过滤后合规条目数，若为空直接返回 `ERR_NO_ELIGIBLE_SHOWCASE`（拒止）；
3. **检查控制器状态**：确认控制器当前未处于长序列不可中断忙碌态，若忙碌返回 `ERR_CONTROLLER_BUSY`（拒止）；
4. **校验 Debug 固定分支**：若开启了 Debug 指定分支，校验其是否在合规池中，若不在返回 `ERR_DEBUG_SHOWCASE_NOT_ELIGIBLE`（拒止，严禁切换随机，严禁绕过）；
5. **执行单次抽样**：调用 `sample_eligible_showcase_v3(eligible_pool)`，基于控制器现有 RNG 执行唯一一次加权抽样；
6. **固化权威三元组**：提取并固化权威事实 `(sampled_anim_id, sampled_result_id, pipeline_next_animation)`；
7. **构造 draft_job 草稿**：在内存中建立草稿对象（绑定 `pipeline_next_animation`），暂不扣原石、暂不写活跃任务状态、暂不派发材料；
8. **启动动画序列**：构造 `["stone_cutting_v3_base", sampled_anim_id, pipeline_next_animation]`，调用 `controller.play_sequence(seq, false)`；
9. **提交活跃任务**：仅当 `play_sequence` 返回 `true` 时，原子提交 `active_job = draft_job`，扣减输入原石，置状态为 `CUTTING`；若返回 `false` 立即丢弃草稿、零扣库存回退；
10. **结算发料与归位**：监听 `sampled_showcase_anim_id` 播完事件，原子派发主材料与全部副产物入库，队列顺畅衔接 `pipeline_next_animation`。

| 检查阶段 | 序号 | 校验项 | 触发失败条件 | 强制处置（Fail-Closed） |
|---|---:|---|---|---|
| **抽样前门禁** | **1** | **合规池准入校验** | `build_eligible_showcase_v3_pool()` 过滤后条目数 == 0 | **禁止抽样、禁止启动切石动画**，直接中止并返回 `ERR_NO_ELIGIBLE_SHOWCASE` |
| **抽样前门禁** | **2** | **主动作基座校验** | `not registry.has_animation("stone_cutting_v3_base")` | **禁止抽样、禁止启动切石动画**，直接中止并返回 `ERR_BASE_ANIM_NOT_FOUND` |
| **抽样前门禁** | **3** | **控制器状态校验** | 控制器当前处于不可中断播放状态（如正在播放其他长序列） | **禁止抽样、禁止启动切石动画**，直接中止并返回 `ERR_CONTROLLER_BUSY` |
| **抽样前门禁** | **4** | **Debug 分支在池校验**| 设置了 Debug 分支但该分支不在构建好的合规池中 | **禁止抽样、禁止启动切石动画**，直接中止并返回 `ERR_DEBUG_SHOWCASE_NOT_ELIGIBLE` |
| **抽样执行** | **5** | **合规单次抽样** | 在合规池中执行抽样；抽样返回值为空或不合法 | **禁止启动切石动画**，直接中止并返回 `ERR_SAMPLING_FAILED` |
| **启动前门禁** | **6** | **全量校验锁闭** | 上述门禁未全部通过前 | **严禁调用 `play_sequence()`**，严禁写入活跃任务状态或扣减任何输入原石 |
| **启动执行** | **7** | **严禁单播 Base** | 任何前置校验或抽样未通过时 | **绝对禁止**调用 `play_animation("stone_cutting_v3_base", false)` 降级偷跑 |
| **运行时处置** | **8** | **原子提交与回滚** | `play_sequence()` 返回 `false` 或播放中途被强行中断（`preempted`/`stopped`） | 触发两阶段事务回滚（见下方策略） |

**任务状态与动画启动的两阶段提交 / 回滚策略（Design Proposal）**：
1. **Stage（预备草稿）**：合规池抽样产出唯一的 `sampled_result_id` 后，仅在内存中构造临时 `draft_job`（记录 `sampled_result_id`、`sampled_anim_id`、主材料与全部副产物清单），**不扣减原石库存、不写入 `active_job`、不派发材料入库事件**。
2. **Start（发起播放）**：构造包含完整已校验动画 ID 的强类型 `Array[String]`（`["stone_cutting_v3_base", sampled_anim_id, pipeline_next_animation]`），执行 `var started := controller.play_sequence(seq, false)`。
3. **Commit（仅启动成功提交）**：仅当 `started == true` 时，才原子提交 `active_job = draft_job`、扣减对应输入原石（如适用）、将 `pipeline_status` 置为 `CUTTING`；材料正式入库与副产物结算延后至 `sampled_showcase_anim_id` 播放完毕（`animation_finished(sampled_showcase_anim_id, "chained" | "completed")`）时执行。
4. **Rollback（启动失败或中途异常回滚）**：
   - 若 `started == false`：立即丢弃 `draft_job`，保持 `active_job = null`、`pipeline_status = IDLE`，零库存扣减、零残留 `sampled_result_id`，向 UI 发出结构化拒绝原因。
   - 若在 `CUTTING` / `SHOWCASING` 阶段中途收到 `animation_finished(_, "preempted" | "stopped")`：立即将 `pipeline_status` 置为 `ABORTED`，清空未结算的 `pending_byproducts` 与 `active_job`，已预扣原石按“未完成回退”归还（或按后续经营规则明确记账），**绝不允许在未播完展示时凭空发放成品或残留半截任务状态**。

### 2.4 原石输入与 V3 Base 视觉契约（Visual Contract）

经代码实证（`tools/build_stone_cutting_v3.py:405`），冻结的共享主动作 `stone_cutting_v3_base`（56 帧）**全程固定加载并渲染 `assets/gems/rough_stones/raw_round_egg.png`（水石圆卵苔皮毛石）**。由此确立以下不可违背的视觉契约：

1. **V3 的真实能力边界（Observed Fact）**：当前 Stone Cutting V3 是**“通用原石随机开料演示”**，而不是“针对玩家任意指定不同外皮/形状原石（如 `raw_flat_elongated`、`raw_angular_crest`、`raw_medium_block`、`raw_small_pebble`）的物理对应切石模拟”。
2. **MVP 阶段强制约束**：在 MVP（J2/J3）阶段，**严禁**在交互界面中允许玩家选择与 V3 Base 视觉不符的特定原石类型（例如选中扁长黄皮板料或棱角黑乌砂）后仍直接播放当前固定绘制 `raw_round_egg.png` 的 `stone_cutting_v3_base`，以免造成明显的图文穿帮与物理割裂。MVP 切石入口必须限定为**单一“通用水石毛料 / 随机开料”输入**（UI 图标与语义对齐 `raw_round_egg.png`）。
3. **未来扩展“指定原石加工”的合规路径**：如果后续阶段（J4+）决定支持按原石种类区分切石（例如选扁长板料高概率出手镯料、选黑乌砂高风险赌老坑），**绝对不得通过修改或覆盖已冻结的 `stone_cutting_v3_base` 来解决**，必须选择以下独立扩展方案之一：
   - **扩展方案 A（多 Base 一级目录分支）**：在 `assets/animations/` 下新建独立一级目录（如 `stone_cutting_v4_base_flat`、`stone_cutting_v4_base_black`、`stone_cutting_v4_base_gray`），按输入原石 `asset_id` 路由到视觉一致的 Base 动画；
   - **扩展方案 B（空夹具 Base + 动态原石叠层）**：新建独立的无石夹具动画目录，由帧事件驱动原石贴图在夹具中的坐标同步，实现一套动画承载多款原石（与决策 #5 动态叠层架构一并评估）。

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

**推荐演进方案（`RECOMMENDED`，最终选型待研究者在第八节决策 #6 拍板）**：
- **J2/J3 第一阶段（MVP 垂直切片，建议优先方案 2）**：建议优先采用方案 2（**库存解耦两段式**），因为切石后可直接复用冻结的 `stone_cutting_v3_return`，零额外 Handoff 帧即可跑通“切石 → 单一 `result_id` 入库 → 选配方 → 打磨/雕刻/展示 → `craft_workbench_return` → `idle`”闭环（若研究者决定在 MVP 直接走连贯流水线，则前置制作方案 3 的 Handoff/Wait 动画）。
- **J3/J4 增强阶段（无缝连贯加工模式，方案 3）**：新增 `craft_handoff_from_cut`（10–12 帧）与 `craft_wait_recipe_select`（`hold` 模式），通过 `play_sequence()` 队列拦截 `on_complete`，支持“切完不离桌、直接收切石机转入加工”的无缝演出。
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
      "status": "ACTIVE",
      "asset_id": "split_face_showpiece",
      "hold_asset_id": "split_holdable_half",
      "asset_path": "res://assets/gems/rough_stones/split_face_showpiece.png",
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
      "status": "ACTIVE",
      "asset_id": "proc_vivid_emerald_ingot",
      "asset_path": "res://assets/gems/processed_stones/proc_vivid_emerald_ingot.png",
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
      "status": "ACTIVE",
      "asset_id": "split_pair_dud_gray",
      "asset_path": "res://assets/gems/rough_stones/split_pair_dud_gray.png",
      "material_type": "plain_gray_rock",
      "material_state": "WASTE_SCRAP",
      "quality_tier": "scrap",
      "requires_pre_processing": false,
      "eligible_recipes": ["rcp_dispose_dud_scrap"]
    },
    {
      "material_id": "mat_waste_table_debris",
      "display_name": "切石台碎石杂渣",
      "status": "ACTIVE",
      "asset_id": "scrap_table_debris",
      "asset_path": "res://assets/gems/rough_stones/scrap_table_debris.png",
      "material_type": "debris_scrap",
      "material_state": "WASTE_SCRAP",
      "quality_tier": "scrap",
      "requires_pre_processing": false,
      "eligible_recipes": ["rcp_dispose_dud_scrap"]
    },
    {
      "material_id": "mat_waste_crust_chips",
      "display_name": "剥落废皮碎壳",
      "status": "ACTIVE",
      "asset_id": "scrap_crust_chips",
      "asset_path": "res://assets/gems/rough_stones/scrap_crust_chips.png",
      "material_type": "crust_scrap",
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
      "material_match_confidence": "VERIFIED",
      "process_chain_confidence": "PROPOSED",
      "confidence": "PROPOSED",
      "input_materials": [
        {
          "accepted_material_ids": ["mat_imperial_core_block", "mat_vivid_emerald_ingot", "mat_multifacet_jade_block"],
          "required_state": "ROUGH_BLOCK_SKINNED",
          "quantity": 1
        }
      ],
      "external_accessories": [],
      "intermediate_assets": [
        { "asset_id": "proc_polished_oval_preform", "status": "EXISTING" }
      ],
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
      "material_match_confidence": "VERIFIED",
      "process_chain_confidence": "PROPOSED",
      "confidence": "PROPOSED",
      "input_materials": [
        {
          "accepted_material_ids": ["mat_deep_oldmine_block"],
          "required_state": "ROUGH_BLOCK_SKINNED",
          "quantity": 1
        }
      ],
      "external_accessories": [],
      "intermediate_assets": [
        { "asset_id": "proc_bangle_slab_deep", "status": "PROPOSED_MISSING" },
        { "asset_id": "proc_bangle_ring_rough_deep", "status": "PROPOSED_MISSING" }
      ],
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
  "pipeline_next_animation": "craft_handoff_from_cut",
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
    J3["Phase J3：数据配置与运行编排层\ndata/jade_crafting/*.json + scripts/crafting/*\n单次抽样 Fail-Closed 联调 + MVP 垂直切片验收"]
    J4["Phase J4：四类专精与可选连贯 Handoff 扩展\ncraft_handoff_from_cut / wait(hold) + 手镯掏芯/雕刻/打孔/镶嵌"]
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
| **J3（数据层 + 垂直切片代码）** | J2 完成至少 1 条端到端动作组（建议：废石清扫线 + 帝王绿蛋面线） | 落地 `data/jade_crafting/*.json` 与 `scripts/crafting/*`，打通单次抽样 Fail-Closed → 材料生成 → 选配方 → 加工 → 成品入库 | 独立 V3 模式回归 100% 保留；单次抽样 500 次一致性与 Fail-Closed 失败回滚自动化测试通过；升级 `test_01` 为文件级冻结校验 |
| **J4（连贯 Handoff + 四类专精）** | J3 垂直切片稳定 | 按研究者决策补齐 `craft_handoff_from_cut`、`craft_wait_recipe_select (hold)` 及 A/B/C/D 专精动作与配件素材 | 四类全配方（含经研究者裁决解锁后的高冰/双色/散珠）可完整演绎 |
| **J5（摊位经营闭环）** | J4 完成 | 接入 `greet_customer`、`celebrate_sale`、`prop_payment_sign` 与价格/品级标签系统 | 完整桌宠“切石 → 加工 → 展示 → 售卖 → 清洁”日常循环 |

---

## 八、尚需研究者确认的关键决策事项（Open Decisions — 全部保持开放待拍板）

> **治理声明**：以下 7 项决策**目前均处于未决状态（OPEN / PENDING RESEARCHER DECISION）**。标注 `RECOMMENDED` 的选项仅代表架构师基于当前资产与最小改造成本提出的建议方案，**并非已批准事实**；最终拍板权完全保留给研究者。在研究者明确批复前，不得进入 J2 动画制作或 J3 代码实现。

1. **`icy_slice` 严重视觉-语义错位裁决（`UNRESOLVED #1` · 状态：`OPEN`）**：
   - 现状：V3 `stone_cutting_v3_showcase_icy_slice` 冻结动画实际绘制了褐皮绿面石板 `proc_cut_single_slab.png`，而仓库中真正的高冰飘花 `proc_icy_blue_flower.png` 与纯高冰 `proc_icy_clear_crystal.png` 未接入 V3，导致 `prod_bangle_icy_clear.png` 断链。
   - 候选选项：
     - **A.** 数据层按语义将 `icy_slice` 映射至 `mat_icy_blue_flower`（容忍 V3 展示图视觉旧债，留待 V4 修复）；
     - **B. (`RECOMMENDED`)** 严格尊重 V3 现有像素视觉（避免图文撒谎），`icy_slice` 映射为绿面切板，另为高冰料开辟独立获取途径（如高阶开窗鉴石或新增 V4 切石分支）。
2. **`prod_bangle_two_tone`（绿+黄翡双色镯）原料缺口裁决（`UNRESOLVED #2` · 状态：`OPEN`）**：
   - 现状：全仓无任何黄翡/黄加绿原石或半成品素材。
   - 候选选项：
     - **A.** 在 J2 新增 1 套黄加绿原石/半成品素材并接入后续扩展池；
     - **B. (`RECOMMENDED`)** 暂将该成品标记为“远期/特殊事件解锁”，首版 MVP 不纳入基础配方池，待补齐黄翡原料后再解冻。
3. **`prod_round_beads_set`（含紫罗兰珠的 4 色散珠）缺紫料裁决（`UNRESOLVED #3` · 状态：`OPEN`）**：
   - 现状：该图含 1 颗明显紫珠（27 px 紫色），而 `proc_pastel_spring_cube.png` 实测 0 紫色，全仓无紫料源。
   - 候选选项：
     - **A.** 新增紫罗兰/真春彩半成品以支撑混色散珠；
     - **B. (`RECOMMENDED`)** 新增单一翠绿色散珠图 `prod_green_beads_set` 承接纯绿边角料，将混色 `prod_round_beads_set` 保留为高阶混料合成产物（待补齐紫料后开放）。
4. **`cracked_mixed`（裂纹杂色瑕疵料）拆解回收策略（状态：`OPEN`）**：
   - 现状：`cut_half_moss_broke.png` 视觉上呈干灰裂纹石，与“局部微翠”文案有轻度落差。
   - 候选选项：
     - **A. (`RECOMMENDED`)** 允许经 `craft_salvage_sort` 低概率/固定拆出微量 `scrap_jade_splinters`（同时主产废渣），从而在玩法上区分于纯废石 `dud_plain`；
     - **B.** 与 `dud_plain` 统一视作废料，直接走 `cleaning_stall` 清扫，不产任何可回收绿碎料。
5. **成品展示动画的渲染架构选择（预烘帧 vs 动态叠层 · 状态：`OPEN`）**：
   - 现状：现有 `FlorkAnimationController` 是单 `AnimatedSprite2D` 预烘全画面帧（`480×280`）。16 种成品若逐一预烘独立展示目录，将新增 16 个动画目录。
   - 候选选项：
     - **A. (`RECOMMENDED`)** 在 J3 为 `PetScene` 增加受 `manifest.json` 帧事件（`frames[].events`）驱动的 **`OverlayGemSprite` 子节点**，以 1 组通用 `craft_product_showcase` 动画动态承载全部 16 件成品与半成品；
     - **B.** 坚持纯预烘全画面帧规范，按需分批为每类或每件成品制作独立一级动画目录。
6. **切石转加工的交互节奏选型（状态：`OPEN`）**：
   - 候选选项：
     - **A. (`RECOMMENDED` for MVP)** 先采用 **方案 2（库存解耦两段式）**：切石复用冻结 `stone_cutting_v3_return` 将材料入库，玩家随时从仓库选料开做，零 Handoff 新帧最快跑通垂直切片；
     - **B.** 直接在首版制作 `craft_handoff_from_cut` + `craft_wait_recipe_select (hold)`，一步到位走 **方案 3（切后不离桌连贯加工）**。
7. **分支基线与后续 J2 开工基线确认（状态：`OPEN`）**：
   - 现状：本次四份 J0/J1 文档已在独立审阅分支 `docs/jade-crafting-j0-j1`（基于 `origin/main` `0188097`）完成修订；原本地旧分支 `jade_crafting_design` 与本地 `main` 仍停留于 `f48ec40`。
   - 待确认：请研究者审阅验收本分支并确认是否合入 `main`，以及是否以对齐 `origin/main` 后的最新 `main` 作为 J2 独立开发分支的唯一起点。

---

## 九、Phase J3 自动化测试用例设计规范（Test Suite Specification — 供 J3 落地实现）

> **工程定位声明**：本节为 Phase J3 自动化测试套件的**规范设计契约**。当前阶段（J0/J1）仅完成测试用例的设计与断言定义，**尚未编写实际测试脚本，尚未修改生产代码**。在 J3 正式立项后，测试工程师应依据本契约在 `tests/test_crafting_orchestrator.py`（或 Godot GUT 单元测试）中实现以下 17 项全覆盖用例。

### 9.1 测试用例矩阵总览

| 用例 ID | 测试名称 | 验证关注点 | 预期核心断言 |
|---|---|---|---|
| **TC-01** | `test_sampling_normal_random` | 正常加权随机抽样 | Eligible Pool 全要素通过；任务生命周期仅抽样 1 次；动画与物料严格同源；固化 pipeline_next_animation |
| **TC-02** | `test_sampling_debug_eligible` | 合规 Debug 固定分支 | Debug 分支在池中；100% 精确命中指定分支；产出材料与指定分支严格一致 |
| **TC-03** | `test_sampling_debug_ineligible` | Debug 指定分支不合规 | 拒绝起播，返回 `ERR_DEBUG_SHOWCASE_NOT_ELIGIBLE`；严禁偷跑或降级随机 |
| **TC-04** | `test_admission_primary_material_missing` | 主材料在 Catalog 缺失 | 准入矩阵拦截，该分支不得入池，记录 `ERR_PRIMARY_MATERIAL_INVALID` |
| **TC-05** | `test_admission_primary_material_disabled` | 主材料处于 DISABLED 态 | 准入矩阵拦截，该分支不得入池，记录 `ERR_PRIMARY_MATERIAL_INVALID` |
| **TC-06** | `test_admission_primary_material_unresolved`| 主材料处于 UNRESOLVED 态 | 准入矩阵拦截，未裁决分支不得入池，记录 `ERR_PRIMARY_MATERIAL_INVALID` |
| **TC-07** | `test_admission_byproduct_missing` | 副产物物料在 Catalog 缺失 | 准入矩阵拦截，该分支不得入池，记录 `ERR_BYPRODUCT_MATERIAL_INVALID` |
| **TC-08** | `test_admission_byproduct_disabled` | 副产物物料处于 DISABLED 态 | 准入矩阵拦截，该分支不得入池，记录 `ERR_BYPRODUCT_MATERIAL_INVALID` |
| **TC-09** | `test_admission_quantity_strict_integer_type` | 产出数量严格整型与正整数测试 | `typeof(quantity) == TYPE_INT and quantity >= 1` 覆盖 7 种边界测试断言（1 通过；0, -1, 1.5, "1", null, 缺失 均拒绝），记录 `ERR_INVALID_OUTPUT_QUANTITY` |
| **TC-10** | `test_admission_primary_asset_missing` | 主材料 PNG 静态资产三层完整性 | 物理存在、资源解码、Alpha与尺寸规范；失败记录 `ERR_MATERIAL_ASSET_MISSING` |
| **TC-11** | `test_admission_byproduct_asset_missing` | 副产物 PNG 静态资产三层完整性 | 物理存在、资源解码、Alpha与尺寸规范；失败记录 `ERR_MATERIAL_ASSET_MISSING` |
| **TC-12** | `test_admission_pipeline_next_declared_not_found`| 模式专属后续动画缺失与不可达 | 连贯模式下 craft_handoff_from_cut 未注册或配置缺失拦截，禁止隐式回退，记录 `ERR_FOLLOWUP_ANIM_NOT_FOUND` |
| **TC-13** | `test_admission_followup_and_on_complete_conflict` | Manifest 内部后续配置冲突 | followup 与 on_complete 冲突检测拦截，禁止矛盾流向，记录 `ERR_FOLLOWUP_CONFIG_CONFLICT` |
| **TC-14** | `test_sampling_eligible_pool_empty` | 合规候选池为空 | 拒绝启动，返回 `ERR_NO_ELIGIBLE_SHOWCASE`；严禁单播 Base；零扣原石 |
| **TC-15** | `test_transaction_start_failed` | 抽样后启动失败 (被更高优先级抢占) | 丢弃 draft_job；零扣库存；任务状态归还为 IDLE；严禁残留脏数据 |
| **TC-16** | `test_transaction_preempted_during_playback`| 播放中途被外部强行中断 | 状态置 ABORTED；已预扣原石按未完成退回；绝对不发放半截产物 |
| **TC-17** | `test_legacy_standalone_v3_regression` | 现有独立桌宠模式回归验证 | 按键 B / 空格点击直接播放；原有兜底重抽与 Debug 行为 100% 保持 |

---

### 9.2 详细用例规格说明（Detailed Test Specifications）

#### TC-01: `test_sampling_normal_random`（正常加权随机抽样）
- **前置条件**：Material Catalog 与动画注册表均完成初始化，合规池构建出 10 个有效分支，未设置 Debug 固定分支。
- **执行动作**：调用 `orchestrator.start_cutting_for_craft("raw_round_egg", MODE_DISCOUPLED)`。
- **断言要求**：
  1. `eligible_pool.size() > 0`，且所有条目满足 14 项准入指标；
  2. 任务执行期间，控制器 RNG 仅被调用**恰好 1 次**；
  3. 最终产出的 `sampled_anim_id`、`sampled_result_id` 与生成的材料实例 ID 100% 同源；
  4. 固化的 `pipeline_next_animation` 精确契合当前业务模式（两段解耦模式对应 `stone_cutting_v3_return`）；
  5. 切割动画播放结束时，主材料及副产物数量准确入库。

#### TC-02: `test_sampling_debug_eligible`（合规 Debug 固定分支）
- **前置条件**：设置 `controller.set_debug_fixed_showcase_v3("deep_oldmine")`，该分支在合规池中存在且物料 ACTIVE。
- **执行动作**：发起切石加工任务。
- **断言要求**：
  1. 抽样结果必为 `stone_cutting_v3_showcase_deep_oldmine`；
  2. 产出的材料实例必为 `mat_deep_oldmine_block`；
  3. 副产物结算列表与 Catalog 声明完全吻合；
  4. 未产生任何重抽或警告。

#### TC-03: `test_sampling_debug_ineligible`（Debug 指定分支不合规）
- **前置条件**：设置 `controller.set_debug_fixed_showcase_v3("invalid_unmapped_showcase")`，该动画已注册但未在 Material Catalog 映射。
- **执行动作**：发起切石加工任务。
- **断言要求**：
  1. `orchestrator.start_cutting_for_craft()` 返回 `false`；
  2. 错误码断言为 `ERR_DEBUG_SHOWCASE_NOT_ELIGIBLE`；
  3. **严禁**自动降级切换至其他随机分支；
  4. **严禁**调用 `play_sequence()` 或 `play_animation()`；
  5. 原石库存无扣减，任务状态保持 `IDLE`。

#### TC-04 ~ TC-06: 主材料准入异常测试组
- **测试动作**：模拟 Material Catalog 中主材料缺失（TC-04）、主材料 `status == "DISABLED"`（TC-05）、主材料 `status == "UNRESOLVED"`（TC-06，如未决的 `icy_slice`）。
- **断言要求**：
  1. 该异常分支在 `build_eligible_showcase_v3_pool()` 中被**精准过滤排除**；
  2. 诊断日志准确记录 `ERR_PRIMARY_MATERIAL_INVALID`；
  3. 其余正常分支不受影响，若其他分支合规仍可正常抽样；
  4. 绝不会抽中被排除的异常分支。

#### TC-07 ~ TC-09: 副产物准入与数量类型安全测试组
- **测试动作**：模拟某分支的 `auto_byproducts` 中副产物 ID 未注册（TC-07）、副产物 `status == "DISABLED"`（TC-08）、主材料或副产物 `quantity` 非严格整型或非法数值（TC-09）。
- **断言要求**：
  1. 包含损坏副产物声明的分支被剔除出合规池；
  2. 分别记录 `ERR_BYPRODUCT_MATERIAL_INVALID` 与 `ERR_INVALID_OUTPUT_QUANTITY`；
  3. **TC-09 数量边界测试必须完整断言以下 7 种场景**（主材料与所有副产物均适用）：
     - `quantity = 1`（或有效正整数）：**断言通过 (PASS)**；
     - `quantity = 0`：**断言拒绝 (FAIL)**，抛出 `ERR_INVALID_OUTPUT_QUANTITY`；
     - `quantity = -1`：**断言拒绝 (FAIL)**，抛出 `ERR_INVALID_OUTPUT_QUANTITY`；
     - `quantity = 1.5`（浮点数）：**断言拒绝 (FAIL)**，严禁类型截断，抛出 `ERR_INVALID_OUTPUT_QUANTITY`；
     - `quantity = "1"`（数字字符串）：**断言拒绝 (FAIL)**，严禁隐式转换，抛出 `ERR_INVALID_OUTPUT_QUANTITY`；
     - `quantity = null`：**断言拒绝 (FAIL)**，抛出 `ERR_INVALID_OUTPUT_QUANTITY`；
     - `quantity` 字段缺失：**断言拒绝 (FAIL)**，抛出 `ERR_INVALID_OUTPUT_QUANTITY`；
  4. 杜绝发料时因数量类型不规范引发脏数据或底层异常。

#### TC-10 ~ TC-11: 静态资产三层完整性测试组
- **测试动作**：在测试环境中模拟某主材料（TC-10）或某副产物（TC-11）的静态 PNG 文件缺失、空文件损坏或尺寸/Alpha 通道违规。
- **断言要求**：
  1. **第一层（物理存在）**：若 `FileAccess.file_exists(path) == false`，准入校验拦截，抛出 `ERR_MATERIAL_ASSET_MISSING`；
  2. **第二层（资源解码）**：若文件为 0 字节损坏文件，`ResourceLoader.load(path) == null`，准入校验拦截，抛出 `ERR_MATERIAL_ASSET_MISSING`；
  3. **第三层（格式规范）**：若贴图尺寸不符或像素 Alpha 通道非 `{0, 255}` 硬透明度，静态质检拦截并拒绝入池；
  4. 该分支不得进入 Eligible Showcase Pool，杜绝运行时出现紫黑穿帮块或无法加载材质崩溃。

#### TC-12 ~ TC-13: 模式专属后续动画配置与冲突严格测试组
- **测试动作**：在连贯加工模式下模拟目标后续动画未注册（TC-12，如 `craft_handoff_from_cut` 缺失）；或在测试 Manifest 中同时声明了互斥的 `manifest_followup: "A"` 与 `on_complete: "B"`（TC-13）。
- **断言要求**：
  1. TC-12 拦截 `ERR_FOLLOWUP_ANIM_NOT_FOUND`，**断言控制器绝不静默兜底回退到 return 或 idle**，该候选分支直接拒绝入池；
  2. TC-13 拦截 `ERR_FOLLOWUP_CONFIG_CONFLICT`，断言 Manifest 内部冲突分支直接拒加入池；
  3. 入池分支在当前模式下的 `pipeline_next_animation` 必为唯一且已注册的确定性动画。

#### TC-14: `test_sampling_eligible_pool_empty`（合规候选池为空）
- **前置条件**：模拟所有 10 个分支因材料禁用全部未通过准入，合规池条目数为 0。
- **执行动作**：发起切石加工任务。
- **断言要求**：
  1. 立即返回 `ERR_NO_ELIGIBLE_SHOWCASE`；
  2. **绝对未调用** `play_animation("stone_cutting_v3_base", false)`；
  3. 原石库存零扣减，活跃任务为 `null`。

#### TC-15 ~ TC-16: 两阶段事务与异常中断测试组
- **测试动作**：模拟在单次抽样完成后，`play_sequence` 因动画总线忙碌返回 `false`（TC-15）；或在 `CUTTING` 中途外部调用 `stop_animation()` 强行打断（TC-16）。
- **断言要求**：
  1. TC-15 中 `draft_job` 立即被清理，原石未扣，不遗留脏数据；
  2. TC-16 中 `pipeline_status` 置为 `ABORTED`，触发回滚归还已扣原石，**绝对不发放材料或副产物**。

#### TC-17: `test_legacy_standalone_v3_regression`（原有独立桌宠模式全回归）
- **前置条件**：不开启加工编排器，通过独立桌面热键 `B` 或 UI 按钮触发 V3。
- **执行动作**：触发 `controller.trigger_stone_cutting_v3()` 与直接播 Base。
- **断言要求**：
  1. 原有控制器代码路径完整执行；
  2. 原有独立展示、音效、气泡及兜底回退行为 100% 保持原有表现；
  3. 独立模式与加工模式完全互不污染。
