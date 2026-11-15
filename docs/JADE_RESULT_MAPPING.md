# Stone Cutting V3 — 10 大展示结果分支资产映射说明文档

> **总览图**：[`docs/screenshots/v3/JADE_RESULT_ASSET_CATALOG.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/v3/JADE_RESULT_ASSET_CATALOG.png)

## 一、10 大展示分支规范定义表

| # | 分支 ID (`result_id`) | 中文名称 | 品级 (`tier`) | 切口类型 (`cut_type`) | 材质代码 (`material_type`) | 默认权重 | 对应原石 | 展示成品 | 专属气泡 | 专属表情 |
|---|---|---|---|---|---|---:|---|---|---|---|
| 1 | `imperial_round` | **帝王绿精品明料** | `rare` | `single_round_face` | `imperial_jade` | 10.0 | `raw_round_egg.png` | `split_face_showpiece.png` | `bubble_wow.png` | `happy` |
| 2 | `icy_slice` | **高冰飘花薄切片** | `great` | `thin_translucent_slice` | `icy_floating_flower` | 14.0 | `raw_flat_elongated.png` | `proc_cut_single_slab.png` | `bubble_nice_cut.png` | `smug` |
| 3 | `split_pair` | **对半满绿双切块** | `great` | `dual_split_pair` | `vivid_green_core` | 14.0 | `raw_medium_block.png` | `split_pair_imperial_green.png` | `bubble_opened_green.png` | `laughing` |
| 4 | `windowed_good` | **开窗见绿俏色石** | `good` | `bevel_window_cut` | `windowed_green` | 16.0 | `raw_angular_crest.png` | `win_big_imperial.png` | `bubble_looks_good.png` | `talking` |
| 5 | `dud_plain` | **白灰普通废石料** | `common` | `dry_split_dud` | `plain_gray_rock` | 12.0 | `raw_angular_crest.png` | `split_pair_dud_gray.png` | `bubble_no_luck.png` | `disappointed` |
| 6 | `white_mist_jade` | **白雾半透温润玉** | `good` | `soft_cushion_cut` | `white_mist_jade` | 12.0 | `raw_round_egg.png` | `proc_white_mist_jade.png` | `bubble_checking.png` | `neutral_closed` |
| 7 | `spring_floating_flower` | **春彩飘花方料** | `great` | `cubic_block_cut` | `pastel_spring_flower` | 10.0 | `raw_flat_elongated.png` | `proc_pastel_spring_cube.png` | `bubble_wow.png` | `happy` |
| 8 | `deep_oldmine` | **深色老坑浓绿料** | `rare` | `solid_ingot_block` | `deep_oldmine_jade` | 8.0 | `cut_half_wedge_dark.png` | `proc_deep_oldmine_block.png` | `bubble_opened_green.png` | `smug` |
| 9 | `multifacet_prism` | **多面几何棱晶料** | `rare` | `multifacet_gem_cut` | `crystal_multifacet` | 8.0 | `raw_medium_block.png` | `proc_cut_multifacet_block.png` | `bubble_wow.png` | `shocked` |
| 10 | `cracked_mixed` | **裂纹杂色瑕疵料** | `common` | `moss_broke_split` | `cracked_moss_rock` | 16.0 | `cut_half_wedge_dark.png` | `cut_half_moss_broke.png` | `bubble_oops.png` | `worried` |

## 二、视觉差异化保障机制

1. **绝非改色凑数**：每一种结果均对应专门制作的几何网格与切口形态，如单切面、高冰透薄切片、双对半双块、开窗厚皮、干裂废石、圆润白雾、春彩方块、老坑油性厚块、多面折射棱晶与裂纹杂色残料。
2. **形态演变连续**：原石外形与切开后的石头具备严格的几何关联，如圆润原石切出圆润明料/白雾，扁平原石切出薄片/春彩，厚块原石对半剖开为双切块等。
3. **概率与资产解耦**：以上权重仅为 Godot 默认建议值（Suggested Weight），由 Godot 控制器统一进行动态随机抽样，素材图与 manifest 不写死任何抽样概率。

## 三、目录与命名规范

V3 的 10 个独立展示动画目录一律命名为：
- `assets/animations/stone_cutting_v3_showcase_<result_id>/`
每个分支包含 12 帧独立绘制的序列帧 (`F001.png` ~ `F012.png`)、`manifest.json` 与 `preview.gif`，结尾完全收敛至统一归位姿势，平滑衔接 `stone_cutting_v3_return`。