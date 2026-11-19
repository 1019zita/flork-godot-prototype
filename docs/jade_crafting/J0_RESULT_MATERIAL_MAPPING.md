# Phase J0：Stone Cutting V3 十种切石结果与加工材料映射审计（`J0_RESULT_MATERIAL_MAPPING`）

> **文档状态**：Phase J0 映射审计交付物（不修改任何 V3 Manifest、不虚构尚未存在的字段）  
> **上游依据**：
> - [`docs/JADE_RESULT_MAPPING.md`](../JADE_RESULT_MAPPING.md)（10 大分支规范定义表）
> - 全部 10 份冻结 V3 Showcase Manifest：`assets/animations/stone_cutting_v3_showcase_<result_id>/manifest.json`
> - 渲染构建实证：`tools/build_stone_cutting_v3.py`（`SHOWCASE_DEFS` 与 `build_stone_cutting_v3_base`）
> - 本轮资产全量审计：[J0_ASSET_INVENTORY.md](J0_ASSET_INVENTORY.md)

---

## 一、现状边界声明（Observed Facts）

在建立映射关系前，必须明确三项基于实际代码与文件的硬约束，避免后续开发产生误判：

1. **`result_meta` 现状不含加工输出字段**：经逐份核查 10 个 V3 Showcase Manifest，所有 `result_meta` 均严格只包含以下 8 个展示层字段：
   - `result_id`、`display_name`、`result_tier`、`material_type`、`cut_type`、`suggested_weight`、`followup_animation`（固定 `"stone_cutting_v3_return"`）、`optional_bubble`。
   - **当前不存在 `output_asset`、`material_id` 或 `recipe_id` 字段**。未来加工系统必须通过独立的外部配置目录（Material Catalog + Result-to-Material 映射表）按 `result_id` 查表关联，严禁假设 Manifest 已携带这些字段，亦不得修改已冻结的 V3 Manifest。
2. **Showcase 展示资产 ≠ 实际可直接加工的精坯**：10 个 V3 展示分支中，有 5 个分支展示的是**仍包裹厚皮壳、尚未分半、尚未开切或已切垮**的原始切面形态（`imperial_round`、`icy_slice`、`split_pair`、`windowed_good`、`cracked_mixed`），另有 1 个为完全废石（`dud_plain`）。只有 4 个分支展示的资产属于已去皮毛坯块（`white_mist_jade`、`spring_floating_flower`、`deep_oldmine`、`multifacet_prism`）。
3. **概念原石 ≠ V3 实播原石（V3 Base 视觉契约）**：[`docs/JADE_RESULT_MAPPING.md`](../JADE_RESULT_MAPPING.md) 为 10 种结果分配了 5 种不同的概念原石（甚至将半切图 `cut_half_wedge_dark.png` 误标为“原石”）；但经核查 `tools/build_stone_cutting_v3.py:405`，冻结的共享前置动画 `stone_cutting_v3_base`（56 帧）**实际全程固定绘制 `raw_round_egg.png`**。因此 V3 当前是**通用原石随机开料演示**，而非针对任意指定原石的物理模拟；MVP 阶段不得让玩家指定非圆卵苔皮原石后仍直接播放当前 Base（详见 [`J1_PIPELINE_ARCHITECTURE.md`](J1_PIPELINE_ARCHITECTURE.md) 第 2.4 节）。下表将严格区分“概念规划原石”与“V3 实播原石”。
4. **证据等级口径声明**：本文中的 `证据等级`（`VERIFIED` / `PROPOSED` / `UNRESOLVED`）仅评估**切石结果到直接材料/色系归属的映射证据**，**不代表下游完整加工工艺链已获素材验证**；成品加工的“材料匹配可信度 (`material_match_confidence`)”与“完整工艺链可信度 (`process_chain_confidence`)”在 [`J1_RECIPE_MATRIX.md`](J1_RECIPE_MATRIX.md) 中已严格拆分评估。

---

## 二、十种 V3 切石结果到加工材料总映射表

链路范式：`原始原石 → V3 切石结果 (result_id) → 直接产出材料 (material_id) → [可选二级取料/去皮] → 候选加工配方 (recipe_id)`

| # | `result_id` | 原石资产（概念 / V3 实播） | 展示结果资产（V3 实播） | 可用材料资产（直接产出 → 二级取料后） | 材料状态（`material_state`） | 候选配方（`recipe_id`） | 证据等级 |
|---:|---|---|---|---|---|---|---|
| 1 | `imperial_round` | 概念：`raw_round_egg` <br>实播：`raw_round_egg` | `split_face_showpiece`（厚皮大绿切面） | 直接：`mat_imperial_cut_boulder`（手持态可用 `split_holdable_half`）<br>去皮取芯后：`mat_imperial_core_block`（`proc_vivid_emerald_ingot`）/ `proc_polished_oval_preform` + 副产 `scrap_crust_chips`、`scrap_jade_splinters` | `CUT_SHOWCASE_CRUSTED` →（去皮取芯）→ `ROUGH_BLOCK_SKINNED` / `PREFORM_POLISHED` | `rcp_cabochon_imperial`、`rcp_ring_inlaid`（二级）、`rcp_pendant_plaque`、`rcp_pendant_leaf`、`rcp_showpiece_imperial_prism`（精抛明料） | **PROPOSED** |
| 2 | `icy_slice` | 概念：`raw_flat_elongated` <br>实播：`raw_round_egg` | `proc_cut_single_slab`（**实图：褐皮绿面厚切板，非高冰无色薄片**） | **按实图**：`mat_single_cut_slab`（`proc_cut_single_slab`）→ 去底皮修条 → `proc_polished_cushion_bar`；<br>**按名称语义**：仓库另存未接入 V3 的 `proc_icy_blue_flower` / `proc_icy_clear_crystal` | `CUT_SHOWCASE_CRUSTED`（按实图）；若改绑高冰图则为 `ROUGH_BLOCK_SKINNED` | 若按实图去皮：`rcp_bangle_light_flat`、`rcp_pendant_plaque`；<br>若按高冰语义改绑：`rcp_bangle_icy_clear`、`rcp_pendant_waterdrop`（**当前冲突待决**） | **UNRESOLVED** |
| 3 | `split_pair` | 概念：`raw_medium_block` <br>实播：`raw_round_egg` | `split_pair_imperial_green`（灰皮对半双绿块） | 直接：`mat_split_pair_imperial`（`split_pair_imperial_green`）<br>分半×2 + 去皮后：2× `mat_vivid_emerald_ingot`（`proc_vivid_emerald_ingot`）+ `scrap_crust_chips` + `scrap_jade_splinters` | `CUT_SHOWCASE_CRUSTED` →（分半剥皮）→ 2× `ROUGH_BLOCK_SKINNED` | `rcp_cabochon_imperial`、`rcp_pendant_plaque`、`rcp_pendant_leaf`、`rcp_bead_bracelet`（双半足量翠绿料） | **VERIFIED** |
| 4 | `windowed_good` | 概念：`raw_angular_crest`（**皮壳冲突**：实图属 `raw_medium_block` 灰皮）<br>实播：`raw_round_egg` | `win_big_imperial`（灰皮大开窗原石，**未切开**） | 直接：`mat_windowed_imperial_stone`（`win_big_imperial`）<br>必须经**二次解石/剥皮**后方可转化为 `mat_vivid_emerald_ingot`（或直接原石形态挂牌售卖） | `RAW_WINDOWED`（**不可直接进入成器工序**） | 路径 1：开窗原石直接展示/售卖；<br>路径 2：二次解石剥皮 → `rcp_pendant_plaque` / `rcp_cabochon_imperial` / `rcp_pendant_leaf` | **PROPOSED** |
| 5 | `dud_plain` | 概念：`raw_angular_crest` <br>实播：`raw_round_egg` | `split_pair_dud_gray`（干灰对半废石） | 直接：`mat_waste_dud_rock`（`split_pair_dud_gray`）→ 清扫/碎石归入 `scrap_crust_chips` / `scrap_table_debris` | `WASTE_SCRAP` | `rcp_dispose_dud_scrap`（清扫处理/废石回收，**严禁进入任何精品配方**） | **VERIFIED** |
| 6 | `white_mist_jade` | 概念：`raw_round_egg` <br>实播：`raw_round_egg` | `proc_white_mist_jade`（外白雾内浓绿去皮玉块） | 直接：`mat_white_mist_block`（`proc_white_mist_jade`） | `ROUGH_BLOCK_SKINNED` | `rcp_carving_cabbage`（白帮绿叶最佳巧雕）、`rcp_display_stand_disc`（`04` 主线 3 实证）、`rcp_pendant_waterdrop`、`rcp_pendant_safety_buckle` | **VERIFIED** |
| 7 | `spring_floating_flower` | 概念：`raw_flat_elongated` <br>实播：`raw_round_egg` | `proc_pastel_spring_cube`（**实图：纯浅晴水/豆绿小方块，0 紫色**） | 直接：`mat_pastel_spring_cube`（`proc_pastel_spring_cube`） | `ROUGH_BLOCK_SKINNED` | `rcp_pendant_safety_buckle`、`rcp_pendant_bean`、`rcp_carving_pixiu`（体量待确认）；**暂不建议直接掏大号手镯**（`26×24` 体量偏小且无紫色） | **PROPOSED** |
| 8 | `deep_oldmine` | 概念：`cut_half_wedge_dark`（**注意：实为半切过渡图，未切黑乌砂是 `raw_angular_crest`**）<br>实播：`raw_round_egg` | `proc_deep_oldmine_block`（深老坑油青浓绿厚方料） | 直接：`mat_deep_oldmine_block`（`proc_deep_oldmine_block`） | `ROUGH_BLOCK_SKINNED` | `rcp_bangle_deep_round`（高度匹配）、`rcp_pendant_leaf`、`rcp_pendant_plaque`、`rcp_bead_bracelet` | **VERIFIED** |
| 9 | `multifacet_prism` | 概念：`raw_medium_block` <br>实播：`raw_round_egg` | `proc_cut_multifacet_block`（多面几何切角鲜绿方玉） | 直接：`mat_multifacet_jade_block`（`proc_cut_multifacet_block`）<br>精抛可成 `proc_showpiece_imperial_prism`；重定型切方/修圆副产 `scrap_jade_splinters` | `ROUGH_BLOCK_SKINNED` | 路径 1（保棱面）：`rcp_showpiece_imperial_prism`（精抛鉴赏棱柱）；<br>路径 2（重定型）：`rcp_pendant_plaque`、`rcp_cabochon_imperial` | **PROPOSED** |
| 10 | `cracked_mixed` | 概念：`cut_half_wedge_dark`（半切过渡图）<br>实播：`raw_round_egg` | `cut_half_moss_broke`（半切垮掉干灰裂石心） | 直接：`mat_cracked_defect_rock`（`cut_half_moss_broke`）<br>敲解分拣后：主产 `scrap_crust_chips` + `scrap_table_debris`，可选低概率挑出微量 `scrap_jade_splinters` | `HALF_CUT`（瑕疵裂纹态，实质近废料） | `rcp_salvage_cracked_mixed`（拆解清扫 + 可选碎绿挑拣；**严禁直接制作手镯/玉牌/大摆件**） | **PROPOSED** |

---

## 三、重点分支深度审计（逐项拆解中间步骤与冲突）

以下重点针对任务要求专项核查的 5 个核心结果（`imperial_round`、`split_pair`、`windowed_good`、`multifacet_prism`、`cracked_mixed`）以及本轮像素核查新暴露的 2 个视觉偏差结果（`icy_slice`、`spring_floating_flower`）给出证据链分析：

### 3.1 `imperial_round`（帝王绿精品明料）— 证据等级：`PROPOSED`

- **V3 实播展示形态**：`split_face_showpiece.png`（`36×34`），表现为一块厚重深灰石皮完整包裹背面与外圈、仅正面切出一个圆形大帝王绿明面的原石切块。
- **为什么不能直接作为雕刻/磨镯坯料**：该资产本质是“切开一刀见满绿的赌石明料展示件”，外围仍有超过 35% 视觉面积的粗糙石皮。若直接进入打磨或雕刻，物理逻辑不成立。
- **必须补齐的中间步骤**：
  1. **形态转交**：在工作台或手持搬运阶段，可用同色系同皮壳的 `split_holdable_half.png`（`32×28`）衔接 `split_face_showpiece.png`。
  2. **前置去皮取芯（`stage_skin_and_core`）**：切除四周石皮，产出净玉肉块 `mat_imperial_core_block`（可复用 `proc_vivid_emerald_ingot.png`）或椭圆精坯 `proc_polished_oval_preform.png`，同时产出副产物 `scrap_crust_chips`（废皮）与 `scrap_jade_splinters`（边角高绿碎料）。
- **待决点**：`imperial_round` 是否允许进入手镯路线？现有 4 件手镯中并无“高饱和纯帝王绿手镯”（`prod_bangle_deep_round` 偏深老坑墨翠绿），因此本设计优先将其映射到 `rcp_cabochon_imperial`、`rcp_ring_inlaid`、`rcp_pendant_plaque`、`rcp_pendant_leaf` 与 `rcp_showpiece_imperial_prism`，避免错配色系。

### 3.2 `split_pair`（对半满绿双切块）— 证据等级：`VERIFIED`

- **V3 实播展示形态**：`split_pair_imperial_green.png`（`48×32`），两半对称灰皮原石并排平放，两侧切面均见鲜阳满绿。
- **仓库实证链**：`docs/reference_sheets/gems/04_stone_state_progression.png` 主线 1 明确给出 `raw_medium_block → win_small_peek → win_big_imperial → cut_half_hinged_green → split_pair_imperial_green → prod_cabochon_imperial`。
- **必须补齐的中间步骤**：
  1. **分料（`stage_split_halves`）**：双半结构天然对应 **2 份可独立加工的半石单元**（避免浪费“对半双切块”的视觉特征）。
  2. **去皮修方（`stage_skin_and_core`）**：剥除灰皮，分别产出 2 份 `mat_vivid_emerald_ingot`（`proc_vivid_emerald_ingot.png`），并副产 `scrap_crust_chips` 与 `scrap_jade_splinters`。
  3. **多路线分配**：可 1 份磨蛋面/无事牌 + 1 份切叶子或批量凑料做 `prod_bead_bracelet`。

### 3.3 `windowed_good`（开窗见绿俏色石）— 证据等级：`PROPOSED`

- **V3 实播展示形态**：`win_big_imperial.png`（`36×32`），一块完整包裹灰皮、仅在腹部擦开一个圆形绿窗的**未切开原石**。
- **两项核心审计发现**：
  1. **状态不是“已切开坯料”而是 `RAW_WINDOWED`**：在现实玉石加工和本仓库视觉逻辑中，开窗石仅完成“擦皮探肉”，内部尚有赌性且完全未剥皮，**绝对不能跳过二次切开/剥皮步骤直接制作手镯或吊坠**。
  2. **原石归属文档冲突**：[`docs/JADE_RESULT_MAPPING.md`](../JADE_RESULT_MAPPING.md) 第 12 行将 `windowed_good` 的原石记为 `raw_angular_crest.png`（棱角黑乌砂），但目检像素与 `04_stone_state_progression.png` 主线 1 证实 `win_big_imperial.png` 的灰皮轮廓与 `raw_medium_block.png` 完全一致（黑乌砂的开窗变体是 `win_multi_eyes.png`）。
- **合理加工去向（双路线提议）**：
  - **路线 A（低风险直售）**：保留开窗赌石形态，直接标价展示或售出（配合 `sign_raw_stones` / `tag_cat_raw`）。
  - **路线 B（二次解石去皮）**：消耗一次二次切割/剥皮工序（可复用 `stone_cutting` 语义或新增 `craft_decrust_windowed` 动作），将其转化为 `mat_vivid_emerald_ingot` 后接入 B/C 类配方（甚至在未来经营玩法中保留小概率“窗下变种/切垮”风险）。

### 3.4 `multifacet_prism`（多面几何棱晶料）— 证据等级：`PROPOSED`

- **V3 实播展示形态**：`proc_cut_multifacet_block.png`（`36×32`），已完全去皮，表面切出多道几何折面与明亮反光。
- **形态与加工路线张力**：该素材呈现现代宝石切工般的硬朗几何多面体，而非传统圆润牌坯或手镯板料。
- **推荐双轨路线**：
  1. **保棱面精抛路线（最自然）**：保留多面折射优势，经棱面细磨与精抛直接升级为仓库现成的高光展示件 **`proc_showpiece_imperial_prism.png`**（六角帝王绿棱柱明料），盘活这件目前未接入任何流程的精品素材。
  2. **重定型首饰路线（高损耗高回报）**：若要制作 `prod_pendant_plaque`（无事牌）或 `prod_cabochon_imperial`（圆润蛋面），必须经过**重定型修切（`stage_reshape_trim`）**，削去多余棱角，并明确产出可回收副产物 `scrap_jade_splinters`。

### 3.5 `cracked_mixed`（裂纹杂色瑕疵料）— 证据等级：`PROPOSED`

- **V3 实播展示形态**：`cut_half_moss_broke.png`（`40×32`），暗灰石块中缝半裂，内部显露干枯灰白色裂纹石心（视觉上无明显翠绿大块玉肉）。
- **文档与视觉差异**：[`docs/JADE_RESULT_MAPPING.md`](../JADE_RESULT_MAPPING.md) 与 `JADE_RESULT_ASSET_CATALOG.png` 描述其“局部有微翠但深裂横贯，黑癣杂质混生”，但实图 `cut_half_moss_broke.png` 几乎与废石无异（在 `04_stone_state_progression.png` 主线 4 中它本身就是切垮链路第 3 步）。
- **严谨材料去向（严禁分配精品成品）**：
  - **主路径（拆解废料）**：进入 `rcp_salvage_cracked_mixed` 敲解分拣，转化为 `scrap_crust_chips` + `scrap_table_debris`，由 `cleaning_stall` 清扫收尾。
  - **次级回收路径（待研究者确认）**：若希望体现它与 `dud_plain`（100% 纯废石）的玩法区分，可设定在敲解分拣时有固定/概率性回收少量 `scrap_jade_splinters`（边角绿碎料），攒齐多份后仅允许流入低门槛珠料路线；**严禁由单块 `cracked_mixed` 直接产出任何手镯、玉牌、蛋面或摆件**。

### 3.6 新发现的高风险视觉错位分支：`icy_slice`（`UNRESOLVED`）与 `spring_floating_flower`（`PROPOSED`）

1. **`icy_slice`（高冰飘花薄切片）— 判定 `UNRESOLVED`**：
   - **现状铁证**：V3 Manifest `stone_cutting_v3_showcase_icy_slice` 的 `material_type` 为 `"icy_floating_flower"`、`cut_type` 为 `"thin_translucent_slice"`，但 `tools/build_stone_cutting_v3.py:99` 实际将其渲染素材绑成了 **`proc_cut_single_slab.png`**（带厚重褐皮的实心绿面石板）。与此同时，仓库中真正呈现高冰飘花与纯高冰质感的 **`proc_icy_blue_flower.png`** 与 **`proc_icy_clear_crystal.png`** 均处于孤立未接线状态，进而导致成品 **`prod_bangle_icy_clear.png`** 失去合法 V3 原料入口。
   - **为什么不能私自填表掩盖**：因 V3 已冻结禁止改帧，短期内必须在以下方案中由研究者明确拍板：
     - **方案 I（数据层尊重语义，容忍 V3 展示图旧债）**：逻辑上允许 `icy_slice` 经“去皮切片”产出 `mat_icy_blue_flower`（用于解锁 `prod_bangle_icy_clear` / `prod_pendant_waterdrop`），并在文档中标注 V3 展示帧的视觉旧债留待 V4 修复；
     - **方案 II（严格尊重现有像素视觉）**：`icy_slice` 实际产出 `mat_single_cut_slab`（归入晴水/阳绿板料线），另为 `proc_icy_blue_flower` / `proc_icy_clear_crystal` 通过新来源（如开窗鉴石购料、二切分料或 V4 切石）建立独立获取入口。
2. **`spring_floating_flower`（春彩飘花方料）— 判定 `PROPOSED`**：
   - **现状铁证**：`proc_pastel_spring_cube.png` 实测 `purple = 0 px`，是纯浅豆绿/晴水色小方料（`26×24`）。
   - **架构影响**：不可将其强行当作“紫罗兰春彩料”去解释 `prod_round_beads_set` 中的紫色圆珠，也不宜当作 `prod_bangle_two_tone`（绿+黄翡）的原料；其真实视觉完美对应晴水系小件（`prod_pendant_safety_buckle`、`prod_pendant_bean`、`prod_carving_pixiu`）。

---

## 四、十种结果汇总统计与去向分布

| 证据等级 | 数量 | 包含的 `result_id` | 说明 |
|---|---:|---|---|
| **`VERIFIED`** | 4 | `split_pair`、`dud_plain`、`white_mist_jade`、`deep_oldmine` | 现有文件、像素视觉、`04_stone_state_progression.png` 演变链与目标材料/色系归属高度一致（**注**：仅代表材料映射证据，下游成品工艺链仍受 `J1_RECIPE_MATRIX.md` 的 `process_chain_confidence` 约束） |
| **`PROPOSED`** | 5 | `imperial_round`、`windowed_good`、`spring_floating_flower`、`multifacet_prism`、`cracked_mixed` | 映射具备合理性，但存在中间去皮步骤未具象化、命名与色系轻度偏差或体量/分拣规则待研究者确认 |
| **`UNRESOLVED`** | 1 | `icy_slice` | V3 实播图（褐皮绿板）与高冰飘花语义及仓库未接入高冰半成品之间存在直接矛盾，须研究者裁定 |

### 副产物与废料闭环原则

| 产物类型 | 对应资产 | 来源分支 | 唯一合法去向 |
|---|---|---|---|
| **完全废石** | `split_pair_dud_gray` | `dud_plain` | 废料清扫（`cleaning_stall`）/ 丢弃 / 极低残值回收 |
| **石皮与台面残渣** | `scrap_crust_chips`、`scrap_table_debris` | 所有去皮、分半、掏芯、雕刻及 `cracked_mixed` 敲解 | 桌面清扫（`cleaning_stall`） |
| **边角盖片** | `scrap_trim_slices` | 板料切边、重定型修切 | 废料清理或低价边角回收 |
| **高绿碎玉料** | `scrap_jade_splinters` | `imperial_round` / `split_pair` / `multifacet_prism` 取料副产，及 `cracked_mixed` 可选挑拣 | 攒料回流 C 类绿珠手串（`rcp_bead_bracelet`）或纯绿散珠 |
| **手镯掏芯（镯芯）** | *(当前仓库缺独立图，建议新增 `proc_bangle_core_disc`)* | 全部 A 类手镯掏芯工序 | 回流 B 类平安扣（`rcp_pendant_safety_buckle`）或小型吊坠 |
