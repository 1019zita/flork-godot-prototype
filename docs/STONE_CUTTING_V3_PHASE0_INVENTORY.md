# Phase 0：工程、资产与基线全量盘点报告

**记录时间**：2026-11-15 20:55  
**执行目标**：为切石动作组 V3 全面升级建立精确基线与防护底账，确保 V2 资产不被覆盖、冻结角色与道具规范不受破坏、Godot G2 通用注册系统平滑兼容。

---

## 一、双工程状态与版本控制盘点

1. **原始 Flork 协作工程**：`C:\Users\ASUS\Desktop\flork`
   - Git 仓库状态：存在工作区修改与未跟踪目录（含 `老板本体/`、`public/assets/rigs/flork.svg` 等），核心协作文档（`ACTIVE_TASKS.md`, `CHECKPOINT.md`, `PROJECT_STATUS.md`）有效。
   - 权威参考：`老板本体/FLORK_MOUTH_EXPRESSION_LOGIC.png`（SHA256: `18b0eb18367155b9b42231c0e059817f20169925892fbc668de1dc3a9912733f`，1448×1086 RGB）已严格以字节一致方式镜像同步至 Godot 工程 `references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png`。
   - 原始本体矢量：`老板本体/flork.svg`（4,669 字节）保持完全只读保护。

2. **Godot 运行工程**：`C:\Users\ASUS\Desktop\Flork-Godot-Prototype`
   - 工程类型：Godot 4.7.2 G2 像素桌面宠物工程。
   - 冻结基线指纹：`baselines/FLORK_BASELINE_2026-11-12/CHECKSUMS.sha256`（207 项，涵盖初始角色、场景、UI 及旧版动作）。

---

## 二、当前 Stone Cutting V2 动画资产盘点（永久保留，严格只读）

| 动画目录 / ID | 帧数 | 总时长 | on_complete 目标 | 角色与演出特征 | 保护策略 |
|---|---:|---:|---|---|---|
| `stone_cutting_v2_base` | 32 帧 | 4580 ms | `stone_cutting_v2_return` | 专注歪嘴舔舌 `focus_lick`，原石切割震动与火花 | 永久保留，不覆盖 |
| `stone_cutting_v2_showcase_imperial_round` | 7 帧 | 1530 ms | `stone_cutting_v2_return` | 帝王绿单切面明料 + `bubble_wow` | 永久保留，不覆盖 |
| `stone_cutting_v2_showcase_icy_slice` | 7 帧 | 1530 ms | `stone_cutting_v2_return` | 高冰飘花薄切片 + `bubble_nice_cut` | 永久保留，不覆盖 |
| `stone_cutting_v2_showcase_split_pair` | 7 帧 | 1530 ms | `stone_cutting_v2_return` | 对半满绿双切块 + `bubble_opened_green` | 永久保留，不覆盖 |
| `stone_cutting_v2_showcase_windowed_good` | 7 帧 | 1530 ms | `stone_cutting_v2_return` | 开窗见绿俏色石 + `bubble_looks_good` | 永久保留，不覆盖 |
| `stone_cutting_v2_showcase_dud_plain` | 7 帧 | 1530 ms | `stone_cutting_v2_return` | 灰白普通废料 + 乌云流汗 + `bubble_no_luck` | 永久保留，不覆盖 |
| `stone_cutting_v2_return` | 7 帧 | 950 ms | `idle` | 收回双手，道具归位，平滑接回待机 | 永久保留，不覆盖 |

---

## 三、角色与表情基准盘点

1. **冻结角色资产**（`assets/characters/locked/`）：
   - `flork_locked_idle.png`（`sha256: 40336ff3...`）：标准 3/4 视角平底袜偶主体，`107×122` 占格，`3px` `#18181B` 外描边。
   - `flork_locked_smile.png`、`flork_locked_blink_half.png`、`flork_locked_blink_closed.png`。
   - `flork_locked_focus_lick.png`（`sha256: 2008c9ec...`）：专注前倾与左侧舔舌。
   - `flork_locked_reach_arm.png`、`flork_locked_hold_gem.png`。
2. **权威表情与嘴部逻辑升级依据**：
   - 权威图：`FLORK_MOUTH_EXPRESSION_LOGIC.png`。
   - 硬约束：**Mouth = Head Opening**（嘴是头部轮廓右前方的开口/缺口），严禁在圆脑门上悬浮画独立笑嘴。

---

## 四、玉石、原石、道具与特效素材盘点

1. **原石与切口资产**（`assets/gems/rough_stones/`，共 22 项）：
   - 完整原石：`raw_angular_crest.png`, `raw_flat_elongated.png`, `raw_medium_block.png`, `raw_round_egg.png`, `raw_small_pebble.png`。
   - 对半与半切：`split_pair_dud_gray.png`, `split_pair_imperial_green.png`, `split_pair_light_spring.png`, `cut_half_hinged_green.png`, `cut_half_icy_white.png`, `cut_half_moss_broke.png`, `cut_half_wedge_dark.png`。
   - 开窗原石：`win_big_imperial.png`, `win_multi_eyes.png`, `win_side_slab.png`, `win_small_peek.png`。
   - 碎屑与余料：`scrap_crust_chips.png`, `scrap_jade_splinters.png`, `scrap_table_debris.png`, `scrap_trim_slices.png`。
2. **加工石料资产**（`assets/gems/processed_stones/`，共 11 项）：
   - `proc_white_mist_jade.png`（完美对应目标 `white_mist_jade`）
   - `proc_pastel_spring_cube.png` / `proc_icy_blue_flower.png`（完美对应目标 `spring_floating_flower`）
   - `proc_deep_oldmine_block.png`（完美对应目标 `deep_oldmine`）
   - `proc_cut_multifacet_block.png` / `proc_showpiece_imperial_prism.png`（完美对应目标 `multifacet_prism`）
   - `cut_half_moss_broke.png` / `scrap_crust_chips.png`（完美对应目标 `cracked_mixed`）
   - 已具备直接支持 10 种差异化展示分支的全部素材基础。
3. **道具、场景与气泡**：
   - 切石机：`assets/props/prop_stone_cutter.png`
   - 桌具：`assets/scene/scene_table_wood.png` + `scene_table_cloth_runner.png`
   - 气泡：`bubble_wow`, `bubble_nice_cut`, `bubble_opened_green`, `bubble_looks_good`, `bubble_no_luck`, `bubble_oops`, `bubble_checking`, `bubble_cutting` 等。
   - 特效：`fx_stone_dust.png`, `fx_green_sparkle.png`, `fx_dark_cloud.png`, `fx_sweat_drop.png`。

---

## 五、Godot 架构与抽样机制盘点

1. **`AnimationRegistry`**：
   - 负责扫描 `assets/animations/*/manifest.json`，校验帧文件、时长、锚点与画布大小。
   - 原生支持透传 `result_meta` 字典，供上层控制器读取变体元数据。
2. **`FlorkAnimationController`**：
   - 维护动态随机数发生器 `_showcase_v2_rng` 及权重表。
   - 具备 `get_showcase_v2_pool()`、`sample_stone_cutting_v2_showcase()`、`set_showcase_v2_weights()` 等接口。
   - **V3 架构升级方向**：平滑新增 V3 专有权重表 `SHOWCASE_V3_DEFAULT_WEIGHTS`（支持 10 个分支）、`sample_stone_cutting_v3_showcase()`、`trigger_stone_cutting_v3()`，同时保留 V2 的一切入口与逻辑，互不干扰。

---

## 六、保护原则确认

- **绝对禁止**：覆盖或修改 `assets/animations/stone_cutting_v2*` 目录下的任何帧或清单。
- **绝对禁止**：在动画帧或图片内部硬编码抽样概率。
- **绝对禁止**：修改原始 `flork.svg` 与已冻结的角色主体 PNG。
- **新建规范**：V3 一律使用 `stone_cutting_v3_base`、`stone_cutting_v3_showcase_<result_id>`、`stone_cutting_v3_return` 独立前缀。
