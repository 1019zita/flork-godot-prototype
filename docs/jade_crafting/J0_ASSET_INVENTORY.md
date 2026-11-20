# Phase J0：玉石加工系统现有资产全量盘点与审计报告（`J0_ASSET_INVENTORY`）

> **文档状态**：Phase J0 审计交付物（只读审计，未修改任何代码、Manifest 或冻结图像资产）  
> **审计基准提交**：GitHub 远端 `origin/main` = `0188097f27cd3419294a29a6a116b668e98aa618`（`Merge pull request #2 from 1019zita/docs/v3-freeze-and-cleanup`，tree SHA `35e6e59c06fbf888cc466a098b33710c56d26d8c`；与本地工作树 `docs/v3-freeze-and-cleanup` 提交 `37513c1` 内容逐字节一致）  
> **本地工作区与审阅分支说明**：J0 审计初始工作分支 `jade_crafting_design` 曾停留在本地历史提交 `f48ec40`（落后 `origin/main` 10 个主线及合并提交）；本报告全部文件级统计、视觉核查与 SHA-256 校验均直接针对 `origin/main`（`0188097`）完整树执行，现已基于 `origin/main`（`0188097`）切出干净审阅分支 `docs/jade-crafting-j0-j1` 提交四份交付文档。

---

## 一、仓库基线与冻结资产核验结论

### 1.1 Git 远端与 PR 合并状态（现状）

| 项 | 核验结果 | 证据来源 |
|---|---|---|
| 远端仓库 | `https://github.com/1019zita/flork-godot-prototype.git` | `git remote -v` |
| `origin/main` 最新提交 | `0188097f27cd3419294a29a6a116b668e98aa618` | `git ls-remote origin refs/heads/main` |
| PR #1 合并状态 | 已合入 `main`（提交 `0819603`，来源分支 `fix/flork-mouth-geometry-v4` / `b7424bf`） | `git log --graph` |
| PR #2 合并状态 | 已合入 `main`（提交 `0188097`，来源分支 `docs/v3-freeze-and-cleanup` / `37513c1`） | `git show --stat 0188097` |
| 本地分支关系 | 本地 `main` 与当前工作区 `jade_crafting_design` 位于 `f48ec40`；另一本地 worktree `fix_flork_mouth_geometry` 位于 `37513c1`（工作区干净且与 `0188097` tree 哈希完全一致） | `git worktree list` / `git rev-parse` |

### 1.2 冻结基线 SHA-256 逐文件复核（现状）

对照 [`docs/animation/FROZEN_ANIMATION_BASELINES.md`](../animation/FROZEN_ANIMATION_BASELINES.md) 全部登记项，在 `origin/main`（`0188097`）树上逐文件实算 SHA-256：

| 校验范围 | 登记项数 | 匹配数 | 漂移数 | 结论 |
|---|---:|---:|---:|---|
| Stone Cutting V3 全部序列帧 PNG（12 目录） | 188 | 188 | 0 | **100% PASS** |
| Stone Cutting V3 `manifest.json` 与帧集聚合 SHA-256 | 12 组（24 项） | 12 组 | 0 | **100% PASS** |
| 核心控制器、注册表、场景、脚本与测试锚点文件 | 11 | 11 | 0 | **100% PASS** |

---

## 二、全仓库 `assets/` 实际文件统计与旧文档偏差修正

### 2.1 当前仓库 `assets/` 实测 PNG 总账（现状）

| 资产目录 | 实际 PNG 数量 | 非 PNG 关键文件 | 是否纳入本次 J0 玉石加工总表 |
|---|---:|---|:---:|
| `assets/gems/rough_stones/` | 22 | — | 是 |
| `assets/gems/processed_stones/` | 11 | — | 是 |
| `assets/gems/finished_products/` | 16 | — | 是 |
| `assets/gems/` 根目录 | **0** | 无 | —（见 2.2 偏差修正） |
| `assets/props/` | 14 | — | 是 |
| `assets/scene/` | 5 | — | 是 |
| `assets/effects/` | 4 | — | 是 |
| `assets/dialogue_bubbles/` | 10 | — | 是 |
| `assets/signs/` | 8 | — | 是 |
| `assets/signs/labels/` | 10 | — | 是 |
| `assets/characters/`（根目录） | 6 | — | 否（历史角色参考） |
| `assets/characters/locked/` | 7 | — | 否（冻结角色母版） |
| `assets/fonts/` | 1 | `PIXEL_FONT_GUIDE.md` | 否（像素字库） |
| `assets/animations/`（23 个一级目录） | 319 | 23 份 `manifest.json`、21 份 `.gif`、`timeline.json`、`stone_cutting_sheet.json` | 架构复用分析见 `J1_PIPELINE_ARCHITECTURE.md` |
| **全仓 `assets/` 合计** | **433** | — | **J0 重点盘点静帧资产：100 张** |

> 其中 `assets/animations/` 的 319 张 PNG 组成为：`idle`（10）+ `stone_cutting`（40 帧 + 1 张 `spritesheets/stone_cutting_sheet.png` = 41）+ `stone_showcase`（0，跨目录复用 `stone_cutting`）+ `stone_cutting_return`（6）+ `stone_cutting_v2_*`（7 目录 74 帧）+ `stone_cutting_v3_*`（12 目录 188 帧）= 319。

### 2.2 针对旧文档过时/偏差记录的纠偏清单（现状）

遵照本轮禁止修改既有文档的规定，以下偏差仅在本审计报告中正式立账修正：

1. **旧版 13 件兼容玉石不存在于仓库**：[`docs/ANIMATION_ASSET_REFERENCE.md`](../ANIMATION_ASSET_REFERENCE.md) 第 32 行与第 2.4 节登记“`assets/gems/` 根目录有 13 件旧兼容 `gem_*.png`（总计 49 + 13 = 62 件，且 `2026-11-12` 历史静帧基线为 127 张）”。经文件级实查，`assets/gems/` 根目录下**仅有 3 个子目录，不存在任何 `gem_*.png` 文件**；当前静帧资产总数为 `127 - 13 = 114` 张，玉石资产实际为 **49 件**（`22 + 11 + 16`）。
2. **部分道具与场景图存在半透明像素（非严格硬 Alpha）**：[`docs/ANIMATION_ASSET_REFERENCE.md`](../ANIMATION_ASSET_REFERENCE.md) 虽强调硬透明规范，但实测像素 Alpha 通道显示：
   - `assets/gems/`（49/49）、`assets/effects/`（4/4）、`assets/dialogue_bubbles/`（10/10）、`assets/signs/`（18/18）全部严格满足 `alpha ∈ {0, 255}`；
   - **`assets/props/` 中有 5 张图含半透明像素 (`0 < alpha < 255`)**：`prop_digital_scale.png`（42 px）、`prop_flashlight.png`（31 px）、`prop_magnifier.png`（39 px）、`prop_small_stool.png`（59 px）、`prop_stone_cutter.png`（64 px）；
   - **`assets/scene/` 中有 4 张图含半透明像素**：`scene_table_cloth_drape.png`（112 px）、`scene_table_cloth_runner.png`（114 px）、`scene_table_complete.png`（188 px）、`scene_table_wood.png`（104 px）。
   - 后续 J2 制作动画合成帧时，必须沿用 `tools/build_stone_cutting_v3.py` 的 `_enforce_hard_alpha()` 阈值化处理，防止半透明像素透传到动画成片。
3. **关键玉石资产的文字描述与实际像素视觉严重不符（像素实测证实）**：
   - `proc_cut_single_slab.png`：在 [`docs/JADE_RESULT_MAPPING.md`](../JADE_RESULT_MAPPING.md) 中被绑定为 `icy_slice`（“高冰飘花薄切片”），但**实际画面是厚重的褐灰皮壳原石斜切出一块明翠绿平面**（实测褐色皮壳 58 px + 灰色石皮 131 px + 翠绿 185 px），**完全不是无色/冰蓝高冰薄片**。
   - `proc_pastel_spring_cube.png`：在 [`docs/JADE_RESULT_MAPPING.md`](../JADE_RESULT_MAPPING.md) 与 `JADE_RESULT_ASSET_CATALOG.png` 中被称为“春彩飘花方料（浅紫春底与翠绿相间）”，但**实际像素中紫色像素为 `0 px`**，整体为纯净清爽浅豆绿/晴水色方块（绿 210 / 213 px）。
   - `prod_bangle_two_tone.png`：[`docs/ANIMATION_ASSET_REFERENCE.md`](../ANIMATION_ASSET_REFERENCE.md) 写作“春带彩/绿白双色特色手镯”，但**实际像素为浓翠绿底 + 右上弧段醒目橙黄/黄翡色块**（橙黄 16 px + 棕黄过渡 24 px，紫色 0 px），对应“绿+黄翡”双色巧雕镯。
   - `prod_bangle_icy_clear.png`：旧文档写作“冰透无色高冰手镯”，**实际像素为冰蓝白底点缀少量翠绿飘花**（冰蓝白 172 px + 亮点白 109 px + 翠绿飘花点 4 px），实为“高冰透底飘翠花手镯”。
   - `prod_round_beads_set.png`：旧文档仅写作“散装抛光翡翠圆珠组”，**实际像素包含 4 颗不同色系圆珠**：1 颗正阳绿、1 颗冰白、1 颗浅晴水、**1 颗明显紫罗兰/春彩紫珠（27 px 紫色像素）**；而全仓 `rough_stones/` 与 `processed_stones/` 中**没有任何紫色原石或半成品**。

---

## 三、统一材料加工状态定义（`material_state`）

为确保 J0/J1 四份文档口径一致，统一定义以下 9 种材料状态枚举：

| `material_state` | 中文定义 | 物理含义 |
|---|---|---|
| `RAW_UNCUT` | 未切毛石 | 完整皮壳包裹，尚未开窗或切割 |
| `RAW_WINDOWED` | 开窗原石 | 局部擦窗露玉肉，仍包裹完整石皮，需二次切开/去皮 |
| `HALF_CUT` | 半切过程态 | 切入一半或半掀 V 口，尚未完全剖分 |
| `CUT_SHOWCASE_CRUSTED` | 切开带皮展示/明料态 | 已剖开露大面玉肉，但仍带厚重外皮或双半并排展示形态，**不可直接当作精坯雕刻/磨镯** |
| `ROUGH_BLOCK_SKINNED` | 去皮毛坯料 | 已剥离外皮并呈方料/厚块/冰料形态，可直接进入切片、取芯或粗雕 |
| `PREFORM_POLISHED` | 定型抛光精坯 | 已修形并半抛光（如椭圆牌坯、长条枕料），接近成品轮廓 |
| `FINISHED_PRODUCT` | 最终成品 | 已完成抛光、打孔、穿绳、镶嵌或安装底座的成器 |
| `BYPRODUCT_USABLE` | 可回收高绿边角料 | 切割/取料产生的高鲜度碎绿或边角片，可回流小珠/小戒面路线 |
| `WASTE_SCRAP` | 废石与石渣 | 无玉肉或干垮石皮、混合台面废渣，仅走清扫/丢弃/低价值处置 |

---

## 四、玉石加工系统全量资产总表（共 100 件静帧资产）

> 表格字段严格遵循 J0 规范：`asset_id`、`file_path`、`asset_type`、`display_name`、`dimensions`、`alpha`、`visual_description`、`material_type`、`material_state`、`usable_for`、`evidence`、`status`。  
> 缩写说明：`hard{0,255}` 表示 RGBA 严格硬透明（仅含 0 与 255）；`semi(Npx)` 表示存在 `N` 个半透明像素（`0 < a < 255`）。

### 4.1 原石、开窗、半切、切开料与边角料（`assets/gems/rough_stones/` · 22 件）

| asset_id | file_path | asset_type | display_name | dimensions | alpha | visual_description | material_type | material_state | usable_for | evidence | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `raw_small_pebble` | `assets/gems/rough_stones/raw_small_pebble.png` | 原石 | 小号沙皮卵石 | `24×20` | `hard{0,255}` | 浅黄褐色圆润沙皮小毛石，表面带细微颗粒纹理 | `raw_sand_pebble`（未切未知玉质） | `RAW_UNCUT` | 切石前置（小料赌石/暂未接入 V3） | 实图目检 `01_rough_stones_overview.png` | 已确认 |
| `raw_medium_block` | `assets/gems/rough_stones/raw_medium_block.png` | 原石 | 经典灰皮风化毛石块 | `36×32` | `hard{0,255}` | 灰白色带斜向风化裂纹皮壳的中型毛石块 | `raw_gray_crust_boulder` | `RAW_UNCUT` | 切石前置（对应灰皮开窗与帝王绿双半链） | 实图目检 + `04_stone_state_progression.png` 主线 1 | 已确认 |
| `raw_round_egg` | `assets/gems/rough_stones/raw_round_egg.png` | 原石 | 水石圆卵苔皮毛石 | `36×32` | `hard{0,255}` | 暗灰绿色圆卵形水石毛料，表面有柔和斜纹 | `raw_moss_water_stone` | `RAW_UNCUT` | **V3 `base` 唯一实播原石**；概念上亦属水石/白雾链 | `tools/build_stone_cutting_v3.py:405` + `04` 主线 3 | 已确认 |
| `raw_flat_elongated` | `assets/gems/rough_stones/raw_flat_elongated.png` | 原石 | 扁长板料毛石 | `44×26` | `hard{0,255}` | 土黄褐色扁平长条状毛石，上部带浅裂痕 | `raw_flat_slab_boulder` | `RAW_UNCUT` | 切石前置（扁平顺切出板料，适合手镯/玉牌胚） | 实图目检 + `04_stone_state_progression.png` 主线 2 | 已确认 |
| `raw_angular_crest` | `assets/gems/rough_stones/raw_angular_crest.png` | 原石 | 棱角黑乌砂山料 | `38×34` | `hard{0,255}` | 深炭黑色尖棱多面山料，表面有硬朗折面高光 | `raw_black_crust_mountain` | `RAW_UNCUT` | 切石前置（黑乌砂高风险赌石：多眼开窗/老坑或切垮） | 实图目检 + `04_stone_state_progression.png` 主线 4 | 已确认 |
| `win_small_peek` | `assets/gems/rough_stones/win_small_peek.png` | 原石（开窗） | 灰皮小口擦窗露翠 | `36×32` | `hard{0,255}` | 与 `raw_medium_block` 同轮廓灰皮毛石，右下局部擦开小绿窗 | `windowed_green` | `RAW_WINDOWED` | 鉴石（`stone_inspection`）、进一步开大窗或切石 | 实图目检 + `04` 主线 1 | 已确认 |
| `win_big_imperial` | `assets/gems/rough_stones/win_big_imperial.png` | 原石（开窗） | 灰皮腹部开大窗见帝王绿 | `36×32` | `hard{0,255}` | 与 `raw_medium_block` 同轮廓灰皮毛石，中部大圆形开窗见高饱和亮绿 | `windowed_green` | `RAW_WINDOWED` | V3 `windowed_good` 展示态；加工前须二次切开去皮 | 实图目检 + V3 `windowed_good` Manifest | 已确认 |
| `win_side_slab` | `assets/gems/rough_stones/win_side_slab.png` | 原石（开窗） | 扁石侧面顺窗晴水绿 | `44×26` | `hard{0,255}` | 与 `raw_flat_elongated` 同轮廓扁石，顶面长条开窗见晴水绿肉 | `windowed_spring_slab` | `RAW_WINDOWED` | 鉴石、顺切单面明料（`proc_cut_single_slab`） | 实图目检 + `04` 主线 2 | 已确认 |
| `win_multi_eyes` | `assets/gems/rough_stones/win_multi_eyes.png` | 原石（开窗） | 棱角黑乌砂三点开窗 | `38×34` | `hard{0,255}` | 与 `raw_angular_crest` 同轮廓黑乌砂，表面开 3 处绿色小探窗 | `windowed_black_crust` | `RAW_WINDOWED` | 鉴石、高风险解石（可出老坑绿或切垮） | 实图目检 + `04` 主线 4 | 已确认 |
| `cut_half_wedge_dark` | `assets/gems/rough_stones/cut_half_wedge_dark.png` | 切石料（半切） | 黑乌砂半切深锯缝渗绿 | `38×34` | `hard{0,255}` | 深黑山料正中垂直切出一道深锯缝，缝底微渗亮绿光 | `half_cut_dark_jade` | `HALF_CUT` | 切割过程过渡态（注：旧映射表误将其列为“原石”） | 实图目检 + `01_rough_stones_overview.png` | 已确认 |
| `cut_half_hinged_green` | `assets/gems/rough_stones/cut_half_hinged_green.png` | 切石料（半切） | 灰皮半掀 V 口见正阳绿 | `40×32` | `hard{0,255}` | 灰皮毛石中缝张开露明亮正阳绿截面 | `vivid_green_core` | `HALF_CUT` | 切石中段过渡态，衔接 `split_pair_imperial_green` | 实图目检 + `04` 主线 1 | 已确认 |
| `cut_half_icy_white` | `assets/gems/rough_stones/cut_half_icy_white.png` | 切石料（半切） | 水石半剖现冰白雾芯 | `40×32` | `hard{0,255}` | 苔皮水石中缝剖开露出纯白偏冰蓝半透石心 | `white_mist_jade` | `HALF_CUT` | 切石中段过渡态，衔接 `split_pair_light_spring` | 实图目检 + `04` 主线 3 | 已确认 |
| `cut_half_moss_broke` | `assets/gems/rough_stones/cut_half_moss_broke.png` | 切石料（瑕疵半切） | 半切垮掉干灰裂纹石心 | `40×32` | `hard{0,255}` | 暗黑灰石块中缝裂开露出干枯灰白色无绿石心，带横向裂痕 | `cracked_moss_rock` | `HALF_CUT`（偏向废料/次级拆解） | V3 `cracked_mixed` 展示态；仅用于废料清理或拆解分拣 | 实图目检 + V3 `cracked_mixed` Manifest + `04` 主线 4 | 已确认 |
| `split_pair_imperial_green` | `assets/gems/rough_stones/split_pair_imperial_green.png` | 切石料（全开双半） | 对半剖开帝王绿两半 | `48×32` | `hard{0,255}` | 两瓣对称灰皮半石并排平放，两切面均满露高饱和帝王绿 | `vivid_green_core` | `CUT_SHOWCASE_CRUSTED` | V3 `split_pair` 展示态；须分半+剥皮后进 B/C/A 路线 | 实图目检 + V3 `split_pair` Manifest + `04` 主线 1 | 已确认 |
| `split_pair_light_spring` | `assets/gems/rough_stones/split_pair_light_spring.png` | 切石料（全开双半） | 水石对半剖开晴水白雾两半 | `48×32` | `hard{0,255}` | 两瓣对称苔皮水石平放，切面呈冰白雾带浅晴水绿 | `white_mist_jade` | `CUT_SHOWCASE_CRUSTED` | 未接入 V3；适合作为水石对半切开态衔接 `proc_white_mist_jade` | 实图目检 + `04` 主线 3 | 已确认 |
| `split_pair_dud_gray` | `assets/gems/rough_stones/split_pair_dud_gray.png` | 切石料（废料双半） | 完全切垮对半干白废石 | `48×32` | `hard{0,255}` | 两瓣对称黑灰皮石切面全为死灰干石，零绿肉 | `plain_gray_rock` | `WASTE_SCRAP` | V3 `dud_plain` 展示态；仅入废料清扫/丢弃路线 | 实图目检 + V3 `dud_plain` Manifest + `04` 主线 4 | 已确认 |
| `split_face_showpiece` | `assets/gems/rough_stones/split_face_showpiece.png` | 切石料（展示明料） | 正面大面积帝王绿切面石 | `36×34` | `hard{0,255}` | 厚灰黑石皮环抱巨大圆形帝王绿明料切面，自带晶亮反光 | `imperial_jade` | `CUT_SHOWCASE_CRUSTED` | V3 `imperial_round` 展示态；加工前须剥皮取芯（不可直接作成品坯） | 实图目检 + V3 `imperial_round` Manifest | 已确认 |
| `split_holdable_half` | `assets/gems/rough_stones/split_holdable_half.png` | 切石料（手持半块） | Flork 托举用半块帝王绿切石 | `32×28` | `hard{0,255}` | 略小一号深皮绿心半块切石，轮廓圆润适合双手捧持 | `imperial_jade` / `vivid_green_core` | `CUT_SHOWCASE_CRUSTED` | 未接入 V3；适合手持传递/过磅/去皮前置态 | 实图目检 `01_rough_stones_overview.png` | 已确认 |
| `scrap_crust_chips` | `assets/gems/rough_stones/scrap_crust_chips.png` | 切石料（废料） | 风化废石皮敲落碎块 | `28×20` | `hard{0,255}` | 两块无色灰石皮碎块，无玉肉 | `waste_crust` | `WASTE_SCRAP` | 去皮/切石副产废料；`cleaning_stall` 清扫目标 | 实图目检 `01_rough_stones_overview.png` | 已确认 |
| `scrap_trim_slices` | `assets/gems/rough_stones/scrap_trim_slices.png` | 切石料（边角料） | 切石剩料盖子片 | `32×22` | `hard{0,255}` | 两块褐沙皮边盖，其中左侧小块带微绿玉边 | `byproduct_trim_cap` | `BYPRODUCT_USABLE`（低阶边角） | 切石/修形副产；可清理或极少量挑绿 | 实图目检 + `04` 主线 4 | 已确认 |
| `scrap_jade_splinters` | `assets/gems/rough_stones/scrap_jade_splinters.png` | 切石料（可回收绿碎料） | 高鲜度翡翠边角碎绿料 | `28×22` | `hard{0,255}` | 3 枚高饱和翠绿色不规则小碎玉块 | `jade_splinter_green` | `BYPRODUCT_USABLE` | C 类小件副产回收（凑料磨绿珠/小戒面） | 实图目检 `01_rough_stones_overview.png` | 已确认 |
| `scrap_table_debris` | `assets/gems/rough_stones/scrap_table_debris.png` | 切石料（混合废渣） | 桌台切石混合碎渣与粉屑 | `36×20` | `hard{0,255}` | 散落台面的灰石渣、褐皮屑与极微绿粒 | `waste_debris` | `WASTE_SCRAP` | 切石/雕刻后清洁动画 `cleaning_stall` 专用 | 实图目检 + `04` 主线 4 | 已确认 |

---

### 4.2 加工半成品与去皮玉料（`assets/gems/processed_stones/` · 11 件）

| asset_id | file_path | asset_type | display_name | dimensions | alpha | visual_description | material_type | material_state | usable_for | evidence | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `proc_cut_single_slab` | `assets/gems/processed_stones/proc_cut_single_slab.png` | 切石料/粗半成品 | 单面平切露绿明料板 | `34×30` | `hard{0,255}` | 底部仍包裹厚重褐灰石皮，顶面一刀切出平整亮绿斜坡明料 | `crusted_green_slab`（**非高冰无色**） | `CUT_SHOWCASE_CRUSTED` | 实际被 V3 `icy_slice` 展示使用（存在语义错位）；去底皮后可切条/牌坯 | 实图目检 + 像素统计（褐58/灰131/绿185）+ `04` 主线 2 | **待确认**（V3 语义错位） |
| `proc_cut_multifacet_block` | `assets/gems/processed_stones/proc_cut_multifacet_block.png` | 半成品 | 多面切除废皮几何方料 | `36×32` | `hard{0,255}` | 完整去皮的多面切角鲜绿玉块，三面几何光影棱角分明 | `crystal_multifacet` | `ROUGH_BLOCK_SKINNED` | V3 `multifacet_prism` 展示态；可精抛棱柱，或重定型切牌/蛋面 | 实图目检 + V3 `multifacet_prism` Manifest | 已确认 |
| `proc_polished_oval_preform` | `assets/gems/processed_stones/proc_polished_oval_preform.png` | 半成品 | 椭圆形抛光牌/蛋面坯料 | `28×32` | `hard{0,255}` | 饱满竖椭圆形翠绿光身抛光精坯，无皮壳无挂扣 | `vivid_green_preform` | `PREFORM_POLISHED` | B 类（无事牌/叶子精坯）、C 类（`prod_cabochon_imperial` 前置精坯） | 实图目检 `02_processed_stones_overview.png` | 已确认 |
| `proc_polished_cushion_bar` | `assets/gems/processed_stones/proc_polished_cushion_bar.png` | 半成品 | 抛光晴水长条枕料 | `38×24` | `hard{0,255}` | 水头通透的亮浅晴水绿长条扁枕精坯 | `light_spring_preform` | `PREFORM_POLISHED` | A 类（`prod_bangle_light_flat` 前置条坯）、B 类（玉牌/福豆/平安扣） | 实图目检 + `04` 主线 2 | 已确认 |
| `proc_showpiece_imperial_prism` | `assets/gems/processed_stones/proc_showpiece_imperial_prism.png` | 半成品/鉴赏明料 | 高光帝王绿六角棱柱展示料 | `32×34` | `hard{0,255}` | 竖立六角尖顶帝王绿精抛棱柱，高光锐利 | `imperial_jade` / `crystal_multifacet` | `PREFORM_POLISHED`（亦可作高端鉴赏明料成品） | 尚未接入任何 V3 路线；可作 `multifacet_prism` 或 `imperial_round` 的高端明料精抛产物 | 实图目检 `02_processed_stones_overview.png` | **待确认**（定位待定） |
| `proc_icy_clear_crystal` | `assets/gems/processed_stones/proc_icy_clear_crystal.png` | 半成品 | 高冰透纯净无瑕白冰切料 | `30×28` | `hard{0,255}` | 纯净冰蓝白半透明切块，零绿色杂质，冰感极强 | `icy_clear_jade` | `ROUGH_BLOCK_SKINNED` | A 类（`prod_bangle_icy_clear`）、B 类（`prod_pendant_waterdrop`）、C 类（冰白散珠）；**当前无 V3 产出入口** | 实图目检 + 像素统计（绿0/冰蓝183/白124） | **待确认**（无切石入口） |
| `proc_icy_blue_flower` | `assets/gems/processed_stones/proc_icy_blue_flower.png` | 半成品 | 高冰飘阳绿花切块 | `30×28` | `hard{0,255}` | 冰蓝白通透底色内部飘散数点翠绿花色 | `icy_floating_flower` | `ROUGH_BLOCK_SKINNED` | A 类（`prod_bangle_icy_clear`）、B 类（`prod_pendant_waterdrop`）；**视觉最匹配 V3 `icy_slice` 名称但未被 V3 绑定** | 实图目检 + 像素统计（绿22/冰蓝158/白104） | **待确认**（未绑定 V3） |
| `proc_vivid_emerald_ingot` | `assets/gems/processed_stones/proc_vivid_emerald_ingot.png` | 半成品 | 饱满鲜阳绿砖块坯 | `30×26` | `hard{0,255}` | 去皮满色正阳绿小方砖坯，质地均匀饱满 | `vivid_green_core` | `ROUGH_BLOCK_SKINNED` | B 类（无事牌/叶子）、C 类（蛋面/手串绿珠）；极佳的 `split_pair` / `imperial_round` 去皮坯料 | 实图目检 `02_processed_stones_overview.png` | 已确认 |
| `proc_pastel_spring_cube` | `assets/gems/processed_stones/proc_pastel_spring_cube.png` | 半成品 | 清爽浅豆绿/晴水小方块料 | `26×24` | `hard{0,255}` | 浅薄荷/晴水绿圆角小方料，**无任何紫色像素** | `pastel_spring_flower`（实图纯晴水绿） | `ROUGH_BLOCK_SKINNED` | V3 `spring_floating_flower` 展示态；适合 B 类（平安扣/福豆）、D 类（貔貅）；体积偏小 | 实图目检 + 像素统计（紫0/绿210） | **待确认**（“春彩”命名偏差） |
| `proc_deep_oldmine_block` | `assets/gems/processed_stones/proc_deep_oldmine_block.png` | 半成品 | 深邃老坑满绿厚方料 | `30×28` | `hard{0,255}` | 深沉油青墨翠绿厚实多角块，质感沉稳厚重 | `deep_oldmine_jade` | `ROUGH_BLOCK_SKINNED` | V3 `deep_oldmine` 展示态；A 类（`prod_bangle_deep_round`）、B 类（无事牌/叶子）、C 类（手串） | 实图目检 + V3 `deep_oldmine` Manifest | 已确认 |
| `proc_white_mist_jade` | `assets/gems/processed_stones/proc_white_mist_jade.png` | 半成品 | 外裹白雾棉感内化浓绿玉块 | `34×30` | `hard{0,255}` | 外缘乳白雾棉过渡至内部翠绿肉，双色分明且温润 | `white_mist_jade` | `ROUGH_BLOCK_SKINNED` | V3 `white_mist_jade` 展示态；D 类（`prod_carving_cabbage`、`prod_display_stand_disc`）、B 类（水滴/平安扣） | 实图目检 + V3 `white_mist_jade` Manifest + `04` 主线 3 | 已确认 |

---

### 4.3 最终成品珠宝与玉雕摆件（`assets/gems/finished_products/` · 16 件）

| asset_id | file_path | asset_type | display_name | dimensions | alpha | visual_description | material_type | material_state | usable_for | evidence | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `prod_bangle_deep_round` | `assets/gems/finished_products/prod_bangle_deep_round.png` | 成品（A·手镯） | 老坑浓绿经典圆条镯 | `34×24` | `hard{0,255}` | 浓郁深绿油润圆条翡翠手镯，表面带亮绿高光 | `deep_oldmine_jade` | `FINISHED_PRODUCT` | A 类手镯成品展示与售卖 | 实图目检 `03_finished_products_overview.png` | 已确认 |
| `prod_bangle_light_flat` | `assets/gems/finished_products/prod_bangle_light_flat.png` | 成品（A·手镯） | 宽边浅晴水扁条平安镯 | `34×24` | `hard{0,255}` | 清亮浅晴水/豆绿宽边扁条手镯，内平外弧 | `light_spring_preform` / `pastel_spring_flower` | `FINISHED_PRODUCT` | A 类手镯成品展示与售卖 | 实图目检 + `04` 主线 2 | 已确认 |
| `prod_bangle_icy_clear` | `assets/gems/finished_products/prod_bangle_icy_clear.png` | 成品（A·手镯） | 高冰透底飘翠花手镯 | `34×24` | `hard{0,255}` | 冰蓝白通透圆镯，下缘微带翠绿飘花点 | `icy_floating_flower` / `icy_clear_jade` | `FINISHED_PRODUCT` | A 类手镯成品（**上游 V3 入口待疏通**） | 实图目检 + 像素统计（冰172/白109/绿4）+ `04` 主线 3 | **待确认**（上游入口断链） |
| `prod_bangle_two_tone` | `assets/gems/finished_products/prod_bangle_two_tone.png` | 成品（A·手镯） | 绿+黄翡双色巧雕手镯 | `34×24` | `hard{0,255}` | 翠绿镯身右上段带醒目橙黄色黄翡巧色，**无紫色** | `two_tone_green_yellow`（**全仓缺原料**） | `FINISHED_PRODUCT` | A 类手镯成品（**缺乏对应黄加绿原料资产**） | 实图目检 + 像素统计（橙黄16/棕黄24/紫0） | **无法对应**（缺原料） |
| `prod_pendant_plaque` | `assets/gems/finished_products/prod_pendant_plaque.png` | 成品（B·吊坠玉牌） | 金扣红绳帝王绿无事牌 | `28×36` | `hard{0,255}` | 竖矩形正阳绿抛光无事牌，顶配红绳与金色扣环 | `imperial_jade` / `vivid_green_core` | `FINISHED_PRODUCT` | B 类玉牌成品（需外部配件：金扣红绳） | 实图目检 + `04` 主线 2 | 已确认 |
| `prod_pendant_safety_buckle` | `assets/gems/finished_products/prod_pendant_safety_buckle.png` | 成品（B·吊坠玉牌） | 红绳顶珠晴水平安扣 | `28×32` | `hard{0,255}` | 浅晴水绿圆环中孔平安扣，顶部穿红绳并配绿顶珠 | `pastel_spring_flower` / `light_spring_preform` | `FINISHED_PRODUCT` | B 类吊坠成品（亦为手镯掏芯“镯芯”理想成品） | 实图目检 `03_finished_products_overview.png` | 已确认 |
| `prod_pendant_waterdrop` | `assets/gems/finished_products/prod_pendant_waterdrop.png` | 成品（B·吊坠玉牌） | 冰透飘绿金扣水滴吊坠 | `24×34` | `hard{0,255}` | 浅冰白微带浅绿水滴形吊坠，顶配金扣挂针 | `icy_floating_flower` / `white_mist_jade` | `FINISHED_PRODUCT` | B 类吊坠成品（需金扣配件） | 实图目检 `03_finished_products_overview.png` | 已确认 |
| `prod_pendant_leaf` | `assets/gems/finished_products/prod_pendant_leaf.png` | 成品（B·吊坠玉牌） | 雕脉金枝玉叶吊坠 | `26×34` | `hard{0,255}` | 雕刻叶脉纹路的浓绿翡翠叶片吊坠，顶配金扣挂绳 | `vivid_green_core` / `deep_oldmine_jade` | `FINISHED_PRODUCT` | B 类雕花吊坠成品 | 实图目检 `03_finished_products_overview.png` | 已确认 |
| `prod_pendant_bean` | `assets/gems/finished_products/prod_pendant_bean.png` | 成品（B·吊坠玉牌） | 三颗饱满晴水四季福豆 | `24×34` | `hard{0,255}` | 三节饱满圆润的浅晴水绿福豆吊坠，顶配金扣 | `pastel_spring_flower` / `light_spring_preform` | `FINISHED_PRODUCT` | B 类雕花吊坠成品 | 实图目检 `03_finished_products_overview.png` | 已确认 |
| `prod_cabochon_imperial` | `assets/gems/finished_products/prod_cabochon_imperial.png` | 成品（C·蛋面珠串） | 高鼓饱满帝王绿椭圆大蛋面 | `26×24` | `hard{0,255}` | 椭圆高弧面满色帝王绿光身蛋面，玻璃光泽强烈 | `imperial_jade` / `vivid_green_core` | `FINISHED_PRODUCT`（亦可作戒指半成品） | C 类成品及 `prod_ring_inlaid` 的直接上游核心件 | 实图目检 + `04` 主线 1 | 已确认 |
| `prod_round_beads_set` | `assets/gems/finished_products/prod_round_beads_set.png` | 成品（C·蛋面珠串） | 多色精抛散圆珠套装 | `30×26` | `hard{0,255}` | 4 颗散珠：正绿、冰白、浅晴水与 **1 颗紫罗兰紫珠** | `mixed_jade_beads`（**含无来源紫料**） | `FINISHED_PRODUCT` | C 类散珠成品（**缺紫罗兰原石/半成品来源**） | 实图目检 + 像素统计（紫27 px） | **无法对应**（紫珠缺料） |
| `prod_bead_bracelet` | `assets/gems/finished_products/prod_bead_bracelet.png` | 成品（C·蛋面珠串） | 12 颗翠绿圆珠配金隔珠手串 | `34×34` | `hard{0,255}` | 12 颗统一翠绿圆珠串联成圈，顶部镶 1 颗金色隔珠 | `vivid_green_core` / `deep_oldmine_jade` | `FINISHED_PRODUCT` | C 类珠串成品（需统一绿色珠料 + 金隔珠配件） | 实图目检 `03_finished_products_overview.png` | 已确认 |
| `prod_ring_inlaid` | `assets/gems/finished_products/prod_ring_inlaid.png` | 成品（C·蛋面珠串） | 18K 金镶嵌高翠蛋面戒指 | `26×28` | `hard{0,255}` | 黄金色戒圈顶部镶嵌一颗浓翠绿椭圆蛋面 | `imperial_jade` + `gold_setting` | `FINISHED_PRODUCT` | C 类镶嵌成品（前置 `prod_cabochon_imperial`，缺独立戒托图） | 实图目检 `03_finished_products_overview.png` | 已确认 |
| `prod_carving_pixiu` | `assets/gems/finished_products/prod_carving_pixiu.png` | 成品（D·玉雕摆件） | 晴水翠雕瑞兽貔貅印钮摆件 | `34×30` | `hard{0,255}` | 浅晴水绿蹲姿貔貅伏于一体式深绿玉印座上 | `pastel_spring_flower` / `white_mist_jade` | `FINISHED_PRODUCT` | D 类玉雕小摆件（一体玉座，不依赖外部木座） | 实图目检 `03_finished_products_overview.png` | 已确认 |
| `prod_carving_cabbage` | `assets/gems/finished_products/prod_carving_cabbage.png` | 成品（D·玉雕摆件） | 冰白翠绿雕刻翡翠小白菜 | `30×34` | `hard{0,255}` | 下半部纯白冰玉菜帮、上半部翠绿菜叶巧雕摆件 | `white_mist_jade` | `FINISHED_PRODUCT` | D 类巧色玉雕摆件（高度契合 `proc_white_mist_jade`） | 实图目检 + 像素统计（绿171/冰112/白63） | 已确认 |
| `prod_display_stand_disc` | `assets/gems/finished_products/prod_display_stand_disc.png` | 成品（D·玉雕摆件） | 红木底座平安大玉璧展示件 | `38×38` | `hard{0,255}` | 居中透雕圆孔的白绿交融大玉璧立于红木托架底座上 | `white_mist_jade` + `mahogany_stand` | `FINISHED_PRODUCT` | D 类镇桌展示摆件（**底座一体绘制，无独立木座资产**） | 实图目检 + `04` 主线 3 | 已确认 |

---

### 4.4 加工工具、经营道具与场景台面（`assets/props/` 14 件 + `assets/scene/` 5 件 = 19 件）

| asset_id | file_path | asset_type | display_name | dimensions | alpha | visual_description | material_type | material_state | usable_for | evidence | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `prop_stone_cutter` | `assets/props/prop_stone_cutter.png` | 道具（设备） | 台式小型锯片切石机 | `38×34` | `semi(64px)` | 灰黑金属底座+红开关+银色锯片+绿护罩 | — | — | 切石、二次开切、切片取料 | 实图目检 `sheet_props.png` + V3 Base/Return | 已确认 |
| `prop_digital_scale` | `assets/props/prop_digital_scale.png` | 道具（量具） | 便携珠宝电子秤 | `32×22` | `semi(42px)` | 银灰机身+青蓝 LED 屏+白色称盘 | — | — | 分料/选料称重、高货估价 | 实图目检 `sheet_props.png` | 已确认 |
| `prop_jade_tray` | `assets/props/prop_jade_tray.png` | 道具（展示） | 红绒黑木玉石陈列托盘 | `48×28` | `hard{0,255}` | 红绒内衬深棕木框长方陈列盘 | — | — | 暂存半成品、A/B/C 类成品集中展示 | 实图目检 `sheet_props.png` | 已确认 |
| `prop_flashlight` | `assets/props/prop_flashlight.png` | 道具（鉴石） | 强光压灯手电 | `28×14` | `semi(31px)` | 黑色防滑筒身+红尾键+蓝白强光灯头 | — | — | 选料/鉴石（`stone_inspection`）、开窗判种水 | 实图目检 `sheet_props.png` | 已确认 |
| `prop_magnifier` | `assets/props/prop_magnifier.png` | 道具（鉴石） | 鉴宝放大镜 | `26×18` | `semi(39px)` | 木柄金边蓝白反光镜片放大镜 | — | — | 选料验裂、精雕/抛光质检 | 实图目检 `sheet_props.png` | 已确认 |
| `prop_marker_pen` | `assets/props/prop_marker_pen.png` | 道具（画线） | 记号笔（合盖整笔） | `24×24` | `hard{0,255}` | 深蓝灰笔杆合盖斜放 | — | — | 取料/吊坠/手镯画线准备态 | 实图目检 `sheet_props.png` | 已确认 |
| `prop_marker_body` | `assets/props/prop_marker_body.png` | 道具（画线） | 记号笔无帽笔身 | `24×24` | `hard{0,255}` | 拔帽露细笔尖的深蓝记号笔身 | — | — | **画线工序**核心手持道具（与 `cap` 配对） | 实图目检 `sheet_props.png` | 已确认 |
| `prop_marker_cap` | `assets/props/prop_marker_cap.png` | 道具（画线） | 独立记号笔帽 | `16×16` | `hard{0,255}` | 深蓝小笔帽，平放桌角 | — | — | 画线工序桌面配对小物 | 实图目检 `sheet_props.png` | 已确认 |
| `prop_spray_bottle` | `assets/props/prop_spray_bottle.png` | 道具（清洗/看料） | 喷水壶 | `24×24` | `hard{0,255}` | 白喷头+浅蓝水瓶身 | — | — | 选料喷水看湿料、**手镯/成品清洗工序** | 实图目检 `sheet_props.png` | 已确认 |
| `prop_work_glove` | `assets/props/prop_work_glove.png` | 道具（防护） | 防滑工作手套 | `28×28` | `hard{0,255}` | 蓝身白腕红边劳保手套 | — | — | 粗加工防护、`cleaning_stall` 清扫废渣 | 实图目检 `sheet_props.png` | 已确认 |
| `prop_hand_fan` | `assets/props/prop_hand_fan.png` | 道具（经营） | 摊主蒲扇 | `32×32` | `hard{0,255}` | 金黄编织圆扇面+棕木柄 | — | — | 摊位待客（`greet_customer`），非加工工具 | 实图目检 `sheet_props.png` | 已确认 |
| `prop_payment_sign` | `assets/props/prop_payment_sign.png` | 道具（经营） | 桌面收款码立牌 | `32×32` | `hard{0,255}` | 绿蓝顶条白底二维码桌面立牌 | — | — | 成品成交收款（`celebrate_sale`） | 实图目检 `sheet_props.png` | 已确认 |
| `prop_apron` | `assets/props/prop_apron.png` | 道具（服饰） | 深蓝工作围裙 | `48×48` | `hard{0,255}` | 深蓝灰带白边口袋工作围裙 | — | — | 加工模式角色服饰参考 | 实图目检 `sheet_props.png` | 已确认 |
| `prop_small_stool` | `assets/props/prop_small_stool.png` | 道具（场景） | 后景小木凳 | `34×36` | `semi(59px)` | 棕木圆面四腿小凳带地面投影点 | — | — | 摊位常驻右后背景 | 实图目检 `sheet_props.png` | 已确认 |
| `scene_table_wood` | `assets/scene/scene_table_wood.png` | 场景（底座） | 裸木长桌完整骨架 | `128×72` | `semi(104px)` | 橙棕色四腿长木桌 | — | — | 所有桌面加工工序固定场景底板 | 实图目检 `sheet_effects_scene.png` | 已确认 |
| `scene_table_cloth_gray` | `assets/scene/scene_table_cloth_gray.png` | 场景（桌布） | 灰色看货布切片 | `128×48` | `hard{0,255}` | 覆盖整桌宽度的波浪边灰桌布 | — | — | 鉴石/精磨/展示台面铺设 | 实图目检 `sheet_effects_scene.png` | 已确认 |
| `scene_table_cloth_runner` | `assets/scene/scene_table_cloth_runner.png` | 场景（桌布） | 中段灰色桌旗布 | `128×48` | `semi(114px)` | 仅覆盖中段保留两侧木框的灰桌旗（V3 现用版本） | — | — | 切石与加工主台面标准铺布 | 实图目检 + `build_stone_cutting_v3.py` | 已确认 |
| `scene_table_cloth_drape` | `assets/scene/scene_table_cloth_drape.png` | 场景（桌布） | 垂坠褶皱长桌布 | `128×72` | `semi(112px)` | 垂坠更深的全幅波浪边灰桌布 | — | — | 成品展卖/高级展示模式 | 实图目检 `sheet_effects_scene.png` | 已确认 |
| `scene_table_complete` | `assets/scene/scene_table_complete.png` | 场景（底座） | 预合成一体化带布长桌 | `128×72` | `semi(188px)` | 木桌+全幅垂布一体底图 | — | — | 快速背景复用 | 实图目检 `sheet_effects_scene.png` | 已确认 |

---

### 4.5 特效、对话气泡、摊位牌与品级标签（`assets/effects/` 4 + `assets/dialogue_bubbles/` 10 + `assets/signs/` 18 = 32 件）

| asset_id | file_path | asset_type | display_name | dimensions | alpha | visual_description | material_type | material_state | usable_for | evidence | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `fx_green_sparkle` | `assets/effects/fx_green_sparkle.png` | 特效 | 翠绿十字星芒 | `24×24` | `hard{0,255}` | 白心翠绿十字星光配 4 颗微粒 | — | — | 出绿、抛光增亮、成品展示高光 | 实图目检 `sheet_effects_scene.png` | 已确认 |
| `fx_stone_dust` | `assets/effects/fx_stone_dust.png` | 特效 | 石粉碎屑烟尘 | `32×24` | `hard{0,255}` | 灰白三团粉尘云点缀微黄星点 | — | — | 切石、掏芯、粗雕、打磨起尘、清扫 | 实图目检 `sheet_effects_scene.png` | 已确认 |
| `fx_sweat_drop` | `assets/effects/fx_sweat_drop.png` | 特效 | 紧张蓝汗滴 | `16×20` | `hard{0,255}` | 天蓝高光单颗汗滴 | — | — | 切出瑕疵料、精雕紧张、高难度掏芯 | 实图目检 `sheet_effects_scene.png` | 已确认 |
| `fx_dark_cloud` | `assets/effects/fx_dark_cloud.png` | 特效 | 头顶低气压乌云细雨 | `36×28` | `hard{0,255}` | 灰黑小云配 3 道蓝雨丝 | — | — | 切垮废石、加工失败失落反馈 | 实图目检 `sheet_effects_scene.png` | 已确认 |
| `bubble_waiting` | `assets/dialogue_bubbles/bubble_waiting.png` | 特效（气泡） | `WAITING...` 气泡 | `75×31` | `hard{0,255}` | 沙漏图标 + 黑字 `WAITING...` | — | — | 待机/等待玩家选配方 | 实图目检 `03_bubbles_preview_board.png` | 已确认 |
| `bubble_checking` | `assets/dialogue_bubbles/bubble_checking.png` | 特效（气泡） | `CHECKING...` 气泡 | `85×29` | `hard{0,255}` | 灰石图标 + 蓝字 `CHECKING...` | — | — | 鉴石、选料、质检、白雾展示 | 实图目检 `03_bubbles_preview_board.png` | 已确认 |
| `bubble_cutting` | `assets/dialogue_bubbles/bubble_cutting.png` | 特效（气泡） | `CUTTING!` 气泡 | `73×31` | `hard{0,255}` | 锯片图标 + 黑字 `CUTTING!` | — | — | 切石/切片/取料阶段 | 实图目检 `03_bubbles_preview_board.png` | 已确认 |
| `bubble_looks_good` | `assets/dialogue_bubbles/bubble_looks_good.png` | 特效（气泡） | `LOOKS GOOD` 气泡 | `87×31` | `hard{0,255}` | 绿星图标 + 绿字 `LOOKS GOOD` | — | — | 开窗良好、半成品定型验收 | 实图目检 `03_bubbles_preview_board.png` | 已确认 |
| `bubble_opened_green` | `assets/dialogue_bubbles/bubble_opened_green.png` | 特效（气泡） | `GREEN!!` 气泡 | `66×29` | `hard{0,255}` | 绿宝图标 + 绿框绿字 `GREEN!!` | — | — | 双半/老坑出绿反馈 | 实图目检 `03_bubbles_preview_board.png` | 已确认 |
| `bubble_nice_cut` | `assets/dialogue_bubbles/bubble_nice_cut.png` | 特效（气泡） | `NICE CUT!` 气泡 | `77×31` | `hard{0,255}` | 绿星图标 + 绿字 `NICE CUT!` | — | — | 切片满意、取料成功 | 实图目检 `03_bubbles_preview_board.png` | 已确认 |
| `bubble_wow` | `assets/dialogue_bubbles/bubble_wow.png` | 特效（气泡） | `WOW!!` 气泡 | `52×29` | `hard{0,255}` | 金星图标 + 金框橙字 `WOW!!` | — | — | 稀有出货、极品成品展示 | 实图目检 `03_bubbles_preview_board.png` | 已确认 |
| `bubble_sold` | `assets/dialogue_bubbles/bubble_sold.png` | 特效（气泡） | `SOLD!` 气泡 | `54×29` | `hard{0,255}` | 金星图标 + 红字 `SOLD!` | — | — | 成品售出庆祝 | 实图目检 `03_bubbles_preview_board.png` | 已确认 |
| `bubble_oops` | `assets/dialogue_bubbles/bubble_oops.png` | 特效（气泡） | `OOPS...` 气泡 | `63×29` | `hard{0,255}` | 裂石图标 + 红字 `OOPS...` | — | — | 瑕疵裂石反馈 | 实图目检 `03_bubbles_preview_board.png` | 已确认 |
| `bubble_no_luck` | `assets/dialogue_bubbles/bubble_no_luck.png` | 特效（气泡） | `NO LUCK...` 气泡 | `78×29` | `hard{0,255}` | 裂石图标 + 灰字 `NO LUCK...` | — | — | 切垮废石反馈 | 实图目检 `03_bubbles_preview_board.png` | 已确认 |
| `sign_browse_freely` | `assets/signs/sign_browse_freely.png` | 道具（标牌） | `BROWSE FREELY!` 立牌 | `84×56` | `hard{0,255}` | 绿宝石+木框落地立牌 | — | — | 摊位左侧常驻地标 | 实图目检 `02_signs_preview_board.png` | 已确认 |
| `sign_goal_imperial_green` | `assets/signs/sign_goal_imperial_green.png` | 道具（标牌） | `GOAL: IMPERIAL GREEN` 牌 | `114×54` | `hard{0,255}` | 皇冠+金框木立牌 | — | — | 切石与精品目标展示 | 实图目检 `02_signs_preview_board.png` | 已确认 |
| `sign_one_cut_rich_or_broke` | `assets/signs/sign_one_cut_rich_or_broke.png` | 道具（标牌） | `1 CUT: RICH OR BROKE!` 牌 | `112×54` | `hard{0,255}` | 裂石+翡翠+红框立牌 | — | — | 切石赌石主题招牌 | 实图目检 `02_signs_preview_board.png` | 已确认 |
| `sign_raw_stones` | `assets/signs/sign_raw_stones.png` | 道具（标牌） | `RAW STONES` 分区牌 | `84×48` | `hard{0,255}` | 灰原石图标+木框台牌 | — | — | 原石分区台牌 | 实图目检 `02_signs_preview_board.png` | 已确认 |
| `sign_fine_jade` | `assets/signs/sign_fine_jade.png` | 道具（标牌） | `FINE JADE` 分区牌 | `84×48` | `hard{0,255}` | 绿手镯图标+木框台牌 | — | — | 成品玉器展示区台牌 | 实图目检 `02_signs_preview_board.png` | 已确认 |
| `sign_open` | `assets/signs/sign_open.png` | 道具（标牌） | `OPEN!` 挂牌 | `68×36` | `hard{0,255}` | 绿底金边带吊绳挂牌 | — | — | 营业/迎客状态 | 实图目检 `02_signs_preview_board.png` | 已确认 |
| `sign_grade_imperial` | `assets/signs/sign_grade_imperial.png` | 道具（标牌） | `GRADE A+ IMPERIAL` 铭牌 | `88×42` | `hard{0,255}` | 深绿金边高端评级铭牌 | — | — | 顶级成品展示评级 | 实图目检 `02_signs_preview_board.png` | 已确认 |
| `sign_sold_out` | `assets/signs/sign_sold_out.png` | 道具（标牌） | `SOLD OUT` 警示牌 | `80×40` | `hard{0,255}` | 粉白底红框 `SOLD OUT` | — | — | 售罄状态 | 实图目检 `02_signs_preview_board.png` | 已确认 |
| `tag_price_100` | `assets/signs/labels/tag_price_100.png` | 辅助（标签） | `PRICE: 100` 价签 | `66×13` | `hard{0,255}` | 米黄木质价签 | — | — | 成品定价显示（低档） | 实图目检 `04_labels_and_ui_tags_board.png` | 已确认 |
| `tag_price_500` | `assets/signs/labels/tag_price_500.png` | 辅助（标签） | `PRICE: 500` 价签 | `68×13` | `hard{0,255}` | 米黄木质价签 | — | — | 成品定价显示（中档） | 实图目检 `04_labels_and_ui_tags_board.png` | 已确认 |
| `tag_price_999` | `assets/signs/labels/tag_price_999.png` | 辅助（标签） | `PRICE: 999!` 价签 | `71×13` | `hard{0,255}` | 金边红字高价木吊牌 | — | — | 极品成品定价显示 | 实图目检 `04_labels_and_ui_tags_board.png` | 已确认 |
| `tag_plus_100` | `assets/signs/labels/tag_plus_100.png` | 辅助（标签） | `+100` 收益角标 | `33×13` | `hard{0,255}` | 橙金底 `+100` 飘字 | — | — | 成交收益反馈 | 实图目检 `04_labels_and_ui_tags_board.png` | 已确认 |
| `tag_grade_a_plus` | `assets/signs/labels/tag_grade_a_plus.png` | 辅助（标签） | `GRADE A+` 品级标 | `57×13` | `hard{0,255}` | 深绿底白字品级签 | — | — | 优质成品评级 | 实图目检 `04_labels_and_ui_tags_board.png` | 已确认 |
| `tag_grade_s` | `assets/signs/labels/tag_grade_s.png` | 辅助（标签） | `GRADE S!!` 品级标 | `57×13` | `hard{0,255}` | 蓝金边黄字顶级品级签 | — | — | 稀有成品评级 | 实图目检 `04_labels_and_ui_tags_board.png` | 已确认 |
| `tag_grade_icy` | `assets/signs/labels/tag_grade_icy.png` | 辅助（标签） | `ICY JADE` 种水标 | `55×13` | `hard{0,255}` | 冰蓝白底深蓝字种水签 | — | — | 高冰/冰飘花料与成品标记 | 实图目检 `04_labels_and_ui_tags_board.png` | 已确认 |
| `tag_cat_raw` | `assets/signs/labels/tag_cat_raw.png` | 辅助（标签） | `RAW` 分类角标 | `29×13` | `hard{0,255}` | 深灰底白字原石角标 | — | — | 原石状态标记 | 实图目检 `04_labels_and_ui_tags_board.png` | 已确认 |
| `tag_status_new` | `assets/signs/labels/tag_status_new.png` | 辅助（标签） | `NEW!` 上新角标 | `32×13` | `hard{0,255}` | 翠绿底白字上新角标 | — | — | 新加工成品展示标记 | 实图目检 `04_labels_and_ui_tags_board.png` | 已确认 |
| `tag_status_sold` | `assets/signs/labels/tag_status_sold.png` | 辅助（标签） | `SOLD` 已售角标 | `34×13` | `hard{0,255}` | 红底白字已售角标 | — | — | 已售成品状态标记 | 实图目检 `04_labels_and_ui_tags_board.png` | 已确认 |

---

## 五、资产完整性审计发现（3.2 专项检查）

### 5.1 所有半成品是否有对应的原材料来源？

审计 `processed_stones/` 共 **11** 件半成品（`5 + 4 + 2 = 11`，无重叠）：
- **已有明确 V3 切石入口（5 件）**：`proc_cut_single_slab`（但与 `icy_slice` 名称错位）、`proc_cut_multifacet_block`（`multifacet_prism`）、`proc_white_mist_jade`（`white_mist_jade`）、`proc_pastel_spring_cube`（`spring_floating_flower`，但无紫色）、`proc_deep_oldmine_block`（`deep_oldmine`）。
- **可通过二级去皮/修形从 V3 结果衍生（4 件）**：
  - `proc_vivid_emerald_ingot`（可作为 `split_pair` / `imperial_round` 去皮取肉后的标准阳绿方砖坯）；
  - `proc_polished_oval_preform`（可作为 `imperial_round` / `split_pair` / `multifacet_prism` 修形半抛后的椭圆精坯）；
  - `proc_polished_cushion_bar`（可作为 `proc_cut_single_slab` 去底皮修形或 `spring_floating_flower` 加工后的晴水长条坯）；
  - `proc_showpiece_imperial_prism`（可作为 `multifacet_prism` 或 `imperial_round` 精抛后的观赏棱柱）。
- **当前完全缺少 V3 切石产出入口（2 件）**：
  - **`proc_icy_clear_crystal`**（高冰纯白冰切料）
  - **`proc_icy_blue_flower`**（高冰飘阳绿花切块）
  - 两者在仓库中已有高质量定稿 PNG，但 10 个 V3 切石结果中**无一产出或展示它们**（`icy_slice` 实际绑定的是带褐皮的绿面石板 `proc_cut_single_slab`）。

### 5.2 所有成品是否能找到合理的加工前置材料？

逐项核对 `finished_products/` 全量 **16** 件成品（`13 + 1 + 2 = 16`，分类互斥、无遗漏无重叠）：

- **前置玉石材料色系可衔接或可经二级去皮/装配推导（13 件）**：
  1. `prod_bangle_deep_round`（接 `proc_deep_oldmine_block`）
  2. `prod_bangle_light_flat`（接 `proc_polished_cushion_bar` / 白雾或去皮板料，体量与入口细节待定）
  3. `prod_pendant_plaque`（接 `split_pair` / `imperial_round` 去皮料或 `proc_deep_oldmine_block`）
  4. `prod_pendant_safety_buckle`（接 `proc_pastel_spring_cube` 或手镯掏芯副产）
  5. `prod_pendant_waterdrop`（若取 `proc_white_mist_jade` 路径可通；高冰路径受限于入口断链）
  6. `prod_pendant_leaf`（接 `split_pair` / `imperial_round` 去皮料或 `proc_deep_oldmine_block`）
  7. `prod_pendant_bean`（接 `proc_pastel_spring_cube` / `proc_polished_cushion_bar`）
  8. `prod_cabochon_imperial`（接 `imperial_round` / `split_pair` → `proc_polished_oval_preform`）
  9. `prod_bead_bracelet`（接同色系翠绿料 / 足量 `scrap_jade_splinters`；缺金隔珠与纯绿散珠中间图）
  10. `prod_ring_inlaid`（二级装配：前置 `prod_cabochon_imperial`；缺独立 18K 金戒托）
  11. `prod_carving_pixiu`（接 `proc_white_mist_jade` / `proc_polished_cushion_bar` / `proc_pastel_spring_cube`）
  12. `prod_carving_cabbage`（接 `proc_white_mist_jade` 白绿巧色）
  13. `prod_display_stand_disc`（接 `proc_white_mist_jade`；缺独立红木底座）
  > **重要区分**：上述 13 件仅代表“玉石色系与前置原料方向可衔接”，**不等于完整加工工艺链已验证**——其中绝大多数仍缺少中间加工坯料、专用工具道具或外部配件，工艺链可信度（`process_chain_confidence`）在 [`J1_RECIPE_MATRIX.md`](J1_RECIPE_MATRIX.md) 中单独严格评估。
- **上游 V3 切石入口断链（1 件）**：
  14. `prod_bangle_icy_clear`：静态库中虽存在视觉高度匹配的 `proc_icy_blue_flower` / `proc_icy_clear_crystal`，但这两件半成品目前没有任何 V3 切石产出途径。
- **完全缺少对应色系原材料（2 件，严禁强行凑数）**：
  15. **`prod_bangle_two_tone`**（绿+黄翡双色手镯）：全仓无任何黄翡/黄加绿原石或半成品。
  16. **`prod_round_beads_set`**（多色散珠，含 1 颗紫罗兰珠）：全仓无任何春彩/紫罗兰色原石或半成品。

### 5.3 重复、近似或用途不明资产检查

| 资产组合 | 实际对比结论 | 建议处理策略 |
|---|---|---|
| `split_face_showpiece` (`36×34`) vs `split_holdable_half` (`32×28`) | 两者均是带深色皮壳、正面大帝王绿切面的半块石，仅尺寸与构图（桌面直立 vs 手持微缩）不同 | 明确分工：`split_face_showpiece` 为 V3 展示态；`split_holdable_half` 用于手持搬运/送入去皮工序的过渡资产 |
| `proc_icy_clear_crystal` (`30×28`) vs `proc_icy_blue_flower` (`30×28`) | 像素轮廓完全一致（仅后者内部增加 22 px 阳绿飘花点） | 形成明确的“纯净高冰”与“高冰飘花”双级材质，非冗余重复 |
| `proc_cut_multifacet_block` vs `proc_showpiece_imperial_prism` | 前者为粗多面切块（切石产），后者为高光六角精抛柱（观赏态） | 确立为上下游关系（多面切块 → 棱面精抛 → 帝王绿六角棱柱明料） |
| `raw_small_pebble` (`24×20`) | 沙皮小卵石，未进入任何 `04_stone_state_progression.png` 链或 V3 流程 | 标记为“待纳入”（可用于低成本新手小毛石或小珠专用料） |
| `scene_table_cloth_gray` / `runner` / `drape` / `complete` | 4 种桌布组合形态 | 统一以 `scene_table_wood` + `scene_table_cloth_runner` 作为加工主线标准背景（与 V3 一致），避免切场跳变 |

### 5.4 尚未进入任何加工路线的现有资产清单（49 件玉石资产完整对账）

经逐一比对 `assets/gems/` 全部 **49** 件 PNG 与 `tools/build_stone_cutting_v3.py` 实际渲染引用，确认各分类**严格互斥、无任何重叠**，全量对账如下：

| 类别 | 数量 | 占比（/49） | 包含明细 |
|---|---:|---:|---|
| **已实际接入 V3 冻结帧的资产** | **11** | **22.4%** | `rough_stones/` 6 件（`raw_round_egg`、`split_face_showpiece`、`split_pair_imperial_green`、`win_big_imperial`、`split_pair_dud_gray`、`cut_half_moss_broke`）+ `processed_stones/` 5 件（`proc_cut_single_slab`、`proc_white_mist_jade`、`proc_pastel_spring_cube`、`proc_deep_oldmine_block`、`proc_cut_multifacet_block`） |
| **尚未接入 V3 主线的原石/切石料/半成品** | **22** | **44.9%** | 下方 6 组互斥清单：`4 + 3 + 3 + 2 + 4 + 6 = 22` 件（`rough_stones/` 16 件 + `processed_stones/` 6 件） |
| **尚未接入加工线的最终成品** | **16** | **32.7%** | `finished_products/` 全量 16 件（V3 仅覆盖切石前置，全部成品均需待 J2/J3 加工线接入） |
| **合计（`assets/gems/` 全量）** | **49** | **100.0%** | **`11 + 22 + 16 = 49`（零遗漏、零重叠）** |

其中，**尚未接入 V3 主线的 22 件原石/切石料/半成品**（占 `assets/gems/` 49 件的 **44.9%**）逐一明细如下：
- **未切原石（4 件）**：`raw_small_pebble`、`raw_medium_block`、`raw_flat_elongated`、`raw_angular_crest`（注：后 3 件仅在旧文档概念映射中出现，V3 `base` 实际统一渲染 `raw_round_egg`）
- **开窗原石（3 件）**：`win_small_peek`、`win_side_slab`、`win_multi_eyes`
- **半切过渡态（3 件）**：`cut_half_hinged_green`、`cut_half_icy_white`、`cut_half_wedge_dark`
- **切开明料（2 件）**：`split_pair_light_spring`、`split_holdable_half`
- **边角碎料（4 件）**：`scrap_crust_chips`、`scrap_trim_slices`、`scrap_jade_splinters`、`scrap_table_debris`
- **未接入 V3 的高价值半成品（6 件：2 件完全断链 + 4 件待作中间坯接入）**：`proc_icy_clear_crystal`、`proc_icy_blue_flower`、`proc_vivid_emerald_ingot`、`proc_polished_oval_preform`、`proc_polished_cushion_bar`、`proc_showpiece_imperial_prism`

> 复核等式：`4 + 3 + 3 + 2 + 4 + 6 = 22`；若把尚无运行时加工线的 `finished_products/` 16 件一并计入，当前全仓未进入运行态 V3 链路的玉石资产合计为 `22 + 16 = 38` 件（`77.6%`）。

### 5.5 加工系统缺失的关键素材缺口汇总（供 J2/J3 美术排期）

1. **缺失的原材料/色系（2 类）**：黄加绿/黄翡原石与半成品（支撑 `prod_bangle_two_tone`）；紫罗兰/春彩带紫半成品（支撑 `prod_round_beads_set` 紫珠及名副其实的春彩线）。
2. **缺失的中间加工坯料（4 大类）**：
   - A 类手镯：手镯片料（画圆线坯）、套筒掏芯后“手镯粗环 + 独立镯芯”、未抛光粗磨镯坯；
   - B 类吊坠/玉牌：画线切片、无事牌粗方坯、平安扣打孔前粗坯、叶子/福豆粗雕坯；
   - C 类蛋面/戒指/珠串：未抛光蛋面粗坯、单一绿色抛光散珠组（区别于混色含紫的 `prod_round_beads_set`）；
   - D 类玉雕摆件：貔貅粗雕坯、白菜粗雕坯、大玉璧粗坯。
3. **缺失的加工工具与耗材道具（2 类）**：
   - 专用加工工具：套筒掏芯钻/压镯具、雕刻刻刀/电动微雕笔、细孔钻针、抛光轮/绒布抛光垫、磨珠机/串珠针、金工镶嵌钳；
   - 独立装配件：红绳/挂绳、18K 金扣与顶珠、独立 18K 金戒托、金隔珠、独立红木摆件底座。
4. **缺失的加工语义气泡（建议用 `tools/pixel_font.py` 扩展）**：如 `POLISHING...`、`CARVING...`、`SHAPING...`、`FINISHED!` 等（当前 10 张气泡仅覆盖等待/鉴石/切石/售出）。
