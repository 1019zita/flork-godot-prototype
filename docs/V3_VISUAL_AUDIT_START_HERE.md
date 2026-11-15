# Flork V3 逐帧动画视觉审计与绘制源码审查入口

> **状态标记：** `WIP / Pending Visual Audit`  
> **审计范围：** V3 系列动画帧（56 帧主干 + 10 组展示分支各 12 帧 + 12 帧回位，共 188 帧）及绘制脚本 `tools/build_stone_cutting_v3.py`、`tools/build_flork_expression_atlas.py`。  
> **对比参考：** V2 系列（稳定参考版本，`tools/build_stone_cutting_v2.py`，`assets/animations/stone_cutting_v2_*/`）。

---

## 一、核心审查入口索引

| 审查对象 | 对应源码 / 资源路径 | 帧数 / 规格 | 说明 |
|---|---|---|---|
| **V3 生成流水线主干** | [`tools/build_stone_cutting_v3.py`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/tools/build_stone_cutting_v3.py) | 915 行 | 负责渲染 `v3_base`、10 组展示分支及 `v3_return` |
| **V3 表情 Atlas 生成器** | [`tools/build_flork_expression_atlas.py`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/tools/build_flork_expression_atlas.py) | 513 行 | 负责根据权威表情逻辑生成 160×160 表情层 |
| **权威表情逻辑图** | [`references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png) | 1.43 MB | 官方嘴部与五官逻辑规范（SHA-256 校验核对一致） |
| **Flork 矢量母版** | [`references/character/flork/flork.svg`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/references/character/flork/flork.svg) | 4,669 字节 | 原始圆润火柴人母版 |
| **V3 切石主干动作** | `assets/animations/stone_cutting_v3_base/` | 56 帧 | 抬石、抱石、下刀、火花等序列 |
| **V3 10 组展示分支** | `assets/animations/stone_cutting_v3_showcase_*/` | 各 12 帧 | 包含 cracked_mixed, deep_oldmine, dud_plain, icy_slice, imperial_round 等 |
| **V3 回位衔接动作** | `assets/animations/stone_cutting_v3_return/` | 12 帧 | 收刀归位序列 |
| **V2 稳定参考版本** | [`tools/build_stone_cutting_v2.py`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/tools/build_stone_cutting_v2.py) | 74 帧总计 | 已验收通过的稳定分支，作为动态与层级比对基准 |

---

## 二、当前已知视觉缺陷与待审查重点清单

在后续开展独立视觉审计时，需针对以下四个维度进行专项排查：

### 1. 嘴部物理结构与表情逻辑
- **比对基准：** `references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png`。
- **问题排查：**
  - V3 在张嘴、专注舔唇（`focus_lick`）及惊讶表情转换时，嘴部连线与黑色硬描边（3px）是否存在像素破损或错位。
  - 舌头粉红区域（#FB7185 / #E11D48）的锚点与头部旋转时的相对位置是否稳定。

### 2. 人物比例与身体姿态连续性
- **规格基准：** **C-strict 160×160 规格，3px 纯黑外轮廓硬描边**。
- **问题排查：**
  - 在第 15~35 帧抱石与下刀过程中，身体的蹲伏（`crouch_y`）和倾角（`tilt_deg`）计算是否存在帧间突变（抖动感）。
  - 双手手部（2px 三指）与原石边缘接触时，是否有手指缺失或漂移现象。

### 3. 空间层级（Z-Order）与遮挡逻辑
- **问题排查：**
  - 木桌（`scene_table_wood.png`）、桌布、切石机（`prop_stone_cutter.png`）、原石与 Flork 手臂的前后遮挡顺序。
  - 特效层（石粉尘 `fx_stone_dust.png`、绿色火花 `fx_green_sparkle.png`）在下刀瞬间是否正确覆盖在刀刃与石料交界处，是否存在穿模。

### 4. 帧间连续性与时间轴权重
- **问题排查：**
  - 各帧时长（`duration_ms`）设置是否合理，快慢节奏是否符合真实切石的“蓄力-快速下刀-持续摩擦-收刀展示”物理手感。
  - 展示分支（Showcase）切石完成后的石料与气泡对话框（`dialogue_bubbles`）弹出是否自然。

---

## 三、环境与生成依赖备忘

- **Python 依赖：** 见 `tools/requirements.txt`（Pillow, numpy, scipy）。
- **已知路径限制：** 当前脚本仍写死 Windows 本地路径 `ROOT = Path(r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype")` 与系统字体 `C:\Windows\Fonts\msyh.ttc`。
- **重要准则：** 审计阶段仅记录与分析问题，**严禁未经指令直接重新生成覆盖现存动画帧**。
