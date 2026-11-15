# Flork 像素桌宠 · 动画正式素材调用手册（Asset Reference）

> **基线版本**：`FLORK_BASELINE_2026-11-12`  
> **适用范围**：[`Flork-Godot-Prototype/assets/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets) 全部正式资产（共 `127` 张独立素材 PNG + `57` 张既有动画帧/图集 PNG = `184` 张资产 PNG）  
> **视觉总览对照**：[`flork_character_lock_sheet.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/reference_sheets/flork_character_lock_sheet.png) · [`gems/` 展板](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/reference_sheets/gems) · [`text/` 展板](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/reference_sheets/text)

---

## 一、Flork 主体定稿参考姿（`assets/characters/`）

### 1.1 正式冻结母版（[`assets/characters/locked/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/characters/locked) · 7 张 · 唯一视觉标准）

均严格符合 `C-SVG 160×160`、`3 px` `#18181B` 硬描边、脚底锁定 `foot_y = 144`、`alpha ∈ {0, 255}`：

| 文件名 | 尺寸 | 核心姿态 / 表情特征 | 典型用途 | 可复用/组合建议 |
| --- | :---: | --- | --- | --- |
| `flork_locked_idle.png` | `160×160` | 3/4 站立标准姿，`5×5` 睁眼 + `3px` 平直嘴 | 待机基准母版、新动作首尾衔接参照 | 呼吸起伏 `breath_y` 微调即可切换全表情 |
| `flork_locked_smile.png` | `160×160` | 双眼 `happy_arc` 笑弧 + 微扬微笑嘴 | 招呼客人、看料满意、成交喜悦 | 仅改动五官层，躯干零偏移 |
| `flork_locked_blink_half.png` | `160×160` | `2px` 横向半闭眼睑 | 眨眼中间过渡帧（`1 帧`快闪） | 配合 `idle` 与 `blink_closed` 组合自然眨眼 |
| `flork_locked_blink_closed.png` | `160×160` | `2px` 向下微弯闭眼弧 | 眨眼闭合瞬间关键帧 | 建议时长 `75–125 ms` |
| `flork_locked_focus_lick.png` | `160×160` | 略前倾 `lean_top_x=1.2`，左闭眯眼+右睁盯视+左嘴角斜舔粉舌 | 鉴石细看、落刀前专注蓄力、擦拭抛光 | 舌体严格 `#FB7185`/`#E11D48`，留白颊缝 |
| `flork_locked_reach_arm.png` | `160×160` | 右臂前探 + 左臂后举维持平衡，三指张开 | 桌上取石、按开关、擦拭/递出引导 | 可按需调整手臂弯曲与前臂 Z 层 |
| `flork_locked_hold_gem.png` | `160×160` | 浅蹲 `crouch_y=2.5`、双臂环抱托举 | 举起展示翡翠、高价值玉料递送 | 可搭配 `split_holdable_half` 等任意中型玉件 |

### 1.2 历史 Phase G0 参考图（`assets/characters/` 根目录 · 6 张 · 只读兼容）

- 文件清单：`char_flork_idle_neutral.png`、`char_flork_idle_smile.png`、`char_flork_arms_down.png`、`char_flork_front_aux.png`、`char_flork_reach_arm.png`、`char_flork_with_apron.png`（全 `96×96 px`）。
- **使用纪律**：保留仅供审计历史 `stone_cutting` / `idle` 参考，**新建动作严禁以其细线造型作画风基准**。

---

## 二、原石、半成品与玉石制品（`assets/gems/` · Phase A1.5 共 49 件 + 旧兼容 13 件）

### 2.1 原石与切石状态链（[`assets/gems/rough_stones/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/gems/rough_stones) · 22 件 · 严格硬透明）

| 文件名 | 尺寸 | 所属分类 / 状态 | 物理描述与用途 | 可手持 | 可桌摆 | 同链匹配变体 |
| --- | :---: | --- | --- | :---: | :---: | --- |
| `raw_small_pebble.png` | `24×20` | 未切毛石 | 小号沙皮卵石 | 是 | 是 | — |
| `raw_medium_block.png` | `36×32` | 未切毛石 | 经典灰皮风化毛石块（裂纹皮壳） | 是 | 是 | `win_small_peek` → `win_big_imperial` |
| `raw_round_egg.png` | `36×32` | 未切毛石 | 水石圆卵苔皮毛石 | 是 | 是 | `cut_half_icy_white` → `split_pair_light_spring` |
| `raw_flat_elongated.png` | `44×26` | 未切毛石 | 扁长板料毛石（手镯/玉牌胚料） | 较宽（需双手） | 是 | `win_side_slab` → `proc_cut_single_slab` |
| `raw_angular_crest.png` | `38×34` | 未切毛石 | 棱角黑乌砂山料 | 是 | 是 | `win_multi_eyes` → `cut_half_moss_broke` |
| `win_small_peek.png` | `36×32` | 开窗原石 | 灰皮小口擦窗露翠 | 是 | 是 | 紧承 `raw_medium_block` |
| `win_big_imperial.png` | `36×32` | 开窗原石 | 灰皮腹部开大窗见帝王绿 | 是 | 是 | 紧承 `win_small_peek` |
| `win_side_slab.png` | `44×26` | 开窗原石 | 沙皮扁料侧面长开窗 | 较宽（需双手） | 是 | 紧承 `raw_flat_elongated` |
| `win_multi_eyes.png` | `38×34` | 开窗原石 | 黑乌砂三点开窗探绿 | 是 | 是 | 紧承 `raw_angular_crest` |
| `cut_half_wedge_dark.png` | `38×34` | 半切过程 | 锯口渗出微弱绿光（下刀中过渡） | 否（机台内） | 是 | 切石循环 `P4_CUTTING_LOOP` 兼容态 |
| `cut_half_hinged_green.png` | `40×32` | 半切过程 | 半掀 V 口见正阳绿 | 是 | 是 | 衔接 `split_pair_imperial_green` |
| `cut_half_icy_white.png` | `40×32` | 半切过程 | 水石半剖现冰白雾芯 | 是 | 是 | 衔接 `split_pair_light_spring` |
| `cut_half_moss_broke.png` | `40×32` | 半切过程 | 半切垮掉干灰石心（“切垮”剧本） | 是 | 是 | 衔接 `split_pair_dud_gray` |
| `split_pair_imperial_green.png` | `48×32` | 完全切开 | 对半剖开帝王绿两半对称摆放 | 否（双半平放） | 是 | 对应暴涨喜悦剧情 |
| `split_pair_light_spring.png` | `48×32` | 完全切开 | 对半剖开晴水白雾两半 | 否（双半平放） | 是 | 对应中涨清透剧情 |
| `split_pair_dud_gray.png` | `48×32` | 完全切开 | 完全切垮对半干白废石 | 否（双半平放） | 是 | 搭配 `fx_dark_cloud` / `bubble_no_luck` |
| `split_face_showpiece.png` | `36×34` | 完全切开 | 桌面正面直立/斜靠大绿切面 | 否 | 是 | 适合摊位展示特写 |
| `split_holdable_half.png` | `32×28` | 完全切开 | 专门适配 Flork 双手举持半块大绿石 | **是** | 是 | 配合 `flork_locked_hold_gem` |
| `scrap_crust_chips.png` | `28×20` | 边角碎料 | 敲落的废石皮碎块 | 否（零碎） | 是 | `cleaning_stall` 清扫目标 |
| `scrap_trim_slices.png` | `32×22` | 边角碎料 | 切下来的石盖子与边角料片 | 是 | 是 | 切后堆放桌角 |
| `scrap_jade_splinters.png` | `28×22` | 边角碎料 | 高鲜度绿小碎料（珠胚/散料） | 否（聚拢） | 是 | 适合装进 `prop_jade_tray` |
| `scrap_table_debris.png` | `36×20` | 边角碎料 | 台面混合石渣与切屑 | 否 | 是 | 切石后清洁动画专用 |

### 2.2 半成品与切抛玉料（[`assets/gems/processed_stones/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/gems/processed_stones) · 11 件 · 严格硬透明）

| 文件名 | 尺寸 | 用途与切工状态 | 可手持 | 可桌摆 | 配对状态链 |
| --- | :---: | --- | :---: | :---: | --- |
| `proc_cut_single_slab.png` | `34×30` | 单面大刀切平整明料（未细抛） | 是 | 是 | 切开板料初期态 |
| `proc_cut_multifacet_block.png` | `36×32` | 多面切除废皮的几何方料 | 是 | 是 | 取芯修方过渡 |
| `proc_polished_oval_preform.png` | `28×32` | 椭圆形抛光牌子/蛋面坯料 | **是** | 是 | `jade_polishing` 打磨目标 |
| `proc_polished_cushion_bar.png` | `38×24` | 抛光水头长条枕料 | 是 | 是 | 手镯/挂牌备料 |
| `proc_showpiece_imperial_prism.png` | `32×34` | 高光帝王绿六角棱柱展示明料 | **是** | 是 | 高价鉴赏用 |
| `proc_icy_clear_crystal.png` | `30×28` | 纯净玻璃/高冰透明玉料 | **是** | 是 | `stone_inspection` 打光极佳 |
| `proc_icy_blue_flower.png` | `30×28` | 高冰晴水飘蓝花切片 | **是** | 是 | 高特色料子 |
| `proc_vivid_emerald_ingot.png` | `30×26` | 饱满鲜阳绿块（小砖胚） | **是** | 是 | 可上电子秤称重 |
| `proc_pastel_spring_cube.png` | `26×24` | 春带彩/浅晴水小方块料 | **是** | 是 | 可放 `prop_jade_tray` |
| `proc_deep_oldmine_block.png` | `30×28` | 深邃老坑满绿厚方料 | **是** | 是 | 高质老坑代表 |
| `proc_white_mist_jade.png` | `34×30` | 带白雾棉絮过渡玉石切块 | 是 | 是 | 接续水石切片 |

### 2.3 成品珠宝与小型摆件（[`assets/gems/finished_products/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/gems/finished_products) · 16 件 · 严格硬透明）

| 子类 | 文件名 | 尺寸 | 成品样式描述 | 可手持 | 可桌摆 |
| --- | --- | :---: | --- | :---: | :---: |
| **手镯** | `prod_bangle_deep_round.png` | `34×24` | 老坑浓绿经典圆条镯 | 是 | 是（平放/入托盘） |
| | `prod_bangle_light_flat.png` | `34×24` | 浅晴水宽边扁条平安镯 | 是 | 是 |
| | `prod_bangle_icy_clear.png` | `34×24` | 冰透无色高冰手镯 | 是 | 是 |
| | `prod_bangle_two_tone.png` | `34×24` | 春带彩/绿白双色特色手镯 | 是 | 是 |
| **吊坠与玉牌** | `prod_pendant_plaque.png` | `28×36` | 抛光无事方牌吊坠 | 是 | 是 |
| | `prod_pendant_safety_buckle.png` | `28×32` | 翡翠平安扣吊坠（配挂绳） | 是 | 是 |
| | `prod_pendant_waterdrop.png` | `24×34` | 水滴形冰绿翡翠坠 | 是 | 是 |
| | `prod_pendant_leaf.png` | `26×34` | “金枝玉叶”雕叶吊坠 | 是 | 是 |
| | `prod_pendant_bean.png` | `24×34` | 四季福豆翡翠吊坠 | 是 | 是 |
| **戒面与珠串** | `prod_cabochon_imperial.png` | `26×24` | 饱满帝王绿椭圆大蛋面 | 是（双指夹持/放垫） | 是 |
| | `prod_round_beads_set.png` | `30×26` | 散装抛光翡翠圆珠组 | 否（散粒） | 是（入托盘） |
| | `prod_bead_bracelet.png` | `34×34` | 12 颗串联圆珠手串（顶部金隔珠） | 是 | 是 |
| | `prod_ring_inlaid.png` | `26×28` | K 金镶嵌翡翠戒面戒指 | 是（捏展示） | 是 |
| **玉雕摆件** | `prod_carving_pixiu.png` | `34×30` | 招财翡翠貔貅雕刻小件 | 是 | 是 |
| | `prod_carving_cabbage.png` | `30×34` | 翠玉百财（白菜）桌摆 | 是 | 是 |
| | `prod_display_stand_disc.png` | `38×38` | 红木托架立式大平安扣/玉璧摆件 | 否（底座稳摆） | **极佳（镇桌用）** |

### 2.4 历史旧版兼容玉石（`assets/gems/` 根目录 · 13 件 · 只读兼容）

- 清单：`gem_jade_bangle.png` (`28×18`)、`gem_jade_bead_bracelet.png` (`32×32`)、`gem_jade_floating_flower.png` (`18×14`)、`gem_jade_imperial_green.png` (`18×14`)、`gem_jade_light_green.png` (`24×24`)、`gem_jade_pebbles.png` (`28×24`)、`gem_jade_pendant.png` (`24×32`)、`gem_jade_purple.png` (`18×14`)、`gem_jade_white.png` (`18×14`)、`gem_jade_yellow.png` (`24×24`)、`gem_raw_stone_gray.png` (`26×20`)、`gem_raw_stone_marked.png` (`26×20`)、`gem_raw_stone_open_green.png` (`26×20`)。
- 新动作组请统一选用 `rough_stones/`、`processed_stones/` 与 `finished_products/` 中的精细资产。

---

## 三、经营道具、场景元素与视觉特效

### 3.1 摊位道具（[`assets/props/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/props) · 14 件）

| 文件名 | 尺寸 | 用途说明 | 可手持 | 可桌摆 / 地摆 | 搭配说明 |
| --- | :---: | --- | :---: | :---: | --- |
| `prop_stone_cutter.png` | `38×34` | 台式小型锯片切石机（红开关+银锯片） | 可搬运（需双手） | 是（桌面稳放） | `stone_cutting` 主工具 |
| `prop_digital_scale.png` | `32×22` | 带 LED 显示的便携珠宝电子秤 | 否（轻移可拿） | 是（桌面稳放） | 可在其称盘放中小型原石 |
| `prop_jade_tray.png` | `48×28` | 红绒/黑木玉石陈列托盘 | 可单/双手端盘 | 是（桌面展示） | 专放珠子、手镯、戒面 |
| `prop_flashlight.png` | `28×14` | 强光压灯手电（看水头种水） | **是** | 是（平斜置桌） | `stone_inspection` 核心道具 |
| `prop_magnifier.png` | `26×18` | 鉴宝放大镜 | **是** | 是 | `stone_inspection` 细看玉质 |
| `prop_marker_pen.png` | `24×24` | 画切线用记号笔（合盖整笔） | **是** | 是 | 与 `body`/`cap` 构成拔盖组合 |
| `prop_marker_body.png` | `24×24` | 记号笔无帽笔身（露笔尖） | **是** | 是 | 画线瞬间专用 |
| `prop_marker_cap.png` | `16×16` | 独立记号笔帽 | 否（太小） | 是（放桌角） | 与 `prop_marker_body` 配对 |
| `prop_spray_bottle.png` | `24×24` | 浇水看湿料用喷水壶 | **是** | 是 | 喷水提亮皮壳纹理 |
| `prop_hand_fan.png` | `32×32` | 摊主蒲扇（待机摇扇纳凉/招呼） | **是** | 是 | `greet_customer` / 待机变体可用 |
| `prop_work_glove.png` | `28×28` | 防滑工作手套 | 是（可戴/抓） | 是 | 切石准备/清理摊位 |
| `prop_payment_sign.png` | `32×32` | 桌面收款码立牌 | 否（摆件） | 是（桌面角落） | 搭配 `celebrate_sale` 交易完成 |
| `prop_apron.png` | `48×48` | 独立深蓝工作围裙配件 | 否（穿戴件） | 否（叠穿身体层） | 穿围裙切换参考 |
| `prop_small_stool.png` | `34×36` | 后景小木凳 | 可挪移 | 是（地面 `Y_ground`） | 常驻桌面右后方地面 |

### 3.2 场景底座（[`assets/scene/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/scene) · 5 件 · 均锚定 `(76, 44)` / `Y_ground=114`）

| 文件名 | 尺寸 | 场景层功能与使用差异 |
| --- | :---: | --- |
| `scene_table_wood.png` | `128×72` | 裸木长桌完整骨架，支撑前腿对齐 `Y=114`，台面有效区 `Y∈[62,76]` |
| `scene_table_cloth_gray.png` | `128×48` | 独立铺设灰色看货布切片 |
| `scene_table_cloth_runner.png` | `128×48` | 覆盖中段桌面同时保留两侧木框边缘（当前切石采用版本） |
| `scene_table_cloth_drape.png` | `128×72` | 桌布前缘垂坠褶皱层，更强烈遮挡身后的 Flork 下半身 |
| `scene_table_complete.png` | `128×72` | 桌体与桌布预先合成的一体化背景层 |

### 3.3 视觉特效（[`assets/effects/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/effects) · 4 件 · 全部严格硬透明）

| 文件名 | 尺寸 | 特效语义与绘制层级建议 |
| --- | :---: | --- |
| `fx_green_sparkle.png` | `24×24` | 翠绿星芒与闪光微粒；叠于高货出绿、手电强反光、成品展示周围（`Layer 9`） |
| `fx_stone_dust.png` | `32×24` | 石粉碎屑飞溅烟尘；贴合切割点或扫灰起尘位置（`Layer 9`） |
| `fx_sweat_drop.png` | `16×20` | 紧张汗滴；贴近角色太阳穴或额角（切大料/犹豫鉴石时使用） |
| `fx_dark_cloud.png` | `36×28` | 低气压头顶乌云细雨；贴于角色头顶正上方表达切垮或失落反馈 |

---

## 四、统一字体重制文字类资产（Phase A1.5 全量硬透明）

### 4.1 摊位主木牌与导览立牌（[`assets/signs/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/signs) · 8 件）

| 文件名 | 尺寸 | 完整显示文案 | 适用场景 / 摆放位置 |
| --- | :---: | --- | --- |
| `sign_browse_freely.png` | `84×56` | `BROWSE / FREELY!` | 常驻招揽立牌，放左侧地面与桌腿同基线 |
| `sign_goal_imperial_green.png` | `114×54` | `GOAL: / IMPERIAL GREEN`（配皇冠图标） | 桌面后角或高货展示招牌 |
| `sign_one_cut_rich_or_broke.png` | `112×54` | `1 CUT: / RICH OR BROKE!`（双色+裂石/绿翠图标） | 切石摊核心气氛主招牌 |
| `sign_raw_stones.png` | `84×48` | `RAW STONES` | 毛石分区台牌 |
| `sign_fine_jade.png` | `84×48` | `FINE JADE` | 成品精致玉器区台牌 |
| `sign_open.png` | `68×36` | `OPEN!`（金边绿底挂牌） | `greet_customer` 或开摊挂牌 |
| `sign_grade_imperial.png` | `88×42` | `GRADE A+ / IMPERIAL` | 高货鉴定评级展示牌 |
| `sign_sold_out.png` | `80×40` | `SOLD OUT` | 售罄收摊状态牌 |

### 4.2 价格、品级与状态标签（[`assets/signs/labels/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/signs/labels) · 10 件）

| 分类 | 文件名 | 尺寸 | 文案 / 语义 |
| --- | --- | :---: | --- |
| 价格标签 | `tag_price_100.png` / `tag_price_500.png` / `tag_price_999.png` | `66×13` / `68×13` / `71×13` | `PRICE 100` / `500` / `999` 分档定价贴牌 |
| 增量角标 | `tag_plus_100.png` | `33×13` | `+100` 成交/收益浮动提示 |
| 品级标签 | `tag_grade_a_plus.png` / `tag_grade_s.png` / `tag_grade_icy.png` | `57×13` / `57×13` / `55×13` | 翡翠品级角标（`A+` / `S` / `ICY`） |
| 货品/状态 | `tag_cat_raw.png` / `tag_status_new.png` / `tag_status_sold.png` | `29×13` / `32×13` / `34×13` | `RAW` 原石分类 / `NEW` 上新 / `SOLD` 已售角标 |

### 4.3 角色对话气泡（[`assets/dialogue_bubbles/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/dialogue_bubbles) · 10 件）

| 文件名 | 尺寸 | 完整显示文案 | 情绪触发时机 |
| --- | :---: | --- | --- |
| `bubble_waiting.png` | `75×31` | 沙漏 + `WAITING...` | 闲置待客中 |
| `bubble_checking.png` | `85×29` | 放大/观察 + `CHECKING...` | `stone_inspection` 鉴石观察过程 |
| `bubble_cutting.png` | `73×31` | 锯片 + `CUTTING!` | `stone_cutting` 切割高压阶段 |
| `bubble_looks_good.png` | `87×31` | 绿星 + `LOOKS GOOD` | 开窗发现不错表现 |
| `bubble_opened_green.png` | `66×29` | 翡翠 + `GREEN!!` | 切石瞬间出绿欢呼 |
| `bubble_nice_cut.png` | `77×31` | `NICE CUT!` | 满意评价切口成色 |
| `bubble_wow.png` | `52×29` | `WOW!!` | 爆货惊喜惊呼 |
| `bubble_sold.png` | `54×29` | `SOLD!` | 成交喜报 |
| `bubble_oops.png` | `63×29` | 裂石 + `OOPS...` | 意外切歪/切垮震惊 |
| `bubble_no_luck.png` | `78×29` | `NO LUCK...` | 切出全白废石失落反应 |

### 4.4 统一像素位图字库文件（[`assets/fonts/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/fonts)）

- [`PIXEL_FONT_ATLAS.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/fonts/PIXEL_FONT_ATLAS.png)（`1480×1080`）：45 个字符的双字号对照全图集与易混字符比对模板。
- [`PIXEL_FONT_GUIDE.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/fonts/PIXEL_FONT_GUIDE.md)：`FONT_A (display_6x8)` 与 `FONT_B (ui_5x7)` 像素度量、基线及 API 调用规范。
- 渲染库脚本：[`tools/pixel_font.py`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/tools/pixel_font.py)。
