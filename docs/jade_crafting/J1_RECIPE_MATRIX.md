# Phase J1：四类玉石成品加工配方矩阵与资产覆盖审计（`J1_RECIPE_MATRIX`）

> **文档状态**：Phase J1 配方设计交付物（Review Fix 01 修订版；仅设计文档，不创建任何实际配置、代码或新素材）  
> **设计原则**：以现有 [`assets/gems/finished_products/`](../../assets/gems/finished_products) 全量 **16 件**成品为终点反向推导配方；严禁仅因仓库存在成品 PNG 或原料与成品颜色相近，就默认其拥有已验证的完整加工路线。本版严格拆分**材料匹配可信度 (`material_match_confidence`)** 与**完整工艺链可信度 (`process_chain_confidence`)**，对尚无真实素材支持的中间坯料明确标注 `PROPOSED` 或 `UNRESOLVED`。  
> **关联文档**：[J0_ASSET_INVENTORY.md](J0_ASSET_INVENTORY.md) · [J0_RESULT_MATERIAL_MAPPING.md](J0_RESULT_MATERIAL_MAPPING.md) · [J1_PIPELINE_ARCHITECTURE.md](J1_PIPELINE_ARCHITECTURE.md)

---

## 一、配方覆盖度与三字段可信度分级标准

| 维度 | 等级 | 判定定义 |
|---|---|---|
| **资产覆盖度 (`asset_coverage`)** | `高覆盖` | 原料、至少 1 个中间坯料（或单步处置对象）、成品及主要场景/辅助道具均已有现成 PNG，仅缺加工动画或少量专用道具 |
| | `部分覆盖` | 原料与成品已有对应 PNG，但缺少关键中间加工坯料、专用工具道具或外部独立配件 PNG |
| | `低覆盖/缺源` | 缺少对应色系原材料 PNG 或上游 V3 切石入口断链，且中间坯料/配件同步缺失 |
| **材料匹配可信度 (`material_match_confidence`)** | `VERIFIED` | 输入材料与目标成品的色系、质地、视觉形态及 `04_stone_state_progression.png` 证据高度吻合，且上游 V3 切石入口明确（仅代表材料层匹配，**不代表工艺链已验证**） |
| | `PROPOSED` | 材料色系方向合理，但存在体量比例待确认、多候选源待定、需二级去皮/拆解规则确认或依赖外部配件 |
| | `UNRESOLVED` | 存在明确色系/入口缺口（缺黄翡料、缺紫罗兰料或 `icy_slice` 错绑导致高冰入口断链），在研究者裁定前不可冻结 |
| **工艺链可信度 (`process_chain_confidence`)** | `VERIFIED` | 从输入材料到输出产物的**全部工序环节**（所需中间坯料 PNG、关键加工工具道具、外部装配件及状态迁移）均有仓库真实静态素材支撑（无缺失中间坯、无缺失工具、无缺失外部配件），仅待 J2 制作动画帧 |
| | `PROPOSED` | 工艺工序设计符合玉石加工逻辑，但**缺少真实中间坯料 PNG、专用工具道具或外部独立配件**（尚无磁盘实图支撑），不得宣称完整工艺链已验证 |
| | `UNRESOLVED` | 上游原料缺失或切石入口断链，导致工艺链源头无法成立，且中间坯料/工具同样缺失 |
| **综合可信度 (`confidence`)** | `VERIFIED` / `PROPOSED` / `UNRESOLVED` | 保留的兼容汇总字段，严格执行**短板保守原则**：`min(material_match_confidence, process_chain_confidence)`。只要材料匹配或工艺链任一维度未获实图验证，综合可信度即不得标为 `VERIFIED` |

> **中间坯料状态标注约定**：下表 `intermediate_assets` 列中，凡当前仓库尚无对应 PNG 的规划中间坯料与外部配件，均显式标注 **`[PROPOSED，仓库暂缺]`** 或 **`[UNRESOLVED，仓库暂缺]`**，绝不与现有已入库资产混为一谈。

---

## 二、A 类：手镯加工配方矩阵（4 件成品）

**标准工艺链路**：
`选料 (stage_inspect_select)` → `切片取料 (stage_slice_slab)` → `画圈定线 (stage_mark_outline)` → `套筒掏芯 (stage_core_bangle)` → `内外圈修形 (stage_shape_rim)` → `粗磨 (stage_polish_coarse)` → `精磨抛光 (stage_polish_fine)` → `喷水清洗 (stage_wash_clean)` → `托盘展示 (stage_display_finish)`

| recipe_id | input_material | required_state | intermediate_assets | processing_stages | output_asset | byproducts | animation_requirements | asset_coverage | material_match_confidence | process_chain_confidence | confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `rcp_bangle_deep_round` | `mat_deep_oldmine_block`（`proc_deep_oldmine_block`，来源 V3 `deep_oldmine`） | `ROUGH_BLOCK_SKINNED` | **现有**：无专属手镯坯<br>**需新增**：`proc_bangle_slab_deep` `[PROPOSED，仓库暂缺]`、`proc_bangle_ring_rough_deep` `[PROPOSED，仓库暂缺]` | `stage_inspect_select` → `stage_slice_slab` → `stage_mark_outline` → `stage_core_bangle` → `stage_shape_rim` → `stage_polish_coarse` → `stage_polish_fine` → `stage_wash_clean` → `stage_display_finish` | `prod_bangle_deep_round` | `byprod_bangle_core_deep`（`[PROPOSED，仓库暂缺]` 镯芯）+ `scrap_jade_splinters` + `scrap_table_debris` | `stone_inspection`、`craft_slice_slab`、`craft_mark_outline`、`craft_bangle_coring`、`craft_bangle_shaping`、`jade_polishing_coarse`、`jade_polishing`、`craft_wash_rinse`、`craft_product_showcase` | **部分覆盖**（有原料/成品/记号笔/喷壶/托盘；缺全套手镯中间坯与掏芯/抛光工具） | **VERIFIED** | **PROPOSED**（缺手镯中间坯、掏芯钻具与抛光工具） | **PROPOSED** |
| `rcp_bangle_light_flat` | `mat_polished_cushion_bar`（`proc_polished_cushion_bar`）或 `mat_single_cut_slab` 去底皮板料（若 `icy_slice` 走实图方案）或 `mat_white_mist_block` | `ROUGH_BLOCK_SKINNED` 或 `PREFORM_POLISHED` | **现有**：`proc_polished_cushion_bar`（`04` 主线 2 展示其衔接扁镯）<br>**需新增**：`proc_bangle_slab_light` `[PROPOSED，仓库暂缺]`、`proc_bangle_ring_rough_light` `[PROPOSED，仓库暂缺]` | 同上（扁条平安镯内平外弧，`stage_shape_rim` 侧重磨平内圈） | `prod_bangle_light_flat` | `byprod_bangle_core_light`（`[PROPOSED，仓库暂缺]` 晴水镯芯 → 可衔接 `rcp_pendant_safety_buckle`）+ `scrap_table_debris` | 同上 | **部分覆盖**（条料 `proc_polished_cushion_bar` 已有，但扁条掏芯过渡图与掏芯工具缺失） | **PROPOSED** | **PROPOSED**（缺掏芯片料/粗环、掏芯钻具与抛光工具） | **PROPOSED** |
| `rcp_bangle_icy_clear` | `mat_icy_blue_flower`（`proc_icy_blue_flower`）或 `mat_icy_clear_crystal`（`proc_icy_clear_crystal`）— **当前均无 V3 切石入口！** | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_icy_blue_flower` / `proc_icy_clear_crystal`（静态图在库，但无切石入口）<br>**需新增**：`proc_bangle_slab_icy` `[UNRESOLVED，仓库暂缺]`、`proc_bangle_ring_rough_icy` `[UNRESOLVED，仓库暂缺]` | 同上 | `prod_bangle_icy_clear`（实图：高冰透底飘翠花镯） | `byprod_bangle_core_icy`（`[UNRESOLVED，仓库暂缺]` 高冰镯芯）+ `scrap_table_debris` | 同上 | **低覆盖/缺源**（半成品与成品色泽匹配，但 V3 `icy_slice` 错绑褐皮板导致上游入口断链） | **UNRESOLVED**（静态半成品色泽匹配但 V3 入口断链，待决策 #1） | **UNRESOLVED**（源头入口断链 + 缺手镯中间坯与掏芯工具） | **UNRESOLVED** |
| `rcp_bangle_two_tone` | **待定（缺失绿+黄翡双色原料）**；严禁用无黄翡的纯绿料或 `proc_pastel_spring_cube` 冒充 | `ROUGH_BLOCK_SKINNED`（需巧色皮肉双色料） | **现有**：无<br>**需新增**：`proc_two_tone_green_yellow` `[UNRESOLVED，仓库暂缺]` + 对应手镯坯 `[UNRESOLVED，仓库暂缺]` | 同上（画圈定线阶段强调“保黄翡巧色位”） | `prod_bangle_two_tone`（实图：绿+橙黄翡双色镯） | `byprod_bangle_core_green` `[UNRESOLVED，仓库暂缺]` + `scrap_table_debris` | 同上 | **低覆盖/缺源**（完全缺失黄加绿原材料与中间坯） | **UNRESOLVED**（全仓缺黄翡/黄加绿原料，待决策 #2） | **UNRESOLVED**（无源料 + 缺全部中间坯与掏芯工具） | **UNRESOLVED** |

### A 类资产覆盖拆解
- **已有素材支持**：切石机（`prop_stone_cutter` 可复用切片）、记号笔套装（`prop_marker_body`/`cap` 支持画圈）、喷水壶（`prop_spray_bottle` 支持清洗）、红绒托盘（`prop_jade_tray` 支持展示）、4 张手镯成品图。
- **需新画半成品**：至少 1 套通用或分色系的**手镯画线片料**、**掏芯粗镯环**、**独立镯芯（byproduct）**。
- **需新画工具道具与动作**：套筒掏芯钻具、修形磨头/抛光轮、`craft_bangle_coring`、`craft_bangle_shaping`、`jade_polishing`、`craft_wash_rinse`。

---

## 三、B 类：吊坠与玉牌加工配方矩阵（5 件成品）

**标准工艺链路**：
`切片 (stage_slice_slab)` → `画线 (stage_mark_outline)` → `轮廓切割 (stage_contour_cut)` → `修形/雕刻 (stage_carve_detail)` → `打孔 (stage_drill_hole)` → `打磨抛光 (stage_polish_fine)` → `穿绳配扣 (stage_string_cord)` → `展示 (stage_display_finish)`

| recipe_id | input_material | required_state | intermediate_assets | processing_stages | output_asset | byproducts | animation_requirements | asset_coverage | material_match_confidence | process_chain_confidence | confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `rcp_pendant_plaque` | `mat_vivid_emerald_ingot`（来自 `split_pair` / `imperial_round` / `windowed_good` 去皮）或 `mat_deep_oldmine_block` 或 `mat_multifacet_jade_block` | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_polished_cushion_bar`、`proc_polished_oval_preform`（近似牌坯）<br>**需新增**：`proc_plaque_blank_raw` `[PROPOSED，仓库暂缺]` + `ext_gold_bail_red_cord` `[PROPOSED，仓库暂缺]` | `stage_slice_slab` → `stage_mark_outline` → `stage_contour_cut` → `stage_polish_coarse` → `stage_polish_fine` → `stage_drill_hole` → `stage_string_cord` → `stage_display_finish`（无事牌免繁复雕刻） | `prod_pendant_plaque` | `scrap_jade_splinters` + `scrap_trim_slices` + `scrap_table_debris` | `craft_slice_slab`、`craft_mark_outline`、`craft_contour_cut`、`jade_polishing`、`craft_drill_hole`、`craft_string_mount`、`craft_product_showcase` | **部分覆盖**（原料与成品吻合；缺方牌粗坯、打孔工具、抛光工具与金扣红绳图） | **VERIFIED** | **PROPOSED**（缺方牌粗坯、打孔/抛光工具与独立金扣红绳） | **PROPOSED** |
| `rcp_pendant_safety_buckle` | **主源 1**：`mat_pastel_spring_cube`（来源 V3 `spring_floating_flower`）或 `mat_polished_cushion_bar`<br>**主源 2（建议副产闭环）**：A 类手镯掏芯副产 `byprod_bangle_core_light` | `ROUGH_BLOCK_SKINNED` 或 `BYPRODUCT_USABLE`（镯芯） | **现有**：`proc_pastel_spring_cube`<br>**需新增**：`proc_buckle_blank_undrilled` `[PROPOSED，仓库暂缺]` + `ext_red_cord_top_bead` `[PROPOSED，仓库暂缺]` | `stage_mark_outline` → `stage_contour_cut` → `stage_drill_hole`（中孔掏圆）→ `stage_polish_fine` → `stage_string_cord` → `stage_display_finish` | `prod_pendant_safety_buckle` | `scrap_table_debris`（中心小芯粉屑） | `craft_mark_outline`、`craft_contour_cut`、`craft_drill_hole`、`jade_polishing`、`craft_string_mount`、`craft_product_showcase` | **部分覆盖**（晴水方块与成品色系匹配，缺未打孔圆饼坯、打孔工具与红绳顶珠） | **VERIFIED** | **PROPOSED**（缺未打孔圆饼坯、打孔/抛光工具与独立红绳顶珠） | **PROPOSED** |
| `rcp_pendant_waterdrop` | **路径 A**：`mat_white_mist_block`（来源 V3 `white_mist_jade`，已打通）<br>**路径 B**：`mat_icy_blue_flower` / `mat_icy_clear_crystal`（更贴近冰透水滴，但上游待解） | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_white_mist_jade` / `proc_icy_blue_flower`<br>**需新增**：`proc_waterdrop_preform` `[PROPOSED，仓库暂缺]` + `ext_gold_bail` `[PROPOSED，仓库暂缺]` | `stage_slice_slab` → `stage_mark_outline` → `stage_contour_cut` → `stage_polish_coarse` → `stage_polish_fine` → `stage_drill_hole` → `stage_string_cord` → `stage_display_finish` | `prod_pendant_waterdrop` | `scrap_trim_slices` + `scrap_table_debris` | 同无事牌链路（光身水滴免深雕） | **部分覆盖**（若走 `white_mist_jade` 则入口完整；缺水滴精坯、打孔工具与金扣图） | **PROPOSED** | **PROPOSED**（缺水滴精坯、打孔/抛光工具与独立金扣） | **PROPOSED** |
| `rcp_pendant_leaf` | `mat_vivid_emerald_ingot`（来源 `split_pair` / `imperial_round` 去皮）或 `mat_deep_oldmine_block` | `ROUGH_BLOCK_SKINNED` 或 `PREFORM_POLISHED`（可接 `proc_polished_oval_preform`） | **现有**：`proc_polished_oval_preform`（可作雕前椭圆素坯）<br>**需新增**：`proc_leaf_carved_rough` `[PROPOSED，仓库暂缺]` + `ext_gold_bail` `[PROPOSED，仓库暂缺]` | `stage_mark_outline` → `stage_contour_cut` → **`stage_carve_detail`（雕叶脉）** → `stage_drill_hole` → `stage_polish_fine` → `stage_string_cord` → `stage_display_finish` | `prod_pendant_leaf` | `scrap_jade_splinters` + `scrap_table_debris` | 需额外加入 **`craft_carve_detail`**（刻刀雕脉） | **部分覆盖**（`proc_polished_oval_preform` 可作雕前素坯，但缺粗雕叶脉坯、刻刀/打孔工具与金扣） | **VERIFIED** | **PROPOSED**（缺叶脉粗雕坯、雕刻/打孔/抛光工具与独立金扣） | **PROPOSED** |
| `rcp_pendant_bean` | `mat_pastel_spring_cube`（来源 V3 `spring_floating_flower`）或 `mat_polished_cushion_bar` | `ROUGH_BLOCK_SKINNED` 或 `PREFORM_POLISHED` | **现有**：`proc_pastel_spring_cube`、`proc_polished_cushion_bar`<br>**需新增**：`proc_bean_carved_rough` `[PROPOSED，仓库暂缺]` + `ext_gold_bail` `[PROPOSED，仓库暂缺]` | `stage_mark_outline` → `stage_contour_cut` → **`stage_carve_detail`（雕三节弧面）** → `stage_drill_hole` → `stage_polish_fine` → `stage_string_cord` → `stage_display_finish` | `prod_pendant_bean` | `scrap_table_debris` | 需 **`craft_carve_detail`** + `craft_drill_hole` + `jade_polishing` + `craft_string_mount` | **部分覆盖**（浅晴水色系与成品吻合，缺福豆粗雕坯与刻刀/打孔/金扣） | **PROPOSED** | **PROPOSED**（缺福豆粗雕坯、雕刻/打孔/抛光工具与独立金扣） | **PROPOSED** |

### B 类资产覆盖拆解
- **已有素材支持**：记号笔（画线）、切石机（切片/粗切轮廓）、`proc_polished_oval_preform` 与 `proc_polished_cushion_bar`（牌/叶/豆通用精坯）、放大镜（质检）、5 件成品图。
- **需新画半成品**：无事牌矩形素坯、平安扣未打孔圆饼坯、水滴素坯、叶子/福豆粗雕坯。
- **需新画道具与动作**：精细雕刻刀/电磨笔、打孔细钻、抛光工具、红绳与 18K 金扣配件、`craft_contour_cut`、`craft_carve_detail`、`craft_drill_hole`、`craft_string_mount`。

---

## 四、C 类：蛋面、戒指与珠串加工配方矩阵（4 件成品）

**标准工艺链路**：
`取小料/分料 (stage_portion_small)` → `修圆定型 (stage_round_cabochon)` → `琢面/打孔 (stage_drill_hole，仅珠类)` → `精磨抛光 (stage_polish_fine)` → `镶嵌或穿串 (stage_inlay_setting / stage_string_beads)` → `展示 (stage_display_finish)`

| recipe_id | input_material | required_state | intermediate_assets | processing_stages | output_asset | byproducts | animation_requirements | asset_coverage | material_match_confidence | process_chain_confidence | confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `rcp_cabochon_imperial` | `mat_imperial_core_block`（`imperial_round` 去皮）或 `mat_vivid_emerald_ingot`（`split_pair` 去皮）或 `mat_multifacet_jade_block` | `ROUGH_BLOCK_SKINNED` 或 `PREFORM_POLISHED` | **现有**：**`proc_polished_oval_preform`**（最完整的现成椭圆精坯）<br>**需新增**：`proc_cabochon_rough` `[PROPOSED，仓库暂缺，可选未抛毛蛋面]` | `stage_portion_small` → `stage_round_cabochon` → `stage_polish_coarse` → `stage_polish_fine` → `stage_display_finish` | `prod_cabochon_imperial` | `scrap_jade_splinters` + `scrap_table_debris` | `craft_portion_small`、`craft_shape_round`、`jade_polishing`、`craft_product_showcase` | **高覆盖**（`04` 主线 1 实证；原料、椭圆精坯、成品均已齐全，缺专用抛光工具与加工动画） | **VERIFIED** | **PROPOSED**（虽椭圆精坯在库，但缺专用抛光工具/绒布垫道具及前置去皮过渡素材，完整工艺链待 J2 落地验证） | **PROPOSED** |
| `rcp_ring_inlaid` | **二级装配主料**：`prod_cabochon_imperial`（或同级高翠蛋面成品）+ 外部金工耗材 `ext_gold_ring_setting`（`[PROPOSED，仓库暂缺]`） | `FINISHED_PRODUCT`（裸蛋面）+ 金属戒托 | **现有**：`prod_cabochon_imperial`（裸蛋面）<br>**需新增**：`ext_gold_ring_setting` `[PROPOSED，仓库暂缺]`（空 18K 金戒托） | `stage_inspect_select`（配托校验）→ `stage_inlay_setting`（压爪镶嵌）→ `stage_polish_fine`（金属与戒面复抛）→ `stage_display_finish` | `prod_ring_inlaid` | 无玉石废料 | `stone_inspection`、`craft_ring_inlay`、`craft_product_showcase` | **部分覆盖**（蛋面与戒指成品齐全；缺独立空戒托图与镶嵌钳道具） | **PROPOSED** | **PROPOSED**（缺空 18K 金戒托配件与镶嵌钳工具） | **PROPOSED** |
| `rcp_round_beads_set` | 绿/晴水/冰白珠可取自 `mat_jade_splinters`（`scrap_jade_splinters`）+ `mat_pastel_spring_cube` + `mat_icy_clear_crystal`；**紫罗兰珠目前全仓缺源！** | `BYPRODUCT_USABLE` 或 `ROUGH_BLOCK_SKINNED` | **现有**：`scrap_jade_splinters`<br>**需新增**：紫罗兰色碎玉/半成品 `[UNRESOLVED，仓库暂缺]`（或拆分纯绿散珠图 `prod_green_beads_set`）+ `proc_beads_unpolished` `[UNRESOLVED，仓库暂缺]` | `stage_portion_small` → `stage_round_cabochon`（磨圆成珠）→ `stage_drill_hole`（通孔钻孔）→ `stage_polish_fine` → `stage_display_finish` | `prod_round_beads_set`（实图含 1 颗紫珠） | `scrap_table_debris` | `craft_portion_small`、`craft_shape_round`、`craft_drill_hole`、`jade_polishing`、`craft_product_showcase` | **低覆盖/缺源**（含紫珠无上游紫料；冰白珠亦受限于高冰入口断链） | **UNRESOLVED**（缺紫罗兰料源，待决策 #3） | **UNRESOLVED**（源料缺失 + 缺毛珠坯、磨珠机与打孔工具） | **UNRESOLVED** |
| `rcp_bead_bracelet` | 批量同色翠绿料：多份 `mat_jade_splinters`（例如 ≥ 4 份边角高绿碎料攒料）**或**整块 `mat_vivid_emerald_ingot` / `mat_deep_oldmine_block` + 外部耗材 `ext_gold_spacer_cord`（`[PROPOSED，仓库暂缺]`） | `BYPRODUCT_USABLE`（多份凑齐）或 `ROUGH_BLOCK_SKINNED` | **现有**：`scrap_jade_splinters`<br>**需新增**：`proc_green_beads_12` `[PROPOSED，仓库暂缺]`（12 颗统一翠绿散珠中间态；**禁止用含紫珠的 `prod_round_beads_set` 拼成全绿手串**）+ `ext_gold_spacer_cord` `[PROPOSED，仓库暂缺]` | `stage_portion_small` → `stage_round_cabochon` → `stage_drill_hole` → `stage_polish_fine` → `stage_string_beads`（穿串加金隔珠）→ `stage_display_finish` | `prod_bead_bracelet` | `scrap_table_debris` | `craft_portion_small`、`craft_shape_round`、`craft_drill_hole`、`jade_polishing`、`craft_string_beads`、`craft_product_showcase` | **部分覆盖**（翠绿源料与成品均明确，但缺少纯绿散珠中间图与金隔珠/串绳耗材） | **PROPOSED** | **PROPOSED**（缺纯绿散珠中间图、磨珠/打孔工具与金隔珠弹力绳） | **PROPOSED** |

### C 类资产覆盖拆解
- **已有素材支持**：`scrap_jade_splinters`（高绿碎料回收载体）、`proc_polished_oval_preform`（蛋面精坯）、`prod_cabochon_imperial`（可直接承接戒指镶嵌）、`prop_digital_scale`（小件过磅）、`prop_jade_tray`（散珠/蛋面陈列盘）、4 件成品图。
- **需新画半成品与配件**：单一翠绿色抛光散珠中间态、空 18K 金戒托、金隔珠与弹力绳；以及待研究者裁决的“是否补画紫罗兰原料”或“拆换纯绿散珠图”。
- **需新画道具与动作**：磨珠倒角器/抛光垫、打孔针、金工镶嵌钳、`craft_portion_small`、`craft_shape_round`、`craft_ring_inlay`、`craft_string_beads`。

---

## 五、D 类：玉雕摆件加工配方矩阵（3 件成品）

**标准工艺链路**：
`选料审色 (stage_inspect_select)` → `粗雕出坯 (stage_carve_rough)` → `细雕修饰纹路 (stage_carve_fine)` → `打磨抛光 (stage_polish_fine)` → `安装底座 (stage_mount_stand，仅木座摆件)` → `展示 (stage_display_finish)`

| recipe_id | input_material | required_state | intermediate_assets | processing_stages | output_asset | byproducts | animation_requirements | asset_coverage | material_match_confidence | process_chain_confidence | confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `rcp_carving_pixiu` | `mat_white_mist_block`（`proc_white_mist_jade`）或 `mat_polished_cushion_bar` 或 `mat_pastel_spring_cube`（体量待确认） | `ROUGH_BLOCK_SKINNED` | **现有**：无粗雕中间图<br>**需新增**：`proc_carving_pixiu_rough` `[PROPOSED，仓库暂缺]`（貔貅印钮粗雕坯） | `stage_inspect_select` → `stage_mark_outline` → `stage_carve_rough` → `stage_carve_fine` → `stage_polish_fine` → `stage_wash_clean` → `stage_display_finish`（**注意：成品为一体玉印座，无需安装外部木底座**） | `prod_carving_pixiu` | `scrap_jade_splinters` + `scrap_table_debris` | `stone_inspection`、`craft_mark_outline`、`craft_carve_rough`、`craft_carve_detail`、`jade_polishing`、`craft_wash_rinse`、`craft_product_showcase` | **部分覆盖**（色系可衔接；缺粗雕坯与雕刻机/刻刀/抛光道具） | **PROPOSED** | **PROPOSED**（缺貔貅粗雕坯与雕刻/抛光工具） | **PROPOSED** |
| `rcp_carving_cabbage` | `mat_white_mist_block`（`proc_white_mist_jade`，来源 V3 `white_mist_jade`；外白雾内浓绿天然分色，与白帮绿叶白菜 100% 物理契合） | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_white_mist_jade`<br>**需新增**：`proc_carving_cabbage_rough` `[PROPOSED，仓库暂缺]`（白菜白绿分层粗雕坯） | `stage_inspect_select`（巧色定位）→ `stage_mark_outline` → `stage_carve_rough` → `stage_carve_fine`（菜叶褶皱精雕）→ `stage_polish_fine` → `stage_wash_clean` → `stage_display_finish` | `prod_carving_cabbage` | `scrap_trim_slices` + `scrap_table_debris` | 同上（雕刻阶段重纹路修饰） | **部分覆盖**（原料与巧色成品完美对应；缺粗雕坯与雕刻/抛光工具） | **VERIFIED** | **PROPOSED**（缺白菜粗雕坯与雕刻/抛光工具） | **PROPOSED** |
| `rcp_display_stand_disc` | `mat_white_mist_block`（`proc_white_mist_jade`，`04` 主线 3 实证衔接）+ 外部底座 `ext_mahogany_stand`（`[PROPOSED，仓库暂缺]`） | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_white_mist_jade`<br>**需新增**：`proc_disc_blank_polished` `[PROPOSED，仓库暂缺]`（未装座大玉璧）+ `ext_mahogany_stand` `[PROPOSED，仓库暂缺]`（独立红木托架） | `stage_inspect_select` → `stage_slice_slab` → `stage_mark_outline` → `stage_contour_cut` → `stage_drill_hole`（中心大孔透雕）→ `stage_carve_fine`（表面浮纹）→ `stage_polish_fine` → **`stage_mount_stand`（安装红木底座）** → `stage_display_finish` | `prod_display_stand_disc` | `byprod_bangle_core_mist` `[PROPOSED，仓库暂缺]`（中孔玉芯，可转平安扣）+ `scrap_table_debris` | `stone_inspection`、`craft_slice_slab`、`craft_mark_outline`、`craft_contour_cut`、`craft_drill_hole`、`jade_polishing`、`craft_mount_stand`、`craft_product_showcase` | **部分覆盖**（`04` 主线 3 证实原料到成品归属；缺未装座大玉璧图、独立红木底座及打孔/雕刻/抛光工具） | **VERIFIED** | **PROPOSED**（缺未装座玉璧坯、独立红木底座及打孔/雕刻/抛光工具） | **PROPOSED** |

### D 类资产覆盖拆解
- **已有素材支持**：`proc_white_mist_jade`（覆盖白菜与大玉璧两项核心摆件的原料色系）、`prop_flashlight`/`prop_magnifier`（选料审色）、`prop_spray_bottle`（雕刻后冲洗）、3 件摆件成品图。
- **需新画半成品与配件**：貔貅粗雕坯、白菜粗雕坯、未装座大玉璧坯、独立红木底座（`ext_mahogany_stand`）。
- **需新画道具与动作**：粗雕/细雕微雕笔与刻刀工具、抛光工具、`craft_carve_rough`、`craft_carve_detail`、`craft_mount_stand`。

---

## 六、E 类：补充闭环配方（高货明料精抛 & 废料/瑕疵料处置）

为确保 `processed_stones/` 的高端明料与 `dud_plain` / `cracked_mixed` 两类非精品切石结果全部有闭环归宿，补充以下 3 条正式配方：

| recipe_id | input_material | required_state | intermediate_assets | processing_stages | output_asset | byproducts | animation_requirements | asset_coverage | material_match_confidence | process_chain_confidence | confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `rcp_showpiece_imperial_prism` | `mat_multifacet_jade_block`（`proc_cut_multifacet_block`，来源 V3 `multifacet_prism`）或 `mat_imperial_core_block` | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_cut_multifacet_block`（无需额外玉石中间坯） | `stage_inspect_select` → `stage_polish_coarse`（棱面修平）→ `stage_polish_fine`（镜面高光抛光）→ `stage_display_finish` | `proc_showpiece_imperial_prism`（作鉴赏明料成品） | `scrap_jade_splinters` + `scrap_table_debris` | `stone_inspection`、`jade_polishing`、`craft_product_showcase` | **高覆盖**（前后玉石资产均在库；缺专用抛光工具与动画） | **PROPOSED** | **PROPOSED**（缺专用抛光工具道具，且上下游归属属设计提议） | **PROPOSED** |
| `rcp_dispose_dud_scrap` | `mat_waste_dud_rock`（`split_pair_dud_gray`，来源 V3 `dud_plain`）或任意 `WASTE_SCRAP` | `WASTE_SCRAP` | 无（单步清扫处置，不涉及中间坯） | `stage_clean_stall`（戴手套扫除/装袋清理） | 无精品成品（输出极低废石补偿或仅清空台面） | `scrap_crust_chips`、`scrap_table_debris`（被清除） | `cleaning_stall`（见 `NEW_SESSION_HANDOFF.md` 规划批次 5） | **高覆盖**（手套 `prop_work_glove`、废石 `split_pair_dud_gray`、碎渣 `scrap_table_debris`、烟尘 `fx_stone_dust` 100% 齐全） | **VERIFIED** | **VERIFIED**（单步处置链全部静态素材、道具与特效均已在库，无缺失中间坯或配件，仅待 J2 制作动画） | **VERIFIED** |
| `rcp_salvage_cracked_mixed` | `mat_cracked_defect_rock`（`cut_half_moss_broke`，来源 V3 `cracked_mixed`） | `HALF_CUT`（瑕疵裂纹态） | 无（敲解分拣直接产出碎料/废渣） | `stage_salvage_sort`（敲解避裂挑拣）→ `stage_clean_stall`（清扫废渣） | 无精品成品；按规则产出废渣 + 可选少量可回收绿碎料 | 必产 `scrap_crust_chips` + `scrap_table_debris`；可选低概率/固定微量 `scrap_jade_splinters`（待决策 #4） | `craft_salvage_sort`、`cleaning_stall` | **高覆盖**（`cut_half_moss_broke`、`scrap_crust_chips`、`scrap_jade_splinters`、`scrap_table_debris`、`prop_work_glove` 均在库；缺敲解工具道具） | **PROPOSED**（实图偏干灰，能否拆出绿碎料待决策 #4） | **PROPOSED**（缺敲解工具道具且回收规则待研究者确认） | **PROPOSED** |

---

## 七、全量成品可信度双维度总览与瓶颈分析

### 7.1 材料匹配 vs 工艺链可信度对照统计

| 类别 | 配方数 | `material_match_confidence`（V / P / U） | `process_chain_confidence`（V / P / U） | `confidence` 综合（V / P / U） | 核心卡点 |
|---|---:|:---:|:---:|:---:|---|
| A. 手镯 | 4 | `1 / 1 / 2` | `0 / 2 / 2` | `0 / 2 / 2` | 全套手镯掏芯中间坯与掏芯钻具缺失；`prod_bangle_icy_clear` V3 入口断链；`prod_bangle_two_tone` 缺黄翡料 |
| B. 吊坠与玉牌 | 5 | `3 / 2 / 0` | `0 / 5 / 0` | `0 / 5 / 0` | 缺各品类粗坯/粗雕坯、刻刀/打孔/抛光工具及独立红绳/金扣配件 |
| C. 蛋面、戒指与珠串 | 4 | `1 / 2 / 1` | `0 / 3 / 1` | `0 / 3 / 1` | `prod_round_beads_set` 含紫珠缺紫料；`rcp_cabochon_imperial` 缺抛光工具；缺纯绿散珠图与独立 18K 金戒托 |
| D. 玉雕摆件 | 3 | `2 / 1 / 0` | `0 / 3 / 0` | `0 / 3 / 0` | 缺貔貅/白菜/大玉璧粗雕坯、雕刻/抛光工具及独立红木底座 |
| **四大类正式成品合计** | **16** | **`7 / 6 / 3`** | **`0 / 13 / 3`** | **`0 / 13 / 3`** | **16/16 全量入表；虽然 7 件成品已有 `VERIFIED` 级材料匹配证据，但因中间坯/工具/配件尚未补齐，目前尚无任何成品的完整工艺链达到 `VERIFIED`** |
| E. 补充闭环配方 | 3 | `1 / 2 / 0` | `1 / 2 / 0` | `1 / 2 / 0` | 仅 `rcp_dispose_dud_scrap` 单步清扫链所有静态素材 100% 齐全（双维度均 `VERIFIED`） |
| **全表总计（A–E）** | **19** | **`8 / 8 / 3`** | **`1 / 15 / 3`** | **`1 / 15 / 3`** | 明确区分“材料能对上”与“工艺链素材已完备”两个独立事实层 |

> *(注：表中 `V / P / U` 依次代表 `VERIFIED / PROPOSED / UNRESOLVED`。)*

### 7.2 垂直切片（Vertical Slice）开发排期建议（`RECOMMENDED`，待研究者确认）

若在 J2/J3 优先跑通第一条端到端玉石加工垂直切片，建议优先选择**缺口最小、材料匹配已 `VERIFIED`、仅需补齐极少工具/动画即可令 `process_chain_confidence` 升级为 `VERIFIED`** 的路线：
1. **废料清扫线**（`dud_plain` → `rcp_dispose_dud_scrap` → `cleaning_stall`）—— 双维度均已 `VERIFIED`，静态素材 100% 齐全，零美术补画前置即可制作动画。
2. **C 类帝王绿蛋面线**（`split_pair` / `imperial_round` → 去皮 `proc_vivid_emerald_ingot` → 现成椭圆精坯 `proc_polished_oval_preform` → 抛光 `jade_polishing` → `prod_cabochon_imperial`）—— 16 件成品中唯一已自带现成精坯 PNG 的路线，仅需补抛光工具/垫素材与对应动作。
3. **D 类翡翠白菜巧雕线**（`white_mist_jade` → `proc_white_mist_jade` → 粗/细雕 → 抛光 → `prod_carving_cabbage`）与 **B 类无事牌/金枝玉叶线** —— 材料匹配已 `VERIFIED`，补齐标准中间坯与雕刻/打孔工具后即可成链。
