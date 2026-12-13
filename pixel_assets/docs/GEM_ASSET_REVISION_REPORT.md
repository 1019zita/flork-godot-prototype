# 玉石与原石像素资产扩充精修验收报告（GEM_ASSET_REVISION_REPORT）

> **阶段定位**：Flork 资产修订 Phase A1.5 —— 任务 B（玉石 / 原石 / 玉石制品资产扩充与精修）。  
> **生产工具**：[`build_gems_a15.py`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/tools/build_gems_a15.py)（全程序化硬像素光栅，严格零抗锯齿 `alpha ∈ {0, 255}`，统一左上角 45° 光源与次表面半透折射着色）。

---

## 一、新增资产统计与目录总览

本次共扩充并精修产出 **49 件全新玉石 / 原石 / 成品珠宝与摆件资产** + **5 张高清预览与演变对照展板**，全部按职能归类存放于 [`pixel_assets/gems/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems) 子目录：

| 目标目录 | 资产数量 | 包含状态 / 品类清单 | 对应总览图 |
| --- | --- | --- | --- |
| [`gems/rough_stones/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/rough_stones) | **22 件** | 未切毛石 (`5`) / 开窗赌石 (`4`) / 半切过程 (`4`) / 完全切开与手持 (`5`) / 边角碎料 (`4`) | [`01_rough_stones_overview.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/previews/01_rough_stones_overview.png) |
| [`gems/processed_stones/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/processed_stones) | **11 件** | 单面切明料 / 多面切块 / 抛光牌坯与扁条 / 六角棱柱 / 高冰飘花 / 深浅绿与白雾过渡 | [`02_processed_stones_overview.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/previews/02_processed_stones_overview.png) |
| [`gems/finished_products/`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/finished_products) | **16 件** | 圆扁冰双色手镯 (`4`) / 玉牌平安扣水滴玉叶福豆 (`5`) / 蛋面散珠手串戒指 (`4`) / 瑞兽翠玉白菜底座玉璧 (`3`) | [`03_finished_products_overview.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/previews/03_finished_products_overview.png) |
| **旧版遗产目录兼容** | **13 件保留** | 根目录原有 `gem_*.png` 原封保留未删除，确保旧预演工具引用不断裂 | [`05_old_vs_new_gems_comparison.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/previews/05_old_vs_new_gems_comparison.png) |

---

## 二、彻底修复旧版问题的精修设计突破

详见前后对比图 [`05_old_vs_new_gems_comparison.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/previews/05_old_vs_new_gems_comparison.png)：

1. **终结“同胚换色小扁豆”**：旧版 `imperial_green / white / purple / floating_flower` 均共用同一个 `18×14` 压扁椭圆。新版按照真实玉料形态拆分为**斜坡明料、六角棱柱、抛光椭圆牌坯、水头长条料、饱满椭圆大蛋面、立起斜视圆条与扁条手镯**，每种资产拥有独立外轮廓。
2. **补全切石玩法最缺的原石状态链**：详见 4 条主线连续演变图 [`04_stone_state_progression.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/previews/04_stone_state_progression.png)：
   - **主线 1（经典灰皮大开赌石）**：`raw_medium_block (36×32)` → `win_small_peek` → `win_big_imperial` → `cut_half_hinged_green (40×32)` → `split_pair_imperial_green (48×32)` → `prod_cabochon_imperial (26×24)`，同一灰皮风化肌理贯穿始终。
   - **主线 2（沙皮扁长板料链）**：`raw_flat_elongated (44×26)` → `win_side_slab` → `proc_cut_single_slab (34×30)` → `proc_polished_cushion_bar (38×24)` → `prod_bangle_light_flat (34×24)` / `prod_pendant_plaque (28×36)`。
   - **主线 3（水石苔皮冰透白雾链）**：`raw_round_egg (36×32)` → `cut_half_icy_white` → `split_pair_light_spring` → `proc_white_mist_jade (34×30)` → `prod_bangle_icy_clear (34×24)` / `prod_display_stand_disc (38×38)`。
   - **主线 4（黑乌砂山料切垮与边角碎料）**：`raw_angular_crest (38×34)` → `win_multi_eyes` → `cut_half_moss_broke` → `split_pair_dud_gray` → `scrap_trim_slices (32×22)` → `scrap_table_debris (36×20)`。
3. **新增真正立体的翡翠次表面透亮与雕件摆件**：
   - 采用**左上 45° 高光切点 + 右下内部次表面散射折射池 + 精选深绿外描边 + 柔化棉絮白雾点群**，替代平板色带。
   - 修复旧版 `gem_jade_bead_bracelet` “8 粒悬空分离圆点”缺陷，新版 [`prod_bead_bracelet.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/finished_products/prod_bead_bracelet.png) (`34×34`) 绘制 12 颗紧密串联圆珠并配顶部黄金隔珠；另新增 [`prod_carving_pixiu.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/finished_products/prod_carving_pixiu.png)、[`prod_carving_cabbage.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/finished_products/prod_carving_cabbage.png) 与带红木托架的 [`prod_display_stand_disc.png`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/gems/finished_products/prod_display_stand_disc.png)。

---

## 三、全量资产明细表（尺寸 × 硬透明校验全通过）

### A. 毛石与切石过程 (`gems/rough_stones/` · 22 件)

| 子类 | 文件名 | 画布尺寸 | 设计特征与用途 |
| --- | --- | --- | --- |
| **未切原石** | `raw_small_pebble.png` | `24×20` | 手心小沙皮卵石 |
| | `raw_medium_block.png` | `36×32` | 经典中号灰皮风化毛石（块面裂纹） |
| | `raw_round_egg.png` | `36×32` | 水石圆卵苔皮毛石 |
| | `raw_flat_elongated.png` | `44×26` | 老坑扁长板料毛石（适于切手镯/牌子） |
| | `raw_angular_crest.png` | `38×34` | 棱角黑乌砂山料 |
| **开窗原石** | `win_small_peek.png` | `36×32` | 灰皮小口擦窗露翠（含立体凹槽石唇） |
| | `win_big_imperial.png` | `36×32` | 灰皮腹部开大窗见帝王绿 |
| | `win_side_slab.png` | `44×26` | 沙皮扁料侧面长开窗 |
| | `win_multi_eyes.png` | `38×34` | 黑乌砂三点开窗探绿 |
| **半切状态** | `cut_half_wedge_dark.png` | `38×34` | 切石机锯口微渗绿光（切石过渡用） |
| | `cut_half_hinged_green.png` | `40×32` | 半掀 V 口露正阳绿 |
| | `cut_half_icy_white.png` | `40×32` | 水石半剖见冰白雾芯 |
| | `cut_half_moss_broke.png` | `40×32` | 半切失败干灰石心 |
| **完全切开** | `split_pair_imperial_green.png` | `48×32` | 完整对半剖开帝王绿两半 |
| | `split_pair_light_spring.png` | `48×32` | 水石对半切开晴水带白雾 |
| | `split_pair_dud_gray.png` | `48×32` | 完全切垮对半干石 |
| | `split_face_showpiece.png` | `36×34` | 桌面正面展示大绿切面 |
| | `split_holdable_half.png` | `32×28` | 适配 Flork 双臂举持的半切单块 |
| **边角碎料** | `scrap_crust_chips.png` | `28×20` | 敲落废石皮碎块 |
| | `scrap_trim_slices.png` | `32×22` | 切石盖子边角料片 |
| | `scrap_jade_splinters.png` | `28×22` | 鲜翠小碎料（散料/珠胚） |
| | `scrap_table_debris.png` | `36×20` | 工作台散落混合碎屑与绿渣 |

### B. 半成品与切抛玉料 (`gems/processed_stones/` · 11 件)

- `proc_cut_single_slab.png` (`34×30`) · `proc_cut_multifacet_block.png` (`36×32`) · `proc_polished_oval_preform.png` (`28×32`) · `proc_polished_cushion_bar.png` (`38×24`)
- `proc_showpiece_imperial_prism.png` (`32×34`) · `proc_icy_clear_crystal.png` (`30×28`) · `proc_icy_blue_flower.png` (`30×28`)
- `proc_vivid_emerald_ingot.png` (`30×26`) · `proc_pastel_spring_cube.png` (`26×24`) · `proc_deep_oldmine_block.png` (`30×28`) · `proc_white_mist_jade.png` (`34×30`)

### C. 玉石成品与雕刻摆件 (`gems/finished_products/` · 16 件)

- **手镯**：`prod_bangle_deep_round.png` (`34×24`) · `prod_bangle_light_flat.png` (`34×24`) · `prod_bangle_icy_clear.png` (`34×24`) · `prod_bangle_two_tone.png` (`34×24`)
- **吊坠与玉牌**：`prod_pendant_plaque.png` (`28×36`) · `prod_pendant_safety_buckle.png` (`28×32`) · `prod_pendant_waterdrop.png` (`24×34`) · `prod_pendant_leaf.png` (`26×34`) · `prod_pendant_bean.png` (`24×34`)
- **戒面珠串**：`prod_cabochon_imperial.png` (`26×24`) · `prod_round_beads_set.png` (`30×26`) · `prod_bead_bracelet.png` (`34×34`) · `prod_ring_inlaid.png` (`26×28`)
- **小型摆件**：`prod_carving_pixiu.png` (`34×30`) · `prod_carving_cabbage.png` (`30×34`) · `prod_display_stand_disc.png` (`38×38`)
