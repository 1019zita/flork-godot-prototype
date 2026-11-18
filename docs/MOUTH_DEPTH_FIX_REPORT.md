# Flork 嘴部几何深度修复报告 (Mouth Depth Fix Report)

> **基准分支**：`fix/flork-mouth-geometry-v4`  
> **修复类型**：嘴部几何深度与 Head Opening 统一引擎重构  
> **规范依据**：`references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png`  
> **核心公理**：`Mouth = Head Opening`（嘴是头部右侧轮廓切出的实体缺口）

---

## 1. 本轮修了什么

1. **统一重构深嘴腔生成引擎**：
   - 彻底废除旧版各表情硬编码散写浅 V 型折线的做法；
   - 抽出统一的深嘴腔几何 helper `draw_open_mouth_expression()`，具备精细的几何控制参数：
     - `inner_tip_x`：嘴腔最深内切点横坐标（核心深度参数）
     - `notch_top_y`：缺口上缘纵坐标
     - `notch_mid_y`：缺口内角中心纵坐标
     - `notch_bottom_y`：缺口下缘与下颌下沉纵坐标
     - `upper_lip_entry`：上唇檐前端入口坐标
     - `lower_jaw_exit`：下颌外角出口坐标
     - `corner_r` / `round_cavity`：内嘴角平滑 C/U 型圆弧转折与圆润嘴腔轮廓
     - `has_tongue`：舌头从嘴腔内部深处自然向外探出逻辑
     - `clear_eyes`：表情神态眼部自适应重定位机制
2. **深度分级校正**：
   - 将所有 open-mouth 表情严格校正至用户指定的深度层级区间；
   - 重点将 `yelling`（大喊表情）由小楔形缺口重做为具有深度冲击力的大嘴腔，使其最深内切点与待机闭嘴长横口缝左端形成一致的深度感；
   - 同步校正 `talking`、`laughing`、`shocked`、`confused` 等全部张嘴表情；原 `focus_lick` 吐舌版本经用户反馈不自然已弃用，替换为闭嘴微笑表情 `focus_smile`（保留 `focus_lick` 兼容别名输出闭嘴微笑，不再含舌头）。
3. **交付验收可视化物料**：
   - 重新生成并覆盖全图集 `FLORK_EXPRESSION_ATLAS.png`（同步覆盖 3 处引用路径）；
   - 新增嘴部深度对比图 `docs/FLORK_MOUTH_DEPTH_COMPARISON.png`，标注数值与基准刻度；
   - 补充完善单元测试套件 `tests/test_flork_mouth_v4.py`，增加深度单调递进验证。

---

## 2. 为什么之前不合格

1. **旧版几何本质仍为浅 V 型楔口**：
   - 旧版 `yelling` 几何采用 `(117, 40) -> (94, 47) -> (111, 56)` 单一折线；
   - 头部最右侧基准约在 `x=118`，内切点只到 `x=94`，内切深度仅为 23px；
   - 嘴部缺乏饱满的内嘴角圆弧与下颌下沉，视觉上仅是在面部前沿撬开的一个小缺口，无法表达“大喊咆哮”的张力。
2. **未达到与闭嘴口缝深度相当的要求**：
   - Flork 在 160×160 待机基准中，闭嘴口缝为长横线 `y=47, x ∈ [66, 118]`，左端深达 `x=66`；
   - 用户明确要求：“Flork 的嘴张得还是不够大，起码大喊表情里张嘴的深度，要跟平常闭嘴时嘴上那条线差不多深”；
   - 旧版 `x=94` 距离 `x=66` 相差 28px，视觉深度明显不足。

---

## 3. yelling（大喊表情）从多少改到了多少

| 属性 | 旧版数值 | 本轮修正数值 | 变化说明 |
| :--- | :--- | :--- | :--- |
| **最深内切点 (`inner_tip_x`)** | **`x = 94.0`** | **`x = 70.0`** | **向头部内部深切 24px**，与闭嘴长横口缝左端 (`x≈66`) 视觉深度完全呼应 |
| **内切深度 (从右边缘 x=118 计算)** | 23 px | **48 px** | **深度提升超过 108%**，形成真正大张嘴 |
| **下颌下沉 (`notch_bottom_y`)** | `y = 56.0` | **`y = 60.0`** | 下颌显著下沉 4px，形成坚实下巴底面 |
| **内嘴角转折** | 尖锐尖角折点 | **C/U 弧圆弧 (`corner_r = 6.2`)** | 消除尖锐 V 嘴，呈现圆润袜子风格深嘴腔 |
| **双眼位置** | `(78, 40)` 挤压 | **`(76, 34)` & `(101, 33)`** | 配合仰头大喊神态抬升，保持 tiny 黑豆眼并与上唇留出安全肉厚 |
| **下颌与右臂连接** | 旧线残缺/挤压 | **下巴 `(111, 60)` 垂直顺接颈部 + 右肩自然接出** | 避免右臂穿入嘴腔，且与原身体右轮廓无断线 |

---

## 4. 其它 open-mouth 表情分别调整到了什么深度

以 160×160 正式基准图为准（头右缘 `x ≈ 118`），各表情最新深度及几何参数如下：

| 表情 ID | 表情名称 | 最深内切点 (`inner_tip_x`) | 内切深度 (`118 - x`) | 开口高度 (`notch_top_y`..`bottom_y`) | 深度层级说明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `neutral_closed` | 闭嘴待机 (基准) | `slit left x ≈ 66.0` | `52 px` (闭嘴口缝长) | 闭合口缝 (`y=47`) | 深度基准线 (`x∈[66, 118]`) |
| `yelling` | 大喊 / 咆哮 | **`x = 70.0`** | **`48 px`** | `y = 38..60` (高 22px) | **★ 最深咆哮（接近闭嘴线深度）** |
| `shocked` | 震惊大嘴 | **`x = 78.0`** | **`40 px`** | `y = 39..58` (高 19px) | 极度震惊大张口 |
| `laughing` | 开怀大笑 | **`x = 83.0`** | **`35 px`** | `y = 40..57` (高 17px) | 开阔大笑腔体，搭配 `><` 眼 |
| `crying` | 大哭喷泪 | **`x = 84.0`** | **`34 px`** | `y = 42..57` (高 15px) | 悲伤下挂张口，泪水沿脸侧避开嘴腔 |
| `talking` | 说话开口 | **`x = 88.0`** | **`30 px`** | `y = 43..54` (高 11px) | 适度自然张嘴说话 |
| `happy` | 欣喜开口 | **`x = 90.0`** | **`28 px`** | `y = 43..53` (高 10px) | 欢喜微张口 |
| `focus_smile`（原 `focus_lick` 已弃用） | 专注闭嘴微笑 | 闭嘴类 (`slit x≈67`) | 闭合微弧 | 闭合（不张口） | 替代不自然的吐舌版，微弯闭合嘴线零舌头（`focus_lick` 别名同输出） |
| `smug` | 自信得意 | **`x = 94.0`** | **`24 px`** | `y = 43..52` (高 9px) | 微翘自信开口 |
| `worried` | 担忧下凹 | **`x = 95.0`** | **`23 px`** | `y = 45..53` (高 8px) | 下垂忧虑小张口 |
| `confused` | 困惑微张 | **`x = 98.0`** | **`20 px`** | `y = 44..51` (高 7px) | 微小困惑开口，头顶问号 |

> **深度梯度结论**：  
> `yelling (70)` < `shocked (78)` < `laughing (83)` < `talking (88)` < `confused (98)`。  
> 深度递进单调、梯度明确，所有测试用例已全部自动化校验通过。

---

## 5. 当轮（嘴部深度阶段）是否尚未重绘 V3 全套动画

**当轮（2026-11-16 嘴部深度专项验收阶段）尚未重绘。**

> **后续完结注记（2026-11-18）**：在嘴部深度方案通过人工验收后，已于同一分支 `fix/flork-mouth-geometry-v4` 后续提交（`9c48550`、`b7424bf`）完成了 Stone Cutting V3 受影响帧更新、6 层 Z-Order 视觉收尾、`focus_lick` → `focus_smile` 替换，并经 PR #1（`0819603`）合入 `main` 正式冻结。当前 V3 最终状态为 **`FROZEN / ACCEPTED / MAIN`**，最新验收依据请见 [`docs/STONE_CUTTING_V3_VISUAL_QA_REPORT.md`](STONE_CUTTING_V3_VISUAL_QA_REPORT.md) 与 [`docs/animation/FROZEN_ANIMATION_BASELINES.md`](animation/FROZEN_ANIMATION_BASELINES.md)。

当轮严格遵循的阶段约束记录（历史档案）：
- 只聚焦修嘴型生成器与生成验收对比图；
- 当轮未覆盖已有 V2/V3 动画帧，未全量重跑 `build_stone_cutting_v3.py`；
- 未改动正式冻结基线与 `project.godot`。

---

## 6. 交付物清单

1. **修改源码**：
   - `tools/build_flork_expression_atlas.py`（重构为统一深嘴腔 helper，深度参数严格校正）
   - `tools/flork_mouth_v4.py`（支持深嘴腔 A/B/C 变体与公共生成接口）
   - `tests/test_flork_mouth_v4.py`（新增嘴部深度层级单调递进回归测试，全部通过）
2. **新增工具与验收图**：
   - `tools/build_mouth_depth_comparison.py`（验收对比图生成工具）
   - `docs/FLORK_MOUTH_DEPTH_COMPARISON.png`（5 个关键表情横向并排、数值标注与深度标尺对照图）
3. **重新生成并覆盖的图集**：
   - `docs/FLORK_EXPRESSION_ATLAS.png`
   - `references/character/flork/FLORK_EXPRESSION_ATLAS.png`
   - `docs/screenshots/v3/FLORK_EXPRESSION_ATLAS.png`
4. **报告文件**：
   - `docs/MOUTH_DEPTH_FIX_REPORT.md`
