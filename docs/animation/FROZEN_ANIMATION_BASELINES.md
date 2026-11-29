# Flork 动画冻结基线与资产保护规范（FROZEN ANIMATION BASELINES）

> **当前项目正式状态（截至 `feat/j2b-j3-crafting-vertical-slice`）**：
> - **权威受保护画风与成品基线（PR #9 `7549ec0` 已合入 `main`，共 14 个动作，受 `test_01` 保护）**：
>   - **共用 `idle` 权威画风正式版**：`FROZEN / ACCEPTED / MAIN`（PR #8 `d31bc9d`，12 帧 / 48 层，480×280 / `4400 ms`）
>   - **Stone Cutting V3**：`FROZEN / ACCEPTED / MAIN`（PR #1 `0819603` / PR #2 `0188097`，12 目录 / 188 帧，480×280）
>   - **Stone Inspection J3-A 正式版**：`FROZEN / ACCEPTED / MAIN`（PR #7 `cc06841`，73 帧 / 584 分层源图，480×280）
> - **新增已实机验收基线（当前分支 `feat/j2b-j3-crafting-vertical-slice`，5 个动作，总注册数 = 19）**：
>   - `cleaning_stall`（38 帧 / `5135 ms`）与帝王绿蛋面垂直切片 4 动作（`craft_decrust_trim` 30 帧 / `4060 ms`、`jade_polishing` 34 帧 / `4400 ms`、`craft_product_showcase` 18 帧 / `2965 ms`、`craft_workbench_return` 12 帧 / `1675 ms`）已于 **2026-11-29 通过用户实机验收**；待当前 PR 合入 `main` 后，再统一将其加入 `test_stone_cutting_v3_qa.py::test_01` 的受保护目录清单（合入前不得提前写入 `test_01` 列表）。
> - **第二阶段清理说明**：历史 G0/G2 切石、V2 切石、鉴石原型、旧 Phase A0 角色静图及废弃脚本已在 PR #9（`7549ec0`）完成解耦清理；详见 [`docs/CANONICAL_ASSET_MIGRATION_PLAN.md`](../CANONICAL_ASSET_MIGRATION_PLAN.md)。
> - **正式仓库**：`1019zita/flork-godot-prototype`

---

## 一、全仓动画与角色基线总览

| 基线层 | 目录 / 资产范围 | 规格与帧数 | 状态 | 变更规则 |
|---|---|---|---|---|
| **角色基准形象（Locked）** | `assets/characters/locked/` | 7 姿 `160×160` C-SVG 基准 | `FROZEN` | 严禁任何修改或覆盖（`flork_locked_idle.png` 同步作为应用与托盘图标） |
| **待机基准（Idle，权威画风正式版）** | `assets/animations/idle/` | **12 帧无缝循环（480×280 / 逻辑 480×280，4400 ms）** | **`FROZEN / ACCEPTED / MAIN`** | PR #8 已合入 `main`（`d31bc9d`），受保护成品基线 |
| **Stone Cutting V3（当前主切石）** | `assets/animations/stone_cutting_v3_*`（12 目录） | **56 Base + 10×12 Showcase + 12 Return（188 帧，480×280）** | **`FROZEN / ACCEPTED / MAIN`** | 受保护成品基线，严禁直接覆盖 |
| **Stone Inspection（鉴石 J3-A 正式版）** | `assets/animations/stone_inspection/` | **73 帧 + 584 张分层源图（480×280，12191 ms）** | **`FROZEN / ACCEPTED / MAIN`** | PR #7 已合入 `main`（`cc06841`），受保护成品基线（仅允许清理废弃 `j3a_prototype_ref` 字段） |
| **Cleaning Stall（清理切石台废料）** | `assets/animations/cleaning_stall/` | **38 帧（480×280，`5135 ms`，`F038 == idle/F001`）** | **`USER VERIFIED (2026-11-29)`** | `feat/j2b-j3-crafting-vertical-slice` 已通过实机验收；PR 合入 `main` 后再纳入 `test_01` 受保护清单 |
| **帝王绿蛋面垂直切片（4 动作）** | `assets/animations/{craft_decrust_trim,jade_polishing,craft_product_showcase,craft_workbench_return}/` | **30 + 34 + 18 + 12 = 94 帧（480×280）** | **`USER VERIFIED (2026-11-29)`** | 含 `OverlayGemSprite` 动态事件展示；PR 合入 `main` 后再纳入 `test_01` 受保护清单 |
| **历史 G0/G2、V2 切石与鉴石原型** | 原 `stone_cutting*`、`stone_cutting_v2_*`、`stone_inspection_preview/prototype` | 已替代旧动画与原型 | `REMOVED IN PHASE 2` | 已在 `chore/remove-superseded-assets` 解耦清理，历史版本由 Git 保留 |
| **静态素材库与 J2-A 资产** | `assets/scene/`、`props/`、`gems/`、`signs/`、`dialogue_bubbles/`、`effects/`、`fonts/`、`crafting/` | 正式静态物料与 J2-A 试点素材 | `FROZEN / ACTIVE` | 只读复用，严禁篡改既有文件（Phase 2 新增正式气泡 `bubble_preliminary_look.png`） |

---

## 二、Stone Cutting V3 冻结清单：12 个动画 Manifest 与目录汇总

Stone Cutting V3 单次完整播放链路为 **`stone_cutting_v3_base` (56 帧 / 8,400 ms) → `stone_cutting_v3_showcase_<id>` (12 帧 / 2,510 ms，Godot 加权随机抽样) → `stone_cutting_v3_return` (12 帧 / 2,160 ms) → `idle`**，单次共 **80 帧（13,070 ms / 13.07s）**；全套 12 个目录合计 **188 帧**，全部严格 `480×280`、硬 Alpha `{0, 255}`，专注切割帧（`base F025..F044`）采用闭嘴微笑 **`focus_smile`**。

| # | 动画 ID | 显示名称 | 帧数 | 总时长 (ms) | `on_complete` | Manifest 路径 | `manifest.json` SHA-256 | 帧集聚合 SHA-256 |
|---:|---|---|---:|---:|---|---|---|---|
| 1 | `stone_cutting_v3_base` | 切石 V3 主动作 | 56 | 8400 | `stone_cutting_v3_return` | `assets/animations/stone_cutting_v3_base/manifest.json` | `2466d2114b2d02b8b1281be72b0410e1291384ea2b8122791a25f4fbd2f16f12` | `b563f02160b5a28e59e7f694244070f018ed457547d4b3431e205556a0b18d2a` |
| 2 | `stone_cutting_v3_return` | 切石归位 V3 | 12 | 2160 | `idle` | `assets/animations/stone_cutting_v3_return/manifest.json` | `7cb82090e611d4e76a223e1c5e050faebb30f53f841345d03fe795438d4b9834` | `e112ca5b0f38cc3e6018ce112be3c25a084e6e505a36308985e223ac53b577b5` |
| 3 | `stone_cutting_v3_showcase_cracked_mixed` | 切石展示·裂纹杂色瑕疵料 | 12 | 2510 | `stone_cutting_v3_return` | `assets/animations/stone_cutting_v3_showcase_cracked_mixed/manifest.json` | `154ee99d1fd3cbc77993a93aa2f807ac4dbe5305664b149383d6607e7413ba59` | `7c58e630040d5aeffeb42f2a88d8b1f770958e9bdd5a699e0702eb012a8dbe47` |
| 4 | `stone_cutting_v3_showcase_deep_oldmine` | 切石展示·深色老坑浓绿料 | 12 | 2510 | `stone_cutting_v3_return` | `assets/animations/stone_cutting_v3_showcase_deep_oldmine/manifest.json` | `65a251836885ee9a125fc4efd063d10800e45a22796ee8a361271ab1e7333df8` | `4c6537bc6e0386bac9b694ea4184c3ba6229858e8426871f8d56def0b60bfcc5` |
| 5 | `stone_cutting_v3_showcase_dud_plain` | 切石展示·白灰普通废石料 | 12 | 2510 | `stone_cutting_v3_return` | `assets/animations/stone_cutting_v3_showcase_dud_plain/manifest.json` | `a4773f2135e3e5aa8fdc8d774deb1b7211f15b3a9437263682ee6a4d3823c8ea` | `23ec7e5aa58bdb2dffd6e67bb2022b2f566a44dc7ef180d403566400c7b229d4` |
| 6 | `stone_cutting_v3_showcase_icy_slice` | 切石展示·高冰飘花薄切片 | 12 | 2510 | `stone_cutting_v3_return` | `assets/animations/stone_cutting_v3_showcase_icy_slice/manifest.json` | `33fa13ad8681486552985ddd17e088b70bbd3135c5f4c5d8d359c4667ef5e4ab` | `552569eb024cc6db7b71b9fd84ad60b535799fe14f5cf0c3223c86eb898e1f1b` |
| 7 | `stone_cutting_v3_showcase_imperial_round` | 切石展示·帝王绿精品明料 | 12 | 2510 | `stone_cutting_v3_return` | `assets/animations/stone_cutting_v3_showcase_imperial_round/manifest.json` | `935f49968613da8d81a685f776d0107815791810097aed0977f68739d44d034c` | `aa9d5eb8a2e12112af0c2921edc17cf0c9cc73d9a46c1efa5c5ebdb8825de729` |
| 8 | `stone_cutting_v3_showcase_multifacet_prism` | 切石展示·多面几何棱晶料 | 12 | 2510 | `stone_cutting_v3_return` | `assets/animations/stone_cutting_v3_showcase_multifacet_prism/manifest.json` | `2df8f8b1ca868bd19a4d0c890fdfef214fd74e1ecfb6a2ec70ec452dd8a9ead1` | `c6361fe17a7b694a20f065b514d0517b63783fbcbd46e9bb443d7cb8352c41b3` |
| 9 | `stone_cutting_v3_showcase_split_pair` | 切石展示·对半满绿双切块 | 12 | 2510 | `stone_cutting_v3_return` | `assets/animations/stone_cutting_v3_showcase_split_pair/manifest.json` | `b9e75299498746612b855cd197067f886d8c802f9f417197509058cb882f47cf` | `dec1dc18ad8df55dbe272d01a3d9891155dee5d230177cb799c560359cf8b0dd` |
| 10 | `stone_cutting_v3_showcase_spring_floating_flower` | 切石展示·春彩飘花方料 | 12 | 2510 | `stone_cutting_v3_return` | `assets/animations/stone_cutting_v3_showcase_spring_floating_flower/manifest.json` | `a38ada7b981efddd37a0a946d87b40cbf3de97ce7c6290b48e55e0ea7f759651` | `33ba958ed00f128d84303430d4112c4b13e440da88992ee05189d41835252105` |
| 11 | `stone_cutting_v3_showcase_white_mist_jade` | 切石展示·白雾半透温润玉 | 12 | 2510 | `stone_cutting_v3_return` | `assets/animations/stone_cutting_v3_showcase_white_mist_jade/manifest.json` | `ae850213b3c9b986bb69846382ed312ad093969229298d2f363b4a59660c70e5` | `0f6b822109ff80be486881a8f44d10dbb3f1fac9083f62e9863900566d0c429b` |
| 12 | `stone_cutting_v3_showcase_windowed_good` | 切石展示·开窗见绿俏色石 | 12 | 2510 | `stone_cutting_v3_return` | `assets/animations/stone_cutting_v3_showcase_windowed_good/manifest.json` | `13688d05c681ba2622bedbee52851c90e8c90a02b0d1ab508e7d2a0b69863713` | `7d351473a230f664c34a8cdad310860dc261427e5ab19722feef727421f3a514` |

> 注：帧集聚合 SHA-256 为对应目录下所有 `frames/*.png` 按文件名升序以 `<sha256>  <rel_path>\n` 拼接后再计算 SHA-256 的摘要；完整 188 帧逐文件 SHA-256 清单见本文第六节。

---

## 三、关键控制器、注册表、场景与构建脚本冻结锚点

下列关键代码与配置文件在 V3 冻结基线（`0819603`）下的 SHA-256 锚点如下：

| 文件路径 | 职责说明 | 冻结基线 SHA-256 |
|---|---|---|
| `scripts/animation_controller.gd` | Godot 动作状态机、10 分支 V3 权重表与自动衔接链路 | `e64bdd43b8f571ade155616e5afb88db4164d17622f4ea60fbccfd1d3b63b5e3` |
| `scripts/animation_registry.gd` | 数据驱动 Manifest 扫描、SpriteFrames 构建与元数据透传 | `d1c26fbb3a410cc4a63917822abcc34f32d5edf0cd76deecd58ef4b0506d7bcb` |
| `scripts/interaction_controller.gd` | 桌面鼠标穿透、点击/拖拽交互与动作触发 | `0e69073dc8f11a8f635dd5d4151f1237ba6abbcdf53bf56c6196100d65d13c3b` |
| `scripts/pet_window.gd` | 透明无边框置顶窗口与托盘菜单控制 | `1ff039277d336111e783c7d8fb6468ef215dacb34ab20f964baea5bef5a656db` |
| `scenes/main.tscn` | 主入口场景 | `49b03b23beba5586633b2076223fcef01ba36dd041e498e2f1c7db5854085710` |
| `scenes/pet_scene.tscn` | 桌宠角色场景 | `6c66f7b06d8fb35e99793965064dacade449af63e171a5378cbfb0e43268b6a2` |
| `project.godot` | Godot 4.7.2 项目配置（禁止因新动作随意破坏） | `09db63c4b9a974106a2413d853f6455331c83763510b719a7564a9cc5a6ba5e3` |
| `tools/build_flork_expression_atlas.py` | 15 表情深嘴腔引擎与 `focus_smile` 闭嘴微笑生成器 | `0e711ec8727398644a8343f6483627429abca6b2253f5293e20ec9690b7e34cf` |
| `tools/build_stone_cutting_v3.py` | Stone Cutting V3 生成器（已冻结，严禁直接覆盖重跑） | `ef3e95b35bf9c9cdc6b2546873dc8f8bbfc3ed4e4f931f426f635e9aa80f4ac4` |
| `tests/test_flork_mouth_v4.py` | 嘴部与表情自动化回归测试（7 项） | `579335a79d991b21de3dfc74936b1965d6649c75f2cc3dde09cc78377706957c` |
| `tests/test_stone_cutting_v3_qa.py` | V3 188 帧与冻结基线保护自动化测试（8 项） | `968109a435af4b51f7aa9c58f6879cbfcaa5f86a87fd20f2641f9d3e1057232b` |

---

## 四、自动化 QA 与基线完整性复核入口

1. **Python 自动化回归测试（15 项：7 项嘴部 + 8 项 V3 QA 与冻结基线保护）**：
   ```powershell
   python -m unittest tests/test_flork_mouth_v4.py tests/test_stone_cutting_v3_qa.py -v
   ```
2. **Godot 4.7.2 无头导入与注册表扫描校验**：
   ```powershell
   godot-console --headless --path . --import --quit
   ```
   *注：若仅验证只读加载，请避免提交非目标目录被 Godot 刷新的 `.import` 变更。*
3. **历史验证状态说明**：PR #1 合入 `main`（`0819603`）前已实测 15/15 PASS 及 Godot 4.7.2 `AnimationRegistry` 扫描 23 动画 / 12 V3 / 188 帧 `0 errors`；详见 [`docs/STONE_CUTTING_V3_VISUAL_QA_REPORT.md`](../STONE_CUTTING_V3_VISUAL_QA_REPORT.md)。

---

## 五、强制冻结规则与后续新动作组隔离规范

1. **严禁原地覆盖受保护正式成品**：任何时候不得修改、覆盖、删除或盲目重跑脚本覆写 `assets/animations/stone_cutting_v3_*`（188 帧与 12 个 `manifest.json`）、`assets/animations/stone_inspection/`（73 帧与 584 分层源图）及 `assets/characters/locked/`。原 `idle`（240×140）已按迁移计划在 `feat/shared-animation-refresh` 中完成权威画风替换；历史旧 G0/G2 与 V2 切石动作的清理按 [`docs/CANONICAL_ASSET_MIGRATION_PLAN.md`](../CANONICAL_ASSET_MIGRATION_PLAN.md) 在下一轮解耦后统一执行。
2. **切石升级必须新版本或独立分支**：未来若需对切石动画做功能或美术升级，**必须创建新的版本目录（如 `stone_cutting_v4_*`）或在独立开发分支上通过完整 QA 与人工验收后再立项评审**，不得直接覆写 V3 冻结目录。
3. **新动作组开发严禁影响现有切石动画（`NEXT: NEW ACTION GROUPS`）**：
   - 新动作组必须放置于独立的 `assets/animations/<new_action_id>/` 目录；
   - 不得改动 `SHOWCASE_V3_DEFAULT_WEIGHTS`、`trigger_stone_cutting_v3()` 或既有 V3 动作优先级与自动衔接链路；
   - 每个新动作组 PR 合并前，必须通过 `tests/test_flork_mouth_v4.py`、`tests/test_stone_cutting_v3_qa.py` 及 Godot 无头导入校验，确保已有冻结基线零漂移。

---

## 六、Stone Cutting V3 全部 188 帧 PNG SHA-256 冻结基线清单

以下 188 条记录基于当前 `main` 冻结资产（`0819603`）逐文件实算生成，可用于随时核验任一 V3 帧是否发生字节漂移：

<details>
<summary>展开查看完整 188 帧 PNG 相对路径与 SHA-256 清单（188 / 188）</summary>

```text
839894ef756b504b0ec2ff7763edd08d94b7725050e7f8af37c0e5d94f58f732  assets/animations/stone_cutting_v3_base/frames/F001.png
6fc83debb0c3190044665c8c34c161819886f0b4cea04f8f8628f7c0d1c6ecbc  assets/animations/stone_cutting_v3_base/frames/F002.png
a2c2202ca8b4d26fffaea65f91a3101909ce692685469fce25c396664e2810e9  assets/animations/stone_cutting_v3_base/frames/F003.png
34853efde93bdae799aa430494923ef6d23e7a094cb2d65b73d777f275db8cb1  assets/animations/stone_cutting_v3_base/frames/F004.png
7c39943d4117182da04f525ad8e4d46b8391e3a299c9310ec0732769d8777235  assets/animations/stone_cutting_v3_base/frames/F005.png
b4d395d400eb7c0f1f15afbe0c543cc58a3fbb20975cda64002a7e0f5ac61a99  assets/animations/stone_cutting_v3_base/frames/F006.png
e7c0258cae7e545880eb0534ec0a0783a9666e1e388d2c248a25608fe6cb8aa3  assets/animations/stone_cutting_v3_base/frames/F007.png
92b6fcbe14992a1260fb3e57e7a1e2761c9333f475a64abff12e8eeb741d7fc5  assets/animations/stone_cutting_v3_base/frames/F008.png
1adb0d271abcedbab6a78309ad2431743d7ea6ccb5d71dc70f5c6d8c9dd85c7c  assets/animations/stone_cutting_v3_base/frames/F009.png
b1d3c214afb5f22bbfbfb8e11bd994b5428a74c5409bf29d4f2e21814146776b  assets/animations/stone_cutting_v3_base/frames/F010.png
ecf60c5e8ab3c8cbfc175d2d566b68a58c71c3398a7b8796ca5917389d465512  assets/animations/stone_cutting_v3_base/frames/F011.png
31b7bfe3ad92f1b94f06ae78f66f7801aa5f442548a5dc758897fe502a9fa2a8  assets/animations/stone_cutting_v3_base/frames/F012.png
04231d607ebb53c5388fd20ee7297dc1a3cfb6f9197a51477b5c69b9f409b007  assets/animations/stone_cutting_v3_base/frames/F013.png
1adb0d271abcedbab6a78309ad2431743d7ea6ccb5d71dc70f5c6d8c9dd85c7c  assets/animations/stone_cutting_v3_base/frames/F014.png
1adb0d271abcedbab6a78309ad2431743d7ea6ccb5d71dc70f5c6d8c9dd85c7c  assets/animations/stone_cutting_v3_base/frames/F015.png
1adb0d271abcedbab6a78309ad2431743d7ea6ccb5d71dc70f5c6d8c9dd85c7c  assets/animations/stone_cutting_v3_base/frames/F016.png
96ac7816e27a1c3a3ab724f44096e59ce4a3f52ff0ece1355647c730422cfa97  assets/animations/stone_cutting_v3_base/frames/F017.png
76db23ab343ac0a7d18772961a97ff24a391e4760726de6b38c4e4cd3e4368a6  assets/animations/stone_cutting_v3_base/frames/F018.png
257f9325262c4c7585d7c62647dfc403fe238b23fceb4a7ab86278e344404e93  assets/animations/stone_cutting_v3_base/frames/F019.png
4e17fbebace919058c7578f91c716e1e634deddaa4c131139b883e219612b6b0  assets/animations/stone_cutting_v3_base/frames/F020.png
c601196bde81699353c9559e8b2d2b079f32c0f350d0b52ef4affde22234a24b  assets/animations/stone_cutting_v3_base/frames/F021.png
b82b5eabaf8792a8f6f25dc28e1d2aa3b0dcbc7c653d772ad10b864f72f5d209  assets/animations/stone_cutting_v3_base/frames/F022.png
34980b3e87376cbf78690d79c0ecfeee241eaca68f56c13e2293950e07421273  assets/animations/stone_cutting_v3_base/frames/F023.png
b7dd4f0350dc2c5f4734765281ed43c646006ab330b7549a0562aaa267dcec8f  assets/animations/stone_cutting_v3_base/frames/F024.png
eed723929a4ee67e3ad0f48117e19494c5093cb5562f7dc1ba94c7bfd770fb68  assets/animations/stone_cutting_v3_base/frames/F025.png
31019843ec194079f6b3c9629c2b78de07edaa00e23999a90d8b44f12cbd1910  assets/animations/stone_cutting_v3_base/frames/F026.png
eed723929a4ee67e3ad0f48117e19494c5093cb5562f7dc1ba94c7bfd770fb68  assets/animations/stone_cutting_v3_base/frames/F027.png
31019843ec194079f6b3c9629c2b78de07edaa00e23999a90d8b44f12cbd1910  assets/animations/stone_cutting_v3_base/frames/F028.png
12845b5e6ec1f012031f24cc4104f8002c9e398e15244dda49afd1626ac23634  assets/animations/stone_cutting_v3_base/frames/F029.png
1b0d86118c8ba6cfa2fd89ae9971615c9f89304e0b8c31084d7a20e9d1b7f4f0  assets/animations/stone_cutting_v3_base/frames/F030.png
12845b5e6ec1f012031f24cc4104f8002c9e398e15244dda49afd1626ac23634  assets/animations/stone_cutting_v3_base/frames/F031.png
1b0d86118c8ba6cfa2fd89ae9971615c9f89304e0b8c31084d7a20e9d1b7f4f0  assets/animations/stone_cutting_v3_base/frames/F032.png
f3d7a1e1af4b5d43994f2d92c53a49ab1032612d88a2a9a007443151480aafb4  assets/animations/stone_cutting_v3_base/frames/F033.png
5d180d9d68b208d1e0e2fbad7846a21a1b146017e60471122e76138eb0f9b818  assets/animations/stone_cutting_v3_base/frames/F034.png
30da1f32380182595aac0c769719ae6aa1094366537d061f9dc55f5b535d36d2  assets/animations/stone_cutting_v3_base/frames/F035.png
6d9be3b0670a4e908ce0274332178b24f830412a897b2f78c6391eb94af7342d  assets/animations/stone_cutting_v3_base/frames/F036.png
fd70c4d22e7978a4e1b31768ca3051a6ea36a787009926a00774331ac8715bcd  assets/animations/stone_cutting_v3_base/frames/F037.png
b2be9d53d1a89e079c3a750d36e7979825d50cc03e30bed162040bbed85d1974  assets/animations/stone_cutting_v3_base/frames/F038.png
7f7ba3e48a42b339ea7b166767345bf2cc22b9469f85ce903ec457e5580ac18a  assets/animations/stone_cutting_v3_base/frames/F039.png
ebfb21bf3b57701bde13e9c848c5da85edf4e5bc74f78945aaaeca64096c36be  assets/animations/stone_cutting_v3_base/frames/F040.png
abe108b56975fa9b33601903498cc7edb4145c8fa71b2b750a2f42836b6dbdb2  assets/animations/stone_cutting_v3_base/frames/F041.png
eea0ad8779bda5a3933097a407b719d0ed5f9701742ab469ea2d455123cb7150  assets/animations/stone_cutting_v3_base/frames/F042.png
0a22f20d065b920b32618284f6a668d2592b579766bd5973a51c95842ae38a65  assets/animations/stone_cutting_v3_base/frames/F043.png
963ecc13a05f9342d6f67bb6670ec0bea4a1fbdb6bdc774f95faf88a0dad1b23  assets/animations/stone_cutting_v3_base/frames/F044.png
fa9b91ca3857f57f5aaed5934383f1d223d25049aba781af044c243312310b51  assets/animations/stone_cutting_v3_base/frames/F045.png
fa9b91ca3857f57f5aaed5934383f1d223d25049aba781af044c243312310b51  assets/animations/stone_cutting_v3_base/frames/F046.png
b9eaca29b25e9ce3fe785033318e224da85c7b00fe5439ddc66b24cb1fc7df0e  assets/animations/stone_cutting_v3_base/frames/F047.png
4afa0dd8e145d38e2b17903baa7fab668b8e2fe824a180214c944836e0805f39  assets/animations/stone_cutting_v3_base/frames/F048.png
26546980de16233b976a3311a79596a69261efa9a6697eee42cc81162e1aea2b  assets/animations/stone_cutting_v3_base/frames/F049.png
26546980de16233b976a3311a79596a69261efa9a6697eee42cc81162e1aea2b  assets/animations/stone_cutting_v3_base/frames/F050.png
bc690047c80ae8414a925dd0e3d8f467e7c1d93c074b9e0ab8bf3f2edeba7f63  assets/animations/stone_cutting_v3_base/frames/F051.png
ce3829ca2e781dd36ea317c74dfe6860d7927b7c93cb26b82be0dabb523c8d0c  assets/animations/stone_cutting_v3_base/frames/F052.png
1166d1791085976fe10fdc581af165f6aba588f01ea33eecad58e10bfc48df11  assets/animations/stone_cutting_v3_base/frames/F053.png
a04b3b42f4c9a3f47d2db63ba13681581b50301e63709977d87376a2fee44d4b  assets/animations/stone_cutting_v3_base/frames/F054.png
8f94aa80158f3c8641695790510a012c7af27e6e6274f9dcb0fbf38a70802fbf  assets/animations/stone_cutting_v3_base/frames/F055.png
39e74eb845969ea27fefbbc551d7663b0d9b9bced16ebc1442dbd7c1f931fa0b  assets/animations/stone_cutting_v3_base/frames/F056.png
92b6fcbe14992a1260fb3e57e7a1e2761c9333f475a64abff12e8eeb741d7fc5  assets/animations/stone_cutting_v3_return/frames/F001.png
02ad7d9910d37d518fb7bcd25b0cec8d7544a48d9088f4045f818652599b44b3  assets/animations/stone_cutting_v3_return/frames/F002.png
de694917ac51aa902e8a5351b3e590d136c13fa598b47555bd8ba58bb2fae846  assets/animations/stone_cutting_v3_return/frames/F003.png
52fd40d6aef5edd9e726edd9421286da29116a1e5f74c870b89c7021f8398f81  assets/animations/stone_cutting_v3_return/frames/F004.png
de694917ac51aa902e8a5351b3e590d136c13fa598b47555bd8ba58bb2fae846  assets/animations/stone_cutting_v3_return/frames/F005.png
8227602ef3ed3a2b973e9d59e53be2496d706b878f531bcd61ca5a74f28eb442  assets/animations/stone_cutting_v3_return/frames/F006.png
5dde29ae9d1a6913b05844eb6404820744ba83774a833f36eb9976c78392be81  assets/animations/stone_cutting_v3_return/frames/F007.png
c1f17a53222ff5b1fd35402115a1ed73b4495d55420e3699c957a2ee8ac13af9  assets/animations/stone_cutting_v3_return/frames/F008.png
3df4c57861a3cdcb01702ce2746881dbbae2db36050b612b385aaed4ccfc0d78  assets/animations/stone_cutting_v3_return/frames/F009.png
3df4c57861a3cdcb01702ce2746881dbbae2db36050b612b385aaed4ccfc0d78  assets/animations/stone_cutting_v3_return/frames/F010.png
3df4c57861a3cdcb01702ce2746881dbbae2db36050b612b385aaed4ccfc0d78  assets/animations/stone_cutting_v3_return/frames/F011.png
3df4c57861a3cdcb01702ce2746881dbbae2db36050b612b385aaed4ccfc0d78  assets/animations/stone_cutting_v3_return/frames/F012.png
7ac2a7f97e234834d3ff5cc1d9c218974bce866295c6517ccd52d700dd1497b6  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F001.png
0375d1078c14fb782df2e9c1f00d2dd2ab26bb1271fcd863cf95ac393f792d68  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F002.png
b90a14aa54c9cfeac907df320c216029c4b0634c13518815cab9a3dd2e1dce7b  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F003.png
6003ea8d177d5d10f2285f1c65f5d03080363a7611b8786043207edc0db81621  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F004.png
6003ea8d177d5d10f2285f1c65f5d03080363a7611b8786043207edc0db81621  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F005.png
6003ea8d177d5d10f2285f1c65f5d03080363a7611b8786043207edc0db81621  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F006.png
6003ea8d177d5d10f2285f1c65f5d03080363a7611b8786043207edc0db81621  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F007.png
6003ea8d177d5d10f2285f1c65f5d03080363a7611b8786043207edc0db81621  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F008.png
438cb4135502c96d48702d1ac6e3828b0dd1a5ec73c2f7497bfb3d53fdf0ad69  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F009.png
a70bbf1ef14dc111b57d76cea6b9d8c03978ee1789866c5b18e68b78f5743daf  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F010.png
d4b0738d31a3ee729c3d06ccc5ff69e35154ae117c6af5958849071dd6669d70  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F011.png
7b1d22964a9bc90b7659f37663f7c33c6e448db2a30f1d13abd6220d3a0964bb  assets/animations/stone_cutting_v3_showcase_cracked_mixed/frames/F012.png
fdd10d6384275388682047f1a87ac4853c18762a201a7d6adfacd7e962122a99  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F001.png
17545048c4e8e90c3c065b143b9cb4f25dcdc93d02a52f4ba879dbe194ec8247  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F002.png
db64968a29955b329ceb0cda465cf5a7f8fcc4b7b19f2d22c8a022096e1d39c8  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F003.png
c6007983440c819e6d31aa5dce49d695f8f8c4edbb6408e6b6751b73ae92a509  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F004.png
c6007983440c819e6d31aa5dce49d695f8f8c4edbb6408e6b6751b73ae92a509  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F005.png
c6007983440c819e6d31aa5dce49d695f8f8c4edbb6408e6b6751b73ae92a509  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F006.png
c6007983440c819e6d31aa5dce49d695f8f8c4edbb6408e6b6751b73ae92a509  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F007.png
c6007983440c819e6d31aa5dce49d695f8f8c4edbb6408e6b6751b73ae92a509  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F008.png
816050d741b98e6f89f262f47ca0a5ff0526be48b93ef206e429c33f89a1a511  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F009.png
4b862d91ef36f513e8589d2c8ed952f96ed44306d68ced8da22232dc34312e80  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F010.png
b102f681f78dd15ee77d3f613732863bb273d6846219cde2c48924e8ada601e6  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F011.png
fa3d7cb018bcc6841181ea70d37462f9afb8ae76a2be023c9b0a27f7f19886c9  assets/animations/stone_cutting_v3_showcase_deep_oldmine/frames/F012.png
7d8239ef4083cc46a7a767ba564e74f9ace071131fb4c673d5eb37ad270bb6ad  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F001.png
71a64ede6c9fad306de85bbdb80524506b0f0103e39fb3b733c7f4a77be0d765  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F002.png
2eea4bbe9419e79eaa99ad3e521be672a45cbe3e82a4b057b3003ba0c56ecdff  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F003.png
d6553d74a7b0c2f234d12ef4aa8b9ac6c0d73fdb09baefebe8f1446431ff9c79  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F004.png
d6553d74a7b0c2f234d12ef4aa8b9ac6c0d73fdb09baefebe8f1446431ff9c79  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F005.png
d6553d74a7b0c2f234d12ef4aa8b9ac6c0d73fdb09baefebe8f1446431ff9c79  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F006.png
d6553d74a7b0c2f234d12ef4aa8b9ac6c0d73fdb09baefebe8f1446431ff9c79  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F007.png
d6553d74a7b0c2f234d12ef4aa8b9ac6c0d73fdb09baefebe8f1446431ff9c79  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F008.png
7d89fd631ff6ad2692d292809f73b98ae49de1d42b519e15a5ad71320e2802b8  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F009.png
471afc897e557778eec916920f68b566a43af4cc0cc92ba1d7de06ac01cd540b  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F010.png
9c1b6e5a1a5cebdf8be7292f4fd534d37967aaaf1714b51bf361bcf384c3c5a6  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F011.png
a2290e3fb169f160c132d548255a68507e5a9c4c07777c067f5ed26ef6ecbda3  assets/animations/stone_cutting_v3_showcase_dud_plain/frames/F012.png
5785e3f740b2eb127d569ec9bce606a7c7f0c99f4d19065bffca70a50ec79147  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F001.png
160b97c5391377406997d6229b1b9985c312d7e9c6668173d4c186420cf87104  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F002.png
6c4b67300a35986c708c3e0b551ded4b658dc54e43636c44e56a670cfe01315c  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F003.png
0b374bbc3ed0276b785d6e4d6f18909872e8c79543e59f000472047134e8b34a  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F004.png
0b374bbc3ed0276b785d6e4d6f18909872e8c79543e59f000472047134e8b34a  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F005.png
0b374bbc3ed0276b785d6e4d6f18909872e8c79543e59f000472047134e8b34a  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F006.png
0b374bbc3ed0276b785d6e4d6f18909872e8c79543e59f000472047134e8b34a  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F007.png
0b374bbc3ed0276b785d6e4d6f18909872e8c79543e59f000472047134e8b34a  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F008.png
962aeb696fa8f53343d969496b0fd87df4e6158b7dff25ff236b6cf060fe8b44  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F009.png
fb87b07760c25f3ee5144091396a75f24251e7caf0d8975a28793b7f8839ab13  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F010.png
6b5d064b8ef8192d5c855074cc5e81078946618e7a683617ba9100ddb7e67fc5  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F011.png
73960845d9f3fcb1fcb5fe1c81e5bd2a86b6e075e4caf052d1657cadcdc3ab5b  assets/animations/stone_cutting_v3_showcase_icy_slice/frames/F012.png
767cc6dbeaee1bf956c92bdbdc3fb783e34eca2de818e4230ab7efc22992780c  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F001.png
e8cf8247709a239f7fc39a09f000fd44248b380eed97d0a5a19f2085e78e580f  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F002.png
a65d1906822e1d4211ee995c664d195e3024d21c2acbea6b6e035f3975ea583c  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F003.png
4d9c4f5e44732ec35ba2ddbfa7f76b9f57209b5baa518863994ec18902bc4957  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F004.png
4d9c4f5e44732ec35ba2ddbfa7f76b9f57209b5baa518863994ec18902bc4957  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F005.png
4d9c4f5e44732ec35ba2ddbfa7f76b9f57209b5baa518863994ec18902bc4957  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F006.png
4d9c4f5e44732ec35ba2ddbfa7f76b9f57209b5baa518863994ec18902bc4957  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F007.png
4d9c4f5e44732ec35ba2ddbfa7f76b9f57209b5baa518863994ec18902bc4957  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F008.png
dec10ce9aa9a6e5a7e4f78c57f98fa31f653ce6c5dba6dea063e8c6628fdb5a0  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F009.png
8079dc9fb927b5274c4e18d7ed7c2b0855266964b0448ae3febf77d7b42f62bb  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F010.png
4a9b2e7b547dd574627e3de578fe6fdf04a3c2351cf43e2750404b41c045b37f  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F011.png
fd4aae92204a108a753fa19cdb0007ebe7153d37e4ae5f999c6cbb4e8bbc401c  assets/animations/stone_cutting_v3_showcase_imperial_round/frames/F012.png
d77c8f0932f4368f39ac437c3834d67d4de3903c6216c1fb31b4b8367a610513  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F001.png
656e9dfeadb942f441253bbaf4409aca64c85f300b5a2e2cc3a028bfb15568db  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F002.png
500291057a5c407ad6391fe898a305e790a24e3befc2d863511506a132a8149a  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F003.png
eaa5964690d7b758941b32a9e396eedb5574cce78f24bcf6f79934aa09b003ea  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F004.png
eaa5964690d7b758941b32a9e396eedb5574cce78f24bcf6f79934aa09b003ea  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F005.png
eaa5964690d7b758941b32a9e396eedb5574cce78f24bcf6f79934aa09b003ea  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F006.png
eaa5964690d7b758941b32a9e396eedb5574cce78f24bcf6f79934aa09b003ea  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F007.png
eaa5964690d7b758941b32a9e396eedb5574cce78f24bcf6f79934aa09b003ea  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F008.png
ee653d322c1ae4bc7bced5d7ca274da6b91d8641c92f795ae5ee5f63f39f5d7b  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F009.png
2a03e35eb5c46486a5f8559da652462eab5827fd226ae0208624eaf16cf02442  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F010.png
e31b37c40d6cfd40ce73b21f41b11c60c6568e8a8297aa135646ab01936cd7bf  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F011.png
e91cca5db49e11b9055322a68fd663eb8c66a63ac3c9c0bf949139a925db0fc2  assets/animations/stone_cutting_v3_showcase_multifacet_prism/frames/F012.png
64be0f7f24888d6b753ef97a047a34e215a4834753a13e351a259498cb395378  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F001.png
92b06b7756772aeb2538d7f76ceb95f433933d7646603b2c122b4d986cc4581f  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F002.png
60e98dd5c05812827e090ce793061bc4aa99e6250863d5b9d7e23051c34b9dfa  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F003.png
87d2dba93c3bcec81efea568f7a2d10a73b5e8d871ef4ecf9406789d781aac82  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F004.png
87d2dba93c3bcec81efea568f7a2d10a73b5e8d871ef4ecf9406789d781aac82  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F005.png
87d2dba93c3bcec81efea568f7a2d10a73b5e8d871ef4ecf9406789d781aac82  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F006.png
87d2dba93c3bcec81efea568f7a2d10a73b5e8d871ef4ecf9406789d781aac82  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F007.png
87d2dba93c3bcec81efea568f7a2d10a73b5e8d871ef4ecf9406789d781aac82  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F008.png
fe9c425a5006b6f9c0de4f3f3559590bf0421532e8fc3694b002577e0d45bd8b  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F009.png
ba8135fc013bd86bc71d04a68338e5263fb2537994d9d9b6890a4af881e9e7c2  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F010.png
03783aa8614a5399b4561008f1c11fac00af9d6b15506792f257ce70d7856b3e  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F011.png
9648cb1d0d2cb7a19e35ac6df5c4cdc2c85f398b417d90625892425da448b30e  assets/animations/stone_cutting_v3_showcase_split_pair/frames/F012.png
5c309ba1e717dea3395e132cde1048532ea152584265aad0c3ad068bebff638e  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F001.png
de462d43ef76d539d7b1fa0ce0462e3c56749697ea3cc097738ffd3bd2a792c5  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F002.png
5a0f576183a887dacd7839bb42d72e4d3b73e0bcc039e63406f9beb77d5f61c0  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F003.png
713ee03a523347bcd49d9578a9fad4adc1c49179b3e32d299578e93f01d1e0d5  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F004.png
713ee03a523347bcd49d9578a9fad4adc1c49179b3e32d299578e93f01d1e0d5  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F005.png
713ee03a523347bcd49d9578a9fad4adc1c49179b3e32d299578e93f01d1e0d5  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F006.png
713ee03a523347bcd49d9578a9fad4adc1c49179b3e32d299578e93f01d1e0d5  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F007.png
713ee03a523347bcd49d9578a9fad4adc1c49179b3e32d299578e93f01d1e0d5  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F008.png
bfe00d64c3f844eb5fa4051cd1ff56a3689cf266485ce7572ed688754342a530  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F009.png
65385d48fec09a1880ca71b742b9531a259039f34637e8b75daa584ccdbc26db  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F010.png
3676e05cb4d6ccb325205c42f1818abbe90db0efc51e15e1ce7b5a5aeb2b47c0  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F011.png
35e78c1f5cae9e9e125882c8e11d0d495ad2c48b7dd8264ba16c48921a68cfe7  assets/animations/stone_cutting_v3_showcase_spring_floating_flower/frames/F012.png
27a785d97bf827362d176f5cca7aa712076a9e8adb8ef3a480b178f6de9b598f  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F001.png
d6634adb8d04737ee6fb81aa73f768be25a2308576ba0e16b84b7b3780e03c0c  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F002.png
de3e39646b726a41c47037eade137e6d811c4a7188c3a6ca1fa48008d6d858f6  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F003.png
6bb26c70cf6c993e94921a344b1140ab5d2aa5877ad01c734d210045b1b6d760  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F004.png
6bb26c70cf6c993e94921a344b1140ab5d2aa5877ad01c734d210045b1b6d760  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F005.png
6bb26c70cf6c993e94921a344b1140ab5d2aa5877ad01c734d210045b1b6d760  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F006.png
6bb26c70cf6c993e94921a344b1140ab5d2aa5877ad01c734d210045b1b6d760  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F007.png
6bb26c70cf6c993e94921a344b1140ab5d2aa5877ad01c734d210045b1b6d760  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F008.png
de3e39646b726a41c47037eade137e6d811c4a7188c3a6ca1fa48008d6d858f6  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F009.png
93ce2f8dacd01180550d0a2bfc711b7dbebe83fb78893d402e8f60156b420723  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F010.png
a7a4ea6c5548d7d00f10b41ec45ee29509cec3ef47e38840ca2aeb9c15b87573  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F011.png
c679ca711b89eb95a3a00a7f35d8efa572ab585d5090a69c3f7efc92dc8b638c  assets/animations/stone_cutting_v3_showcase_white_mist_jade/frames/F012.png
0676f5d675e4175e24f05838e9ba29ad11dd0916e1b0fc2102ccd76bcfee453f  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F001.png
b3fcdb2b5acf924a96eeb6d6baf7b92b946217c4c867e2665875d504a9348a1e  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F002.png
f4cb9e1ff302fe03ce14d917f11406b69556762c626b7d812eece44a63a4f3f7  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F003.png
20ee1505ad3a9de71530b6b6dac6c619ebe16c9f6ddd7844829d54c77d08c8b7  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F004.png
20ee1505ad3a9de71530b6b6dac6c619ebe16c9f6ddd7844829d54c77d08c8b7  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F005.png
20ee1505ad3a9de71530b6b6dac6c619ebe16c9f6ddd7844829d54c77d08c8b7  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F006.png
20ee1505ad3a9de71530b6b6dac6c619ebe16c9f6ddd7844829d54c77d08c8b7  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F007.png
20ee1505ad3a9de71530b6b6dac6c619ebe16c9f6ddd7844829d54c77d08c8b7  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F008.png
01c04840fd9e149cbafa69d858c5714c534c52602d368598e5db4400b999aee0  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F009.png
26ad3deba3b33aee0c212aa87814474a8120e92e20aaf0c6734d4022da99ab9f  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F010.png
63414d05e8ee89d77e9c3e5e9b471350fc50bb25bb65638c2bd1682ef290008a  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F011.png
795f1abd37db012cfeb405e5c360aaf45cf8aa1d6e577c1f1741491e5f8bddd8  assets/animations/stone_cutting_v3_showcase_windowed_good/frames/F012.png
```

</details>
