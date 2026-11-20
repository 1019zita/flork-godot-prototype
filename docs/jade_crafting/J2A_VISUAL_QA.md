# Phase J2-A 静态资产视觉 QA

## 检查范围

本轮检查更新后的 `proc_two_tone_green_yellow.png`、保留的 `prop_decrust_tool.png`、新增的 `prop_decrust_tool_vA.png` 和 `prop_decrust_tool_vB.png`，以及 6 张 `docs/jade_crafting/previews/` 验收图。正式 PNG 由 `tools/jade_crafting/generate_j2a_assets.py` 生成，预览图使用最近邻放大，不回写正式素材。

## 自动检查结果

| 检查项 | 结果 | 证据 / 命令 |
|---|---|---|
| 10 件正式 PNG 文件存在 | PASS | 10/10 文件存在于独立 `assets/crafting/` 命名空间 |
| 2 件去皮笔候选文件存在 | PASS | `prop_decrust_tool_vA.png`、`prop_decrust_tool_vB.png` 均独立存在，未覆盖正式稿 |
| PNG 解码 | PASS | Pillow 逐文件 `Image.open(...).convert("RGBA")` 成功 |
| 原生尺寸 | PASS | `34×32`、`32×28`、`42×26`、`38×28`、`18×12`、`42×28`、`26×20`、`28×20`、`34×28`、`32×28` 与设计表一致 |
| 硬 Alpha | PASS | 10/10 的 Alpha 集合均为 `{0, 255}` |
| 透明安全边界 | PASS | 10/10 四边无不透明像素，避免裁边与透明黑晕 |
| 预览图解码 | PASS | 原有 4 张预览加 `J2A_two_tone_revision_compare.png` `1120×440`、`J2A_decrust_tool_options.png` `1240×520` |
| 文件名与路径冲突 | PASS | 10 个建议文件名在生成前逐项搜索均不存在，新增路径仅在 `assets/crafting/` |
| 字节级重复 | PASS | 新 PNG SHA-256 与仓库其余 PNG 集合无交集 |
| 原正式去皮笔保护 | PASS | `prop_decrust_tool.png` SHA-256 仍为 `36CA260C881F29B0E938B4176C75B7AF5E18565B1F2CE844DD0B2DCDB94E0D58` |

## 人工视觉检查

- `J2A_MATERIAL_PROGRESSION.png` 已检查两条链。蛋面链能看到外皮减少、玉肉扩大、粗坯折角保留和成品高弧面差别。手镯链能看到深老坑片料、粗环中心孔、同色镯芯和成品圆条之间的几何递进。
- `J2A_TOOL_SHEET.png` 已检查工具与锁定 Flork、桌面条带的比例。抛光轮为桌面设备，抛光垫和去皮工具为可单手拿取的小件。
- `J2A_NEW_MATERIAL_COLORS.png` 已检查黄加绿样张与 `prod_bangle_two_tone` 的右上黄翡色带对应关系，以及紫罗兰样张与 `prod_round_beads_set` 紫珠的色系对应关系。
- `J2A_ALL_NEW_ASSETS.png` 已检查编号、文件名、原生尺寸文字和边框。10 件均完整落在卡片内，没有裁切。
- `J2A_two_tone_revision_compare.png` 已检查旧稿、新稿和现有成品。新稿的黄翡从右上边缘进入主体，橄榄绿、黄绿色和蜜黄形成连续阶梯，黄区与主体共享高光和底部阴影。
- `J2A_decrust_tool_options.png` 已检查 vA、vB 与现有切石机、抛光轮的可读性。vA/vB 都能读出笔状握柄、独立金属磨头和单手尺寸，且与大切石机、台式抛光轮保持工序区分。

## 回归与环境门禁

### 已运行并通过

```powershell
python -m unittest tests/test_flork_mouth_v4.py tests/test_stone_cutting_v3_qa.py -v
```

结果为 **15/15 PASS**。冻结 V3、V2、角色面部与基线保护测试均通过。

### 当前环境未能运行

- `godot-console --headless --path . --import --quit` 和 `godot --headless --path . --import --quit` 均未执行成功，当前环境没有 Godot 可执行文件。因此不能把 Godot 资源导入或运行时扫描宣称为 PASS。
- 仓库基线 `origin/main` 没有 `package.json`，也没有 `src-tauri/Cargo.toml`。`pnpm test` 没有项目测试脚本输出，不能计为 PASS；`pnpm build` 因无 `build` 脚本失败，Rust `cargo check --manifest-path src-tauri/Cargo.toml` 因路径不存在失败。这些命令不属于当前 Godot 仓库的可执行门禁。

## 需要研究者确认的视觉问题

1. 帝王绿去皮半成品是否应当按 `imperial_round` 与 `split_pair` 拆成两个不同体量，还是接受本轮共用 `proc_imperial_decrust_half` 的过渡样张。
2. 粗环中心孔与 18×12 镯芯的比例是否足以表达同片料守恒，尤其是后续取芯动作的分离距离。
3. 黄翡色带是否需要进一步向 `prod_bangle_two_tone` 的右上弧段集中。
4. 紫罗兰块是否批准作为未来混色珠子料源。当前没有新增紫色粗珠、钻孔或抛光中间态，不能据此宣称 `prod_round_beads_set` 配方已闭环。

## 返修后仍需研究者确认

1. 双色玉料的连续色带是否已经达到天然黄加绿的视觉门槛，或需要把黄翡带再向 `prod_bangle_two_tone` 的右上弧段偏移。
2. 去皮修料笔在 vA 的圆柱磨头与 vB 的圆头磨头之间，哪一个更适合后续 `craft_decrust_trim` 的握持和接触帧。

研究者确认前，本批素材只作为 J2-A 静态资产和视觉样张，不进入 V3 结果池，也不启动 J2-B 动作制作或 J3 状态机开发。
