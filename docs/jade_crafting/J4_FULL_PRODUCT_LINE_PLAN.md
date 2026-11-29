# Phase J4：全玉石产品线加工分支与资产补齐总规划（`J4_FULL_PRODUCT_LINE_PLAN`）

> **规划目标**：将仓库中现有的全量 **16 件正式成品** 与 **3 条 E 类闭环配方（共 19 条）** 全部打通为可玩、可视化的多分支加工链路；并明确后续补图存放目录、两层动作复用/专属烘焙设计、新增切石结果分支及总体推进节奏。

---

## 一、核心核查结论：为什么“不缺成品却还缺素材”？

经逐文件对比历史目录 `C:\Users\ASUS\Desktop\flork\pixel_assets\gems\` 与正式仓库 `assets/gems/`（排除 `previews/`）：
1. **成品图与基础料已 100% 一致入库**：两边共计 **63 张 PNG 逐字节一致（`0 DIFF`、`0 MISSING_IN_REPO`）**，[`assets/gems/finished_products/`](../../assets/gems/finished_products) 中的全量 **16 件成品图**均已作为正式资产存在。
2. **实际缺口在三处中间与源头环节**：
   - **中间工序坯料（Materials）**：例如未装座玉璧、粗雕白菜坯、粗雕貔貅坯、纯绿散珠中间态、手镯画线片料/粗环（除深老坑手镯 3 件坯已在 `assets/crafting/` 试点外，其余品类缺中间坯）。
   - **专用工艺道具与外部配件（Tools & Accessories）**：例如套筒掏芯钻具、微雕刀、细孔钻针、镶嵌钳、红绳/18K 金扣、空 18K 金戒托、独立红木底座等。
   - **缺源色系的上游切石入口**：`proc_icy_blue_flower`（高冰飘花）、`proc_icy_clear_crystal`（纯高冰）、`proc_violet_jade_block`（紫罗兰）、`proc_two_tone_green_yellow`（黄加绿）静态块料已画好，但尚无对应 V3 切石结果分支投喂给玩家。
3. **新增静态素材红线（`test_01` 保护隔离）**：
   - 受保护目录 `assets/gems/`、`assets/props/`、`assets/crafting/` 等不允许改动或直接写入新文件；
   - **后续所有补画的加工中间坯、工具与配件统一新建放在 `assets/crafting_j4/{materials,tools,accessories}/` 下。**

---

## 二、两层动作架构（通用复用 + 工艺专属烘焙）

为兼顾工作量与视觉表现，“加工”动作群采用 **两层混合架构**：

1. **第一层：通用复用动作组（已完成，直接服务多条路线）**
   - `craft_decrust_trim`（30 帧）：去皮修形 / 分半取净料
   - `jade_polishing`（34 帧）：台式抛光轮与抛光垫粗细抛光
   - `craft_product_showcase`（18 帧）：通过 `OverlayGemSprite` 事件动态叠加任意成品/明料 PNG，1 套动作展示全部 16+ 成品
   - `craft_workbench_return`（12 帧）：工作台工具收回，`on_complete: "idle"`
   - `cleaning_stall`（38 帧）：废石碎渣清理收尾

2. **第二层：各工艺线专属烘焙动作（随后续分支逐批新增）**
   - 因不同工艺（套筒掏芯、浅浮雕刻、微小打孔穿绳、金工抓镶、多颗串珠、敲解分拣、装嵌木座）手势、台面道具摆放和坯料形变完全不同，需按工艺阶段**逐一烘焙独立的一级动画目录**（`assets/animations/<stage_anim_id>/`）：
     - `craft_contour_cut`（轮廓线锯切形）
     - `craft_drill_hole`（微钻打孔 / 平安扣中心取孔）
     - `craft_string_mount`（配金扣穿红绳）
     - `craft_carve_rough`（玉雕粗胚成型）
     - `craft_carve_detail`（刻刀精细雕琢纹路/叶脉）
     - `craft_mount_stand`（安装独立红木底座）
     - `craft_bangle_coring`（画线 + 套筒掏芯脱离镯芯）
     - `craft_bangle_shaping`（手镯内外圈修形）
     - `craft_wash_rinse`（喷壶洗净浮尘）
     - `craft_ring_inlay`（蛋面配空托压爪镶嵌）
     - `craft_bead_cutting`（碎料/整料切方倒角滚珠）
     - `craft_string_beads`（弹力绳加金隔珠穿串）
     - `craft_salvage_sort`（杂裂料敲解避裂挑拣绿碎料）

---

## 三、全量 19 条配方（16 成品 + 3 闭环）缺口与排期矩阵

| # | `recipe_id` | 类别 | 上游切石入口 | 已有中间坯 / 原料 | 需补素材（`assets/crafting_j4/`） | 动作组成（通用复用 + 专属烘焙） | 当前状态 | 推荐优先级 |
|---:|---|---|---|---|---|---|---|---|
| 1 | `rcp_dispose_dud_scrap` | E 闭环 | `dud_plain` / 废料 | 全部齐全 | 无 | 复用 `cleaning_stall` | **ACTIVE（已完成）** | 已落地 |
| 2 | `rcp_cabochon_imperial` | C 蛋面 | `imperial_round` / `split_pair` / `windowed_good` | `proc_imperial_decrust_half`、`proc_vivid_emerald_ingot`、`proc_cabochon_rough`、`proc_polished_oval_preform` | 无 | 复用 `craft_decrust_trim` → `jade_polishing` → `craft_product_showcase` → `craft_workbench_return` | **ACTIVE（已完成）** | 已落地 |
| 3 | `rcp_showpiece_imperial_prism` | E 明料 | `multifacet_prism` | `proc_cut_multifacet_block` → `proc_showpiece_imperial_prism` | 无 | 复用 `jade_polishing` → `craft_product_showcase` → `craft_workbench_return` | **ACTIVE（已完成）** | 已落地 |
| 4 | `rcp_salvage_cracked_mixed` | E 闭环 | `cracked_mixed` | `cut_half_moss_broke`、`scrap_jade_splinters` | `tools/prop_salvage_hammer.png` | **专属** `craft_salvage_sort` + 复用 `cleaning_stall` | 待做 | **P1（B 批顺带可做）** |
| 5 | `rcp_pendant_plaque` | B 吊坠 | `split_pair` / `imperial_round` / `deep_oldmine` | `proc_polished_cushion_bar` | `materials/proc_plaque_blank_raw.png`、`tools/prop_fine_drill.png`、`accessories/ext_gold_bail_red_cord.png` | **专属** `craft_contour_cut` + `craft_drill_hole` + `craft_string_mount`；复用抛光+展示 | 待做 | **P1（B 类线复用最多）** |
| 6 | `rcp_pendant_safety_buckle` | B 吊坠 | `spring_floating_flower` / 手镯镯芯副产 | `proc_pastel_spring_cube`、`byprod_bangle_core_deep` | `materials/proc_buckle_blank_undrilled.png`、`accessories/ext_red_cord_top_bead.png` | **专属** `craft_contour_cut` + `craft_drill_hole` + `craft_string_mount`；复用抛光+展示 | 待做 | **P1（与无事牌共享动作）** |
| 7 | `rcp_pendant_waterdrop` | B 吊坠 | `white_mist_jade` /（或新增高冰分支） | `proc_white_mist_jade` / `proc_icy_blue_flower` | `materials/proc_waterdrop_preform.png`、`accessories/ext_gold_bail.png` | 复用 `craft_contour_cut` + `craft_drill_hole` + `craft_string_mount` + 抛光+展示 | 待做 | **P1（与 B 类共享）** |
| 8 | `rcp_pendant_leaf` | B 吊坠 | `split_pair` / `imperial_round` / `deep_oldmine` | `proc_polished_oval_preform` | `materials/proc_leaf_carved_rough.png`、`tools/prop_carving_knife.png` | **专属** `craft_carve_detail` + 复用 `craft_contour_cut` / `craft_drill_hole` / `craft_string_mount` / 抛光 / 展示 | 待做 | **P1（开启微雕通用能力）** |
| 9 | `rcp_pendant_bean` | B 吊坠 | `spring_floating_flower` | `proc_pastel_spring_cube` | `materials/proc_bean_carved_rough.png` | 复用 `craft_contour_cut` + `craft_carve_detail` + `craft_drill_hole` + `craft_string_mount` + 抛光 + 展示 | 待做 | **P1（零新动作扩展）** |
| 10 | `rcp_carving_cabbage` | D 摆件 | `white_mist_jade` | `proc_white_mist_jade` | `materials/proc_carving_cabbage_rough.png`、`tools/prop_rotary_carver.png` | **专属** `craft_carve_rough` + `craft_wash_rinse`；复用 `craft_carve_detail` / 抛光 / 展示 | 待做 | **P2（D 类雕件线）** |
| 11 | `rcp_carving_pixiu` | D 摆件 | `white_mist_jade` / `spring_floating_flower` | `proc_white_mist_jade` | `materials/proc_carving_pixiu_rough.png` | 复用 `craft_carve_rough` + `craft_carve_detail` + 抛光 + `craft_wash_rinse` + 展示 | 待做 | **P2（与白菜共享雕刻动作）** |
| 12 | `rcp_display_stand_disc` | D 摆件 | `white_mist_jade` | `proc_white_mist_jade` | `materials/proc_disc_blank_polished.png`、`materials/byprod_bangle_core_mist.png`、`accessories/ext_mahogany_stand.png` | **专属** `craft_mount_stand`；复用 `craft_contour_cut` / `craft_drill_hole` / `craft_carve_detail` / 抛光 / 展示 | 待做 | **P2（D 类摆件收官）** |
| 13 | `rcp_bangle_deep_round` | A 手镯 | `deep_oldmine` | `proc_bangle_slab_deep`、`proc_bangle_ring_rough_deep`、`byprod_bangle_core_deep`（已入库） | `tools/prop_bangle_coring_drill.png` | **专属** `craft_bangle_coring` + `craft_bangle_shaping`；复用抛光 / `craft_wash_rinse` / 展示 | 待做 | **P3（A 类手镯首条）** |
| 14 | `rcp_bangle_light_flat` | A 手镯 | `icy_slice`（实图褐皮绿板去皮条料） / `white_mist_jade` | `proc_cut_single_slab`、`proc_polished_cushion_bar` | `materials/proc_bangle_slab_light.png`、`materials/proc_bangle_ring_rough_light.png`、`materials/byprod_bangle_core_light.png` | 复用 `craft_bangle_coring` + `craft_bangle_shaping` + 抛光 + 清洗 + 展示 | 待做 | **P3（复用手镯动作）** |
| 15 | `rcp_ring_inlaid` | C 镶嵌 | 二级成品 `prod_cabochon_imperial` | `prod_cabochon_imperial` | `accessories/ext_gold_ring_setting.png`、`tools/prop_setting_pliers.png` | **专属** `craft_ring_inlay`；复用抛光 / 展示 | 待做 | **P4（C 类二级镶嵌）** |
| 16 | `rcp_bead_bracelet` | C 珠串 | 4× `scrap_jade_splinters` 或整料切珠 | `scrap_jade_splinters` | `materials/proc_green_beads_unstrung.png`、`accessories/ext_gold_spacer_cord.png` | **专属** `craft_bead_cutting` + `craft_string_beads`；复用 `craft_drill_hole` / 抛光 / 展示 | 待做 | **P4（盘活绿碎料副产）** |
| 17 | `rcp_bangle_icy_clear` | A 手镯 | **需新增 V3 结果分支 `icy_clear`** | `proc_icy_blue_flower`、`proc_icy_clear_crystal`（已入库） | `materials/proc_bangle_slab_icy.png`、`materials/proc_bangle_ring_rough_icy.png`、`materials/byprod_bangle_core_icy.png` + 新切石展示帧 | 复用手镯全套动作；新增 V3 showcase 目录 | 待解锁 | **P5（需新切石入口）** |
| 18 | `rcp_bangle_two_tone` | A 手镯 | **需新增 V3 结果分支 `two_tone`** | `proc_two_tone_green_yellow`（已入库） | `materials/proc_bangle_slab_two_tone.png`、`materials/proc_bangle_ring_rough_two_tone.png`、`materials/byprod_bangle_core_green.png` + 新切石展示帧 | 复用手镯全套动作；新增 V3 showcase 目录 | 待解锁 | **P5（需新切石入口）** |
| 19 | `rcp_round_beads_set` | C 散珠 | **需新增 V3 结果分支 `violet_spring`** | `proc_violet_jade_block`（已入库）、`scrap_jade_splinters`、`proc_icy_clear_crystal` | `materials/proc_beads_mixed_rough.png` + 新切石展示帧 | 复用 `craft_bead_cutting` + `craft_drill_hole` + 抛光 + 展示 | 待解锁 | **P5（需新切石入口）** |

---

## 四、新增 V3 切石结果分支规划（P5，零改动冻结 10 个分支）

严格遵守红线：**现有 10 个 `stone_cutting_v3_showcase_*` 目录下任何 JSON 与 PNG 严禁修改**。为彻底打通库存里已有的 3 种高阶/特殊料源，按同规格（480×280、12 帧、`on_complete: "stone_cutting_v3_return"`）**平级新增 3 个新一级目录**：

| 新增动画目录名 | 展示核心玉料 PNG（已存在） | 对应 `material_id` | 解锁下游成品 |
|---|---|---|---|
| `stone_cutting_v3_showcase_icy_clear` | `assets/gems/processed_stones/proc_icy_blue_flower.png` / `proc_icy_clear_crystal.png` | `mat_icy_blue_flower` / `mat_icy_clear_crystal` | `rcp_bangle_icy_clear`、高冰水滴 `rcp_pendant_waterdrop`、散珠 |
| `stone_cutting_v3_showcase_violet_spring` | `assets/crafting/materials/proc_violet_jade_block.png` | `mat_violet_jade_block` | `rcp_round_beads_set`（含紫散珠套装） |
| `stone_cutting_v3_showcase_two_tone` | `assets/crafting/materials/proc_two_tone_green_yellow.png` | `mat_two_tone_green_yellow` | `rcp_bangle_two_tone`（黄加绿巧色手镯） |

> 届时只需更新 `animation_controller.gd` 的 V3 权重池（通过 `data/jade_crafting/` 扩展或向后兼容注册新目录）与 `material_catalog.json`，无需改动已冻结 V3 帧文件。

---

## 五、全工程分期推进节奏总览

1. **阶段 J5A（本阶段目标）：日常经营主动作组（4 动作，暂不含买卖/客人）**
   - `idle_peek_around`（摊位后左右探头探脑）
   - `greet_customer`（摇蒲扇+举 `OPEN!` 牌招揽，无客人出现）
   - `idle_lean_whistle`（绕到桌前左侧倚桌吹口哨 + 飘音符）
   - `idle_stool_thinker`（桌后长臂搬右侧小凳至身后，坐下呈沉思者状，再搬回原位）
2. **阶段 J4（多加工分支与补图推进，按 P1 → P5 分批）**
   - 每批固定闭环：补画专属中间坯/工具/配件到 `assets/crafting_j4/` → 生成对应专属烘焙动作 → 接入 `data/jade_crafting/*.json` 激活配方 → Python/Godot QA 验收。
3. **阶段 J6（最终串联状态机与体验抛光）**
   - 日常待机随机调度状态机（空闲 `N` 秒后按权重触发 `idle_peek_around` / `greet_customer` / `idle_lean_whistle` / `idle_stool_thinker` 等）；
   - 切石 → 加工无缝连续过渡（`craft_handoff_from_cut` + `craft_wait_recipe_select` `hold` 停帧选配方，打通 `MODE_CONTINUOUS`）；
   - 库存 `user://crafting_inventory.json` 持久化与托盘状态提示。
4. **暂缓项（待用户后续明确需求再启动）**
   - 摊位买卖成交闭环（`celebrate_sale`、客人形象、出现方式、交互及挂牌出售逻辑），待确定客人设定后再单独设计。
