# Phase J2-A 首批静态资产设计

本轮交付 10 件可用于后续动作合成的透明 RGBA PNG。生成器位于 `tools/jade_crafting/generate_j2a_assets.py`，只使用整数坐标绘制新像素，正式素材不依赖字体、隐藏文件或绝对路径。

本轮只建立静态视觉样张，不修改 V3、结果权重、Manifest、控制器、角色母版或既有 `assets/gems/`、`assets/props/` 文件，也不实现 J3 状态机。

## 资产清单

| 编号 | asset ID | 路径 | 原生尺寸 | 现有来源与目标 | 设计演变与动作用途 |
|---:|---|---|---:|---|---|
| 01 | `proc_imperial_decrust_half` | `assets/crafting/materials/proc_imperial_decrust_half.png` | 34×32 | `split_face_showpiece` → `proc_vivid_emerald_ingot` | 左下保留灰黑外皮，中心扩大阳绿玉肉，作为去皮取芯与废皮副产的接触态。可进入 `craft_decrust_trim` 的后续动作合成。 |
| 02 | `proc_cabochon_rough` | `assets/crafting/materials/proc_cabochon_rough.png` | 32×28 | `proc_vivid_emerald_ingot` → `proc_polished_oval_preform` → `prod_cabochon_imperial` | 轮廓已收为椭圆但边缘仍有锯切折角和暗面，表面高光少于成品，作为未完成蛋面粗坯。可进入 `craft_shape_round`、`jade_polishing`。 |
| 03 | `proc_bangle_slab_deep` | `assets/crafting/materials/proc_bangle_slab_deep.png` | 42×26 | `proc_deep_oldmine_block` → `prod_bangle_deep_round` | 深老坑同色系厚片，拥有足够横向体量和明显切片顶面，仍是实心片料，作为画线与掏芯前置。可进入 `stage_slice_slab`、`stage_mark_outline`。 |
| 04 | `proc_bangle_ring_rough_deep` | `assets/crafting/materials/proc_bangle_ring_rough_deep.png` | 38×28 | `proc_bangle_slab_deep` → `prod_bangle_deep_round` | 已形成连续圆环但保留厚重暗面、粗切边和不均匀外圈。中心孔约 18×10 像素，和镯芯样张保持同一尺度关系。可进入 `stage_shape_rim`、粗磨抛光。 |
| 05 | `byprod_bangle_core_deep` | `assets/crafting/materials/byprod_bangle_core_deep.png` | 18×12 | `proc_bangle_slab_deep` 取芯副产 | 与粗环同用深老坑调色板，核心外轮廓约 16×8 像素，留出透明边后可放入粗环中心孔，表达物料守恒。当前只作为副产静帧，可后续承接平安扣路线研究。 |
| 06 | `prop_polishing_wheel` | `assets/crafting/tools/prop_polishing_wheel.png` | 42×28 | 新工具，服务 `proc_cabochon_rough`、`proc_bangle_ring_rough_deep` | 小型台式轮、低矮底座、青绿色轮面和金属轴，桌面占地接近现有切石机，适合 Flork 侧身操作。 |
| 07 | `prop_polishing_pad` | `assets/crafting/tools/prop_polishing_pad.png` | 26×20 | 新工具，服务椭圆精坯与成品复抛 | 独立软垫/抛光布，扁平且有折叠边与浅色接触面，尺寸可由单手托取，不复用现有喷壶、手电或手套语义。 |
| 08 | `prop_decrust_tool` | `assets/crafting/tools/prop_decrust_tool.png` | 28×20 | 原正式稿保留；返修候选为 `prop_decrust_tool_vA` / `prop_decrust_tool_vB` | 原稿保持不变。vA/vB 改为清晰的手持式修料磨头笔，分别使用圆柱磨头和圆头磨头，供研究者选择后再决定正式替换。 |
| 09 | `proc_two_tone_green_yellow` | `assets/crafting/materials/proc_two_tone_green_yellow.png` | 34×28 | 新视觉试样 → `prod_bangle_two_tone` | 黄翡色从右上边缘沿内部结构侵入，经过橄榄绿、黄绿色和蜜黄三层阶梯过渡，和整块玉料共享高光与暗面，不再呈现独立贴片。只做静态样张，不接 V3、不改变结果权重。 |
| 10 | `proc_violet_jade_block` | `assets/crafting/materials/proc_violet_jade_block.png` | 32×28 | 新视觉试样 → `prod_round_beads_set` 的紫色珠 | 使用现有紫罗兰珠的深紫、紫和浅紫层次绘制明确紫色玉肉，补足未来混色珠子潜在料源。只做静态样张，不宣称配方链已完成。 |

## 整数锚点

坐标原点均为各 PNG 左上角。以下锚点是后续动作合成的建议接触点，均落在已绘制轮廓内或紧邻桌面接触边，不代表本轮已经接入动画：

| asset ID | 建议锚点 `(x, y)` | 用途 |
|---|---:|---|
| `proc_imperial_decrust_half` | `(17, 29)` | 桌面放置 / 双手托底 |
| `proc_cabochon_rough` | `(16, 24)` | 抛光垫中心 |
| `proc_bangle_slab_deep` | `(21, 22)` | 片料桌面接触边 |
| `proc_bangle_ring_rough_deep` | `(19, 23)` | 粗环桌面接触边 |
| `byprod_bangle_core_deep` | `(9, 9)` | 镯芯中心孔对齐 |
| `prop_polishing_wheel` | `(21, 25)` | 设备底座落桌 |
| `prop_polishing_pad` | `(13, 17)` | 单手抓取中心 |
| `prop_decrust_tool` | `(8, 13)` | Flork 手掌握持处 |
| `prop_decrust_tool_vA` | `(10, 14)` | Flork 手掌握持处 |
| `prop_decrust_tool_vB` | `(9, 14)` | Flork 手掌握持处 |
| `proc_two_tone_green_yellow` | `(17, 23)` | 桌面放置 |
| `proc_violet_jade_block` | `(16, 22)` | 桌面放置 / 托盘中心 |

## 定向返修记录

### 双色玉料

旧稿的黄区是封闭的橙黄色块，边缘与绿色主体过于直接。当前稿把黄区改成从右上外缘进入的折线色带，依次经过深橄榄、橄榄黄绿、黄绿色、蜜黄和橙黄。黄区总带宽控制在主体约四分之一，顶部保留共享的浅色高光，底部继续使用绿色深阴影。对比图见 `docs/jade_crafting/previews/J2A_two_tone_revision_compare.png`。

### 去皮修料笔

原 `prop_decrust_tool.png` 保留在原路径且未被 vA/vB 覆盖。新增 `prop_decrust_tool_vA.png`（34×20，稳妥笔状、圆柱磨头）和 `prop_decrust_tool_vB.png`（32×20，收窄握柄、圆头磨头），均采用 32–34 像素级的单手工具轮廓。对比图见 `docs/jade_crafting/previews/J2A_decrust_tool_options.png`。研究者选定其一后，才考虑将候选稿纳入正式命名。

## 强制物理状态链

### 帝王绿蛋面链

`split_face_showpiece (36×34)` → `proc_imperial_decrust_half (34×32)` → `proc_vivid_emerald_ingot (30×26)` → `proc_cabochon_rough (32×28)` → `proc_polished_oval_preform (28×32)` → `prod_cabochon_imperial (26×24)`

去皮态的外皮面积减少，净玉肉从不规则大面逐步收紧为椭圆。粗蛋面保留折角和暗面，精坯与成品才出现连续的圆润高弧面。中间态仍需研究者确认是否采用 `proc_vivid_emerald_ingot` 作为所有帝王绿来源，还是保留来自不同 V3 结果的分支差异。

### 深老坑手镯链

`proc_deep_oldmine_block (30×28)` → `proc_bangle_slab_deep (42×26)` → `proc_bangle_ring_rough_deep (38×28)` + `byprod_bangle_core_deep (18×12)` → `prod_bangle_deep_round (34×24)`

片料比原块横向展开，粗环出现真实中心孔并保留较厚粗切边。镯芯与中心孔使用同一深老坑色系，尺寸关系允许后续在动作帧中进行“取芯脱离”演出。成品仍有更均匀的圆条和亮面，视觉上可区分粗磨与精抛。

## 可直接进入动作制作的素材

- `proc_imperial_decrust_half`、`prop_decrust_tool` 可组成去皮修料的静态接触对。
- `proc_cabochon_rough`、`prop_polishing_wheel`、`prop_polishing_pad` 可组成蛋面粗磨的静态接触对。
- `proc_bangle_slab_deep`、`proc_bangle_ring_rough_deep`、`byprod_bangle_core_deep` 可组成手镯取芯的画面素材，但完整掏芯动作仍属于后续批次。
- `proc_two_tone_green_yellow` 与 `proc_violet_jade_block` 可用于静态展示和研究者色彩审阅，暂不进入 V3 或运行时配方。

## 需要研究者确认的事项

- `proc_imperial_decrust_half` 与 `proc_vivid_emerald_ingot` 的体积连续性是否足以代表所有帝王绿带皮结果，还是需要按 `imperial_round`、`split_pair` 分开建链。
- 粗环中心孔与镯芯的当前比例是否满足研究者对“同一块片料取芯”的视觉判断。
- `proc_two_tone_green_yellow` 的黄翡色带位置与 `prod_bangle_two_tone` 是否需要更强的右上弧段对应。
- `proc_violet_jade_block` 是否作为未来混色散珠的合法料源，以及是否需要单独的紫色粗珠中间态。

## 重复执行

在仓库根目录运行：

```powershell
python tools/jade_crafting/generate_j2a_assets.py
```

该命令会重建 10 件正式 PNG、2 件去皮笔候选 PNG 和 6 张验收预览，不会调用或覆盖既有生成器。原 `prop_decrust_tool.png` 的绘制函数仍保留，候选稿使用独立函数和文件名。
