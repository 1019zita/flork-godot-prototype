# Phase J1：四类玉石成品加工配方矩阵与资产覆盖审计（`J1_RECIPE_MATRIX`）

> **文档状态**：Phase J1 配方设计交付物（仅设计文档，不创建任何实际配置、代码或新素材）  
> **设计原则**：以现有 [`assets/gems/finished_products/`](../../assets/gems/finished_products) 全量 **16 件**成品为终点反向推导配方；严禁仅因仓库存在成品 PNG 就默认其拥有完整加工路线。每条配方明确标注前置材料状态、缺失中间坯料、所需动作与可信度。  
> **关联文档**：[J0_ASSET_INVENTORY.md](J0_ASSET_INVENTORY.md) · [J0_RESULT_MATERIAL_MAPPING.md](J0_RESULT_MATERIAL_MAPPING.md) · [J1_PIPELINE_ARCHITECTURE.md](J1_PIPELINE_ARCHITECTURE.md)

---

## 一、配方覆盖度与可信度分级标准

| 维度 | 等级 | 判定定义 |
|---|---|---|
| **资产覆盖度 (`asset_coverage`)** | `高覆盖` | 原料、至少 1 个中间坯料、成品及关键道具均已有现成 PNG，仅缺加工动画 |
| | `部分覆盖` | 原料与成品已有对应 PNG，但缺少关键中间加工坯料、专用工具或独立配件 PNG |
| | `低覆盖/缺源` | 缺少对应色系原材料 PNG 或上游 V3 入口断链，且中间坯料/配件同步缺失 |
| **关系可信度 (`confidence`)** | `VERIFIED` | 成品色系、质感、几何形态与仓库现有半成品及 `04_stone_state_progression.png` 视觉证据完全一致 |
| | `PROPOSED` | 工艺链路合理，但存在体量比例待确认、需二级去皮转化或缺少独立配件（如戒托/木座/金扣）等设计假设 |
| | `UNRESOLVED` | 存在明确视觉/色系矛盾（缺黄翡料、缺紫罗兰料或 `icy_slice` 绑定错位），在研究者决策前不可直接冻结 |

---

## 二、A 类：手镯加工配方矩阵（4 件成品）

**标准工艺链路**：
`选料 (stage_inspect_select)` → `切片取料 (stage_slice_slab)` → `画圈定线 (stage_mark_outline)` → `套筒掏芯 (stage_core_bangle)` → `内外圈修形 (stage_shape_rim)` → `粗磨 (stage_polish_coarse)` → `精磨抛光 (stage_polish_fine)` → `喷水清洗 (stage_wash_clean)` → `托盘展示 (stage_display_finish)`

| recipe_id | input_material | required_state | intermediate_assets | processing_stages | output_asset | byproducts | animation_requirements | asset_coverage | confidence |
|---|---|---|---|---|---|---|---|---|---|
| `rcp_bangle_deep_round` | `mat_deep_oldmine_block`（`proc_deep_oldmine_block`，来源 V3 `deep_oldmine`） | `ROUGH_BLOCK_SKINNED` | **现有**：无专属手镯坯<br>**需新增**：`proc_bangle_slab_deep`（画圆片料）、`proc_bangle_ring_rough_deep`（掏芯粗环） | `stage_inspect_select` → `stage_slice_slab` → `stage_mark_outline` → `stage_core_bangle` → `stage_shape_rim` → `stage_polish_coarse` → `stage_polish_fine` → `stage_wash_clean` → `stage_display_finish` | `prod_bangle_deep_round` | `byprod_bangle_core_deep`（镯芯，可流向平安扣/吊坠）+ `scrap_jade_splinters` + `scrap_table_debris` | `stone_inspection`、`craft_slice_slab`、`craft_mark_outline`、`craft_bangle_coring`、`craft_bangle_shaping`、`jade_polishing_coarse`、`jade_polishing`、`craft_wash_rinse`、`craft_product_showcase` | **部分覆盖**（有原料/成品/记号笔/喷壶/托盘；缺全套手镯中间坯与掏芯/抛光工具） | **VERIFIED** |
| `rcp_bangle_light_flat` | `mat_polished_cushion_bar`（`proc_polished_cushion_bar`）或 `mat_single_cut_slab` 去底皮板料（若 `icy_slice` 走实图方案）或 `mat_white_mist_block` | `ROUGH_BLOCK_SKINNED` 或 `PREFORM_POLISHED` | **现有**：`proc_polished_cushion_bar`（`04` 主线 2 展示其衔接扁镯）<br>**需新增**：`proc_bangle_slab_light`、`proc_bangle_ring_rough_light` | 同上（扁条平安镯内平外弧，`stage_shape_rim` 侧重磨平内圈） | `prod_bangle_light_flat` | `byprod_bangle_core_light`（晴水镯芯 → 极佳衔接 `rcp_pendant_safety_buckle`）+ `scrap_table_debris` | 同上 | **部分覆盖**（条料 `proc_polished_cushion_bar` 已有，但扁条掏芯过渡图缺失） | **PROPOSED** |
| `rcp_bangle_icy_clear` | `mat_icy_blue_flower`（`proc_icy_blue_flower`）或 `mat_icy_clear_crystal`（`proc_icy_clear_crystal`）— **当前均无 V3 切石入口！** | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_icy_blue_flower` / `proc_icy_clear_crystal`<br>**需新增**：`proc_bangle_slab_icy`、`proc_bangle_ring_rough_icy` | 同上 | `prod_bangle_icy_clear`（实图：高冰透底飘翠花镯） | `byprod_bangle_core_icy`（高冰镯芯 → 可衔接 `rcp_pendant_waterdrop`）+ `scrap_table_debris` | 同上 | **低覆盖/缺源**（半成品与成品高度匹配，但 V3 `icy_slice` 错绑褐皮板导致上游入口断链） | **UNRESOLVED** |
| `rcp_bangle_two_tone` | **待定（缺失绿+黄翡双色原料）**；严禁用无黄翡的纯绿料或 `proc_pastel_spring_cube` 冒充 | `ROUGH_BLOCK_SKINNED`（需巧色皮肉双色料） | **现有**：无<br>**需新增**：黄加绿原石/半成品 `proc_two_tone_green_yellow` + 对应手镯坯 | 同上（画圈定线阶段强调“保黄翡巧色位”） | `prod_bangle_two_tone`（实图：绿+橙黄翡双色镯） | `byprod_bangle_core_green` + `scrap_table_debris` | 同上 | **低覆盖/缺源**（完全缺失黄加绿原材料与中间坯） | **UNRESOLVED** |

### A 类资产覆盖拆解
- **已有素材支持**：切石机（`prop_stone_cutter` 可复用切片）、记号笔套装（`prop_marker_body`/`cap` 支持画圈）、喷水壶（`prop_spray_bottle` 支持清洗）、红绒托盘（`prop_jade_tray` 支持展示）、4 张手镯成品图。
- **需新画半成品**：至少 1 套通用或分色系的**手镯画线片料**、**掏芯粗镯环**、**独立镯芯（byproduct）**。
- **需新画工具道具与动作**：套筒掏芯钻具、修形磨头/抛光轮、`craft_bangle_coring`、`craft_bangle_shaping`、`jade_polishing`、`craft_wash_rinse`。

---

## 三、B 类：吊坠与玉牌加工配方矩阵（5 件成品）

**标准工艺链路**：
`切片 (stage_slice_slab)` → `画线 (stage_mark_outline)` → `轮廓切割 (stage_contour_cut)` → `修形/雕刻 (stage_carve_detail)` → `打孔 (stage_drill_hole)` → `打磨抛光 (stage_polish_fine)` → `穿绳配扣 (stage_string_cord)` → `展示 (stage_display_finish)`

| recipe_id | input_material | required_state | intermediate_assets | processing_stages | output_asset | byproducts | animation_requirements | asset_coverage | confidence |
|---|---|---|---|---|---|---|---|---|---|
| `rcp_pendant_plaque` | `mat_vivid_emerald_ingot`（来自 `split_pair` / `imperial_round` / `windowed_good` 去皮）或 `mat_deep_oldmine_block` 或 `mat_multifacet_jade_block` | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_polished_cushion_bar`、`proc_polished_oval_preform`（近似牌坯）<br>**需新增**：`proc_plaque_blank_raw`（矩形未抛方牌坯）+ `ext_gold_bail_red_cord`（金扣红绳配件） | `stage_slice_slab` → `stage_mark_outline` → `stage_contour_cut` → `stage_polish_coarse` → `stage_polish_fine` → `stage_drill_hole` → `stage_string_cord` → `stage_display_finish`（无事牌免繁复雕刻） | `prod_pendant_plaque` | `scrap_jade_splinters` + `scrap_trim_slices` + `scrap_table_debris` | `craft_slice_slab`、`craft_mark_outline`、`craft_contour_cut`、`jade_polishing`、`craft_drill_hole`、`craft_string_mount`、`craft_product_showcase` | **部分覆盖**（原料与成品吻合；缺方牌粗坯、打孔工具与金扣红绳图） | **VERIFIED** |
| `rcp_pendant_safety_buckle` | **主源 1**：`mat_pastel_spring_cube`（来源 V3 `spring_floating_flower`）或 `mat_polished_cushion_bar`<br>**主源 2（强烈推荐副产闭环）**：A 类手镯掏芯副产 `byprod_bangle_core_light` | `ROUGH_BLOCK_SKINNED` 或 `BYPRODUCT_USABLE`（镯芯） | **现有**：`proc_pastel_spring_cube`<br>**需新增**：`proc_buckle_blank_undrilled`（未打中孔圆饼坯）+ `ext_red_cord_top_bead`（红绳顶珠） | `stage_mark_outline` → `stage_contour_cut` → `stage_drill_hole`（中孔掏圆）→ `stage_polish_fine` → `stage_string_cord` → `stage_display_finish` | `prod_pendant_safety_buckle` | `scrap_table_debris`（中心小芯粉屑） | `craft_mark_outline`、`craft_contour_cut`、`craft_drill_hole`、`jade_polishing`、`craft_string_mount`、`craft_product_showcase` | **部分覆盖**（晴水方块与成品色系匹配，缺未打孔圆饼坯与红绳配件） | **VERIFIED** |
| `rcp_pendant_waterdrop` | **路径 A**：`mat_white_mist_block`（来源 V3 `white_mist_jade`，已打通）<br>**路径 B**：`mat_icy_blue_flower` / `mat_icy_clear_crystal`（更贴近冰透水滴，但上游待解） | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_white_mist_jade` / `proc_icy_blue_flower`<br>**需新增**：`proc_waterdrop_preform`（水滴修形坯）+ `ext_gold_bail`（金扣针） | `stage_slice_slab` → `stage_mark_outline` → `stage_contour_cut` → `stage_polish_coarse` → `stage_polish_fine` → `stage_drill_hole` → `stage_string_cord` → `stage_display_finish` | `prod_pendant_waterdrop` | `scrap_trim_slices` + `scrap_table_debris` | 同无事牌链路（光身水滴免深雕） | **部分覆盖**（若走 `white_mist_jade` 则入口完整；缺水滴精坯与金扣图） | **PROPOSED** |
| `rcp_pendant_leaf` | `mat_vivid_emerald_ingot`（来源 `split_pair` / `imperial_round` 去皮）或 `mat_deep_oldmine_block` | `ROUGH_BLOCK_SKINNED` 或 `PREFORM_POLISHED`（可接 `proc_polished_oval_preform`） | **现有**：`proc_polished_oval_preform`（极佳的雕刻前椭圆素坯！）<br>**需新增**：`proc_leaf_carved_rough`（粗雕叶脉坯）+ `ext_gold_bail` | `stage_mark_outline` → `stage_contour_cut` → **`stage_carve_detail`（雕叶脉）** → `stage_drill_hole` → `stage_polish_fine` → `stage_string_cord` → `stage_display_finish` | `prod_pendant_leaf` | `scrap_jade_splinters` + `scrap_table_debris` | 需额外加入 **`craft_carve_detail`**（刻刀雕脉） | **高覆盖（半成品）→ 部分覆盖（工具）**（`proc_polished_oval_preform` 可直接作雕前素坯，缺刻刀道具与粗雕图） | **VERIFIED** |
| `rcp_pendant_bean` | `mat_pastel_spring_cube`（来源 V3 `spring_floating_flower`）或 `mat_polished_cushion_bar` | `ROUGH_BLOCK_SKINNED` 或 `PREFORM_POLISHED` | **现有**：`proc_pastel_spring_cube`、`proc_polished_cushion_bar`<br>**需新增**：`proc_bean_carved_rough`（三节福豆粗雕坯）+ `ext_gold_bail` | `stage_mark_outline` → `stage_contour_cut` → **`stage_carve_detail`（雕三节弧面）** → `stage_drill_hole` → `stage_polish_fine` → `stage_string_cord` → `stage_display_finish` | `prod_pendant_bean` | `scrap_table_debris` | 需 **`craft_carve_detail`** + `craft_drill_hole` + `jade_polishing` + `craft_string_mount` | **部分覆盖**（浅晴水色系与成品高度吻合，缺福豆粗雕坯与刻刀/金扣） | **PROPOSED** |

### B 类资产覆盖拆解
- **已有素材支持**：记号笔（画线）、切石机（切片/粗切轮廓）、`proc_polished_oval_preform` 与 `proc_polished_cushion_bar`（牌/叶/豆通用精坯）、放大镜（质检）、5 件成品图。
- **需新画半成品**：无事牌矩形素坯、平安扣未打孔圆饼坯、水滴素坯、叶子/福豆粗雕坯。
- **需新画道具与动作**：精细雕刻刀/电磨笔、打孔细钻、红绳与 18K 金扣配件、`craft_contour_cut`、`craft_carve_detail`、`craft_drill_hole`、`craft_string_mount`。

---

## 四、C 类：蛋面、戒指与珠串加工配方矩阵（4 件成品）

**标准工艺链路**：
`取小料/分料 (stage_portion_small)` → `修圆定型 (stage_round_cabochon)` → `琢面/打孔 (stage_drill_hole，仅珠类)` → `精磨抛光 (stage_polish_fine)` → `镶嵌或穿串 (stage_inlay_setting / stage_string_beads)` → `展示 (stage_display_finish)`

| recipe_id | input_material | required_state | intermediate_assets | processing_stages | output_asset | byproducts | animation_requirements | asset_coverage | confidence |
|---|---|---|---|---|---|---|---|---|---|
| `rcp_cabochon_imperial` | `mat_imperial_core_block`（`imperial_round` 去皮）或 `mat_vivid_emerald_ingot`（`split_pair` 去皮）或 `mat_multifacet_jade_block` | `ROUGH_BLOCK_SKINNED` 或 `PREFORM_POLISHED` | **现有**：**`proc_polished_oval_preform`**（最完整的现成中间精坯！）<br>**需新增**：可选 `proc_cabochon_rough`（未抛毛蛋面） | `stage_portion_small` → `stage_round_cabochon` → `stage_polish_coarse` → `stage_polish_fine` → `stage_display_finish` | `prod_cabochon_imperial` | `scrap_jade_splinters` + `scrap_table_debris` | `craft_portion_small`、`craft_shape_round`、`jade_polishing`、`craft_product_showcase` | **高覆盖**（`04` 主线 1 实证；原料、椭圆精坯、成品均已齐全，仅缺加工动画与抛光工具） | **VERIFIED** |
| `rcp_ring_inlaid` | **二级装配主料**：`prod_cabochon_imperial`（或同级高翠蛋面成品）+ 外部金工耗材 `ext_gold_ring_setting`（仓库暂缺） | `FINISHED_PRODUCT`（裸蛋面）+ 金属戒托 | **现有**：`prod_cabochon_imperial`（裸蛋面）<br>**需新增**：`ext_gold_ring_setting`（空 18K 金戒托） | `stage_inspect_select`（配托校验）→ `stage_inlay_setting`（压爪镶嵌）→ `stage_polish_fine`（金属与戒面复抛）→ `stage_display_finish` | `prod_ring_inlaid` | 无玉石废料 | `stone_inspection`、`craft_ring_inlay`、`craft_product_showcase` | **部分覆盖**（蛋面与戒指成品齐全；缺独立空戒托图与镶嵌钳道具） | **PROPOSED** |
| `rcp_round_beads_set` | 绿/晴水/冰白珠可取自 `mat_jade_splinters`（`scrap_jade_splinters`）+ `mat_pastel_spring_cube` + `mat_icy_clear_crystal`；**紫罗兰珠目前全仓缺源！** | `BYPRODUCT_USABLE` 或 `ROUGH_BLOCK_SKINNED` | **现有**：`scrap_jade_splinters`<br>**需新增**：紫罗兰色碎玉/半成品（**或**将此图拆分为纯绿散珠 `prod_green_beads_set`）+ `proc_beads_unpolished`（毛珠） | `stage_portion_small` → `stage_round_cabochon`（磨圆成珠）→ `stage_drill_hole`（通孔钻孔）→ `stage_polish_fine` → `stage_display_finish` | `prod_round_beads_set`（实图含 1 颗紫珠） | `scrap_table_debris` | `craft_portion_small`、`craft_shape_round`、`craft_drill_hole`、`jade_polishing`、`craft_product_showcase` | **低覆盖/缺源**（含紫珠无上游紫料；冰白珠亦受限于高冰入口断链） | **UNRESOLVED** |
| `rcp_bead_bracelet` | 批量同色翠绿料：多份 `mat_jade_splinters`（例如 ≥ 4 份边角高绿碎料攒料）**或**整块 `mat_vivid_emerald_ingot` / `mat_deep_oldmine_block` + 外部耗材 `ext_gold_spacer_cord`（金隔珠与弹力绳） | `BYPRODUCT_USABLE`（多份凑齐）或 `ROUGH_BLOCK_SKINNED` | **现有**：`scrap_jade_splinters`<br>**需新增**：`proc_green_beads_12`（12 颗统一翠绿散珠中间态；**禁止直接用含紫珠的 `prod_round_beads_set` 拼成全绿手串**）+ `ext_gold_spacer_cord` | `stage_portion_small` → `stage_round_cabochon` → `stage_drill_hole` → `stage_polish_fine` → `stage_string_beads`（穿串加金隔珠）→ `stage_display_finish` | `prod_bead_bracelet` | `scrap_table_debris` | `craft_portion_small`、`craft_shape_round`、`craft_drill_hole`、`jade_polishing`、`craft_string_beads`、`craft_product_showcase` | **部分覆盖**（翠绿源料与成品均明确，但缺少纯绿散珠中间图与金隔珠/串绳耗材） | **PROPOSED** |

### C 类资产覆盖拆解
- **已有素材支持**：`scrap_jade_splinters`（高绿碎料回收极佳载体）、`proc_polished_oval_preform`（蛋面精坯）、`prod_cabochon_imperial`（可直接承接戒指镶嵌）、`prop_digital_scale`（小件过磅）、`prop_jade_tray`（散珠/蛋面陈列盘）、4 件成品图。
- **需新画半成品与配件**：单一翠绿色抛光散珠中间态、空 18K 金戒托、金隔珠与弹力绳；以及待决策的“是否补画紫罗兰原料”或“拆换纯绿散珠图”。
- **需新画道具与动作**：磨珠倒角器/抛光垫、金工镶嵌钳、`craft_portion_small`、`craft_shape_round`、`craft_ring_inlay`、`craft_string_beads`。

---

## 五、D 类：玉雕摆件加工配方矩阵（3 件成品）

**标准工艺链路**：
`选料审色 (stage_inspect_select)` → `粗雕出坯 (stage_carve_rough)` → `细雕修饰纹路 (stage_carve_fine)` → `打磨抛光 (stage_polish_fine)` → `安装底座 (stage_mount_stand，仅木座摆件)` → `展示 (stage_display_finish)`

| recipe_id | input_material | required_state | intermediate_assets | processing_stages | output_asset | byproducts | animation_requirements | asset_coverage | confidence |
|---|---|---|---|---|---|---|---|---|---|
| `rcp_carving_pixiu` | `mat_white_mist_block`（`proc_white_mist_jade`）或 `mat_polished_cushion_bar` 或 `mat_pastel_spring_cube`（体量待确认） | `ROUGH_BLOCK_SKINNED` | **现有**：无粗雕中间图<br>**需新增**：`proc_carving_pixiu_rough`（貔貅印钮粗雕坯） | `stage_inspect_select` → `stage_mark_outline` → `stage_carve_rough` → `stage_carve_fine` → `stage_polish_fine` → `stage_wash_clean` → `stage_display_finish`（**注意：成品为一体玉印座，无需安装外部木底座**） | `prod_carving_pixiu` | `scrap_jade_splinters` + `scrap_table_debris` | `stone_inspection`、`craft_mark_outline`、`craft_carve_rough`、`craft_carve_detail`、`jade_polishing`、`craft_wash_rinse`、`craft_product_showcase` | **部分覆盖**（色系可衔接；缺粗雕坯与雕刻机/刻刀道具） | **PROPOSED** |
| `rcp_carving_cabbage` | `mat_white_mist_block`（`proc_white_mist_jade`，来源 V3 `white_mist_jade`；外白雾内浓绿天然分色，与白帮绿叶白菜 100% 物理契合） | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_white_mist_jade`<br>**需新增**：`proc_carving_cabbage_rough`（白菜白绿分层粗雕坯） | `stage_inspect_select`（巧色定位）→ `stage_mark_outline` → `stage_carve_rough` → `stage_carve_fine`（菜叶褶皱精雕）→ `stage_polish_fine` → `stage_wash_clean` → `stage_display_finish` | `prod_carving_cabbage` | `scrap_trim_slices` + `scrap_table_debris` | 同上（雕刻阶段重纹路修饰） | **部分覆盖**（原料与巧色成品完美对应；缺粗雕坯与雕刻工具） | **VERIFIED** |
| `rcp_display_stand_disc` | `mat_white_mist_block`（`proc_white_mist_jade`，`04` 主线 3 实证衔接）+ 外部底座 `ext_mahogany_stand`（红木托架，仓库暂缺独立图） | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_white_mist_jade`<br>**需新增**：`proc_disc_blank_polished`（未装座大玉璧成品态）+ `ext_mahogany_stand`（独立红木托架） | `stage_inspect_select` → `stage_slice_slab` → `stage_mark_outline` → `stage_contour_cut` → `stage_drill_hole`（中心大孔透雕）→ `stage_carve_fine`（表面浮纹）→ `stage_polish_fine` → **`stage_mount_stand`（安装红木底座）** → `stage_display_finish` | `prod_display_stand_disc` | `byprod_bangle_core_mist`（中孔玉芯，可转平安扣）+ `scrap_table_debris` | `stone_inspection`、`craft_slice_slab`、`craft_mark_outline`、`craft_contour_cut`、`craft_drill_hole`、`jade_polishing`、`craft_mount_stand`、`craft_product_showcase` | **部分覆盖**（`04` 主线 3 直接证实原料到成品链；缺未装座大玉璧图与独立红木底座图） | **VERIFIED** |

### D 类资产覆盖拆解
- **已有素材支持**：`proc_white_mist_jade`（完美覆盖白菜与大玉璧两项核心摆件）、`prop_flashlight`/`prop_magnifier`（选料审色）、`prop_spray_bottle`（雕刻后冲洗）、3 件摆件成品图。
- **需新画半成品与配件**：貔貅粗雕坯、白菜粗雕坯、未装座大玉璧坯、独立红木底座（`ext_mahogany_stand`）。
- **需新画道具与动作**：粗雕/细雕微雕笔与刻刀工具、`craft_carve_rough`、`craft_carve_detail`、`craft_mount_stand`。

---

## 六、E 类：补充闭环配方（高货明料精抛 & 废料/瑕疵料处置）

为确保 `processed_stones/` 的高端明料与 `dud_plain` / `cracked_mixed` 两类非精品切石结果全部有闭环归宿，补充以下 3 条正式配方：

| recipe_id | input_material | required_state | intermediate_assets | processing_stages | output_asset | byproducts | animation_requirements | asset_coverage | confidence |
|---|---|---|---|---|---|---|---|---|---|
| `rcp_showpiece_imperial_prism` | `mat_multifacet_jade_block`（`proc_cut_multifacet_block`，来源 V3 `multifacet_prism`）或 `mat_imperial_core_block` | `ROUGH_BLOCK_SKINNED` | **现有**：`proc_cut_multifacet_block` | `stage_inspect_select` → `stage_polish_coarse`（棱面修平）→ `stage_polish_fine`（镜面高光抛光）→ `stage_display_finish` | `proc_showpiece_imperial_prism`（作鉴赏明料成品） | `scrap_jade_splinters` + `scrap_table_debris` | `stone_inspection`、`jade_polishing`、`craft_product_showcase` | **高覆盖**（前后资产均已在库） | **PROPOSED** |
| `rcp_dispose_dud_scrap` | `mat_waste_dud_rock`（`split_pair_dud_gray`，来源 V3 `dud_plain`）或任意 `WASTE_SCRAP` | `WASTE_SCRAP` | 无 | `stage_clean_stall`（戴手套扫除/装袋清理） | 无精品成品（输出极低废石补偿或仅清空台面） | `scrap_crust_chips`、`scrap_table_debris`（被清除） | `cleaning_stall`（见 `NEW_SESSION_HANDOFF.md` 规划批次 5） | **高覆盖**（手套 `prop_work_glove`、废石 `split_pair_dud_gray`、碎渣 `scrap_table_debris`、烟尘 `fx_stone_dust` 齐全） | **VERIFIED** |
| `rcp_salvage_cracked_mixed` | `mat_cracked_defect_rock`（`cut_half_moss_broke`，来源 V3 `cracked_mixed`） | `HALF_CUT`（瑕疵裂纹态） | 无 | `stage_salvage_sort`（敲解避裂挑拣）→ `stage_clean_stall`（清扫废渣） | 无精品成品；按规则产出废渣 + 可选少量可回收绿碎料 | 必产 `scrap_crust_chips` + `scrap_table_debris`；可选低概率/固定微量 `scrap_jade_splinters` | `craft_salvage_sort`、`cleaning_stall` | **高覆盖**（`cut_half_moss_broke`、`scrap_crust_chips`、`scrap_jade_splinters`、`scrap_table_debris`、`prop_work_glove` 齐全） | **PROPOSED** |

---

## 七、全量成品覆盖率与瓶颈总览

| 成品大类 | 成品总数 | `VERIFIED` | `PROPOSED` | `UNRESOLVED` | 核心卡点 |
|---|---:|---:|---:|---:|---|
| A. 手镯 | 4 | 1 | 1 | **2** | 全套手镯掏芯中间坯缺失；`prod_bangle_icy_clear` V3 入口断链；`prod_bangle_two_tone` 缺黄翡料 |
| B. 吊坠与玉牌 | 5 | 3 | 2 | 0 | 缺刻刀/打孔道具、红绳/金扣配件及各品类粗雕/素坯图 |
| C. 蛋面、戒指与珠串 | 4 | 1 | 2 | **1** | `prod_round_beads_set` 含紫珠缺紫料；缺纯绿散珠中间图与独立 18K 金戒托 |
| D. 玉雕摆件 | 3 | 2 | 1 | 0 | 缺貔貅/白菜/大玉璧粗雕坯、雕刻工具及独立红木底座 |
| **四大类正式成品合计** | **16** | **7** | **6** | **3** | **16/16 已全量入表；无强行填满，3 项缺源/断链均如实标 `UNRESOLVED`** |
| E. 补充闭环配方（明料+废料） | 3 | 1 | 2 | 0 | 解决高光棱柱、废石与瑕疵料的完整生命周期闭环 |

> **关键开发启示（供 J2 排期参考）**：若优先跑通第一条端到端玉石加工垂直切片（Vertical Slice），**最优零缺源路线**为：
> 1. **C 类帝王绿蛋面线**（`split_pair` / `imperial_round` → 去皮 `proc_vivid_emerald_ingot` → 精坯 `proc_polished_oval_preform` → 抛光 `jade_polishing` → `prod_cabochon_imperial`）—— 资产覆盖度最高！
> 2. **D 类翡翠白菜巧雕线**（`white_mist_jade` → `proc_white_mist_jade` → 粗/细雕 → 抛光 → `prod_carving_cabbage`）与 **B 类无事牌/金枝玉叶线** —— 原料来源 `VERIFIED`，仅需补标准中间坯与动作。
> 3. **废料清扫线**（`dud_plain` → `cleaning_stall`）—— 静态素材 100% 齐全，可与切石无缝联调。
