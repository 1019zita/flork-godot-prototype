# 新会话无缝交接指引（NEW SESSION HANDOFF）

> **致下一位接入工作的 Agent**：  
> 本交接书用于帮你跳过一切历史调研与返工弯路，从 `0` 秒起即站在已完成验证的 **`FLORK_BASELINE_2026-11-12`** 基线上开展动作生产。

---

## 一、已完成且不再重复的阶段成果

截至当前基线，以下基础设施、艺术风格与工具链建设**已全部通过人工验收并正式冻结**：
1. **桌面运行基座（Phase G0 & G2）**：Godot `4.7.2.stable.official.ed1daf0bf` 透明无边框置顶 Windows 桌宠、像素级轮廓穿透、零代码自动动画注册表 [`AnimationRegistry`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_registry.gd)、通用动作状态机 [`FlorkAnimationController`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_controller.gd)、以及 4 组基准动画（`idle` / `stone_cutting` / `stone_showcase` / `stone_cutting_return` 共 56 帧）均已实机验收集成。
2. **正式主体定稿（Phase A0 & A1.5）**：已对比选型并严格锁定 **`C-SVG 160×160 / 3px` 粗线重绘版 Flork**（[`assets/characters/locked/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/characters/locked) 7 姿）。
3. **玉石与摊位资产库扩充（Phase A1.5）**：`22` 件原石演变链 + `11` 件半成品 + `16` 件成品珠宝摆件 + `14` 件经营道具 + `5` 张桌体切片 + `4` 种硬透明特效已全面规范对齐。
4. **统一像素文字系统（Phase A1.5）**：`tools/pixel_font.py`（45 字形双字库）与重制的 `8` 张主牌、`10` 张价签、`10` 张气泡已就位，彻底根治截断与手工拼字乱码。

> **重要工作指令**：**不要再去重新调研 Godot 方案、不要重新设计 Flork 主体比例、不要回头反复重建基础物料库或重构引擎代码。** 你的核心任务就是直接依托本基线，稳步、高质量地**批量生产新的动作组**！

---

## 二、开工前必读文档顺序（按序阅读，约 3 分钟）

1. [`FLORK_BASELINE_FREEZE_REPORT.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/FLORK_BASELINE_FREEZE_REPORT.md) —— 掌握基线边界、冻结资产范围与防漂移机制。
2. [`ACTION_GROUP_AUTHORING_GUIDE.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/ACTION_GROUP_AUTHORING_GUIDE.md) —— 掌握新动作 5 步生产流程、画布兼容性、10 层遮挡、`manifest.json` 模板与 QA 门禁。
3. [`ANIMATION_ASSET_REFERENCE.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/ANIMATION_ASSET_REFERENCE.md) —— 速查所有 `127` 张可复用原石/玉石/道具/牌子/气泡/特效尺寸与搭配规则。
4. [`ANIMATION_MANIFEST_SCHEMA.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/ANIMATION_MANIFEST_SCHEMA.md) —— 核查注册表字段定义、碰撞体生成及 Fail-Fast 报错条件。
5. **视觉定稿参照（直观必看）**：[`flork_character_lock_sheet.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/reference_sheets/flork_character_lock_sheet.png)、[`docs/reference_sheets/gems/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/reference_sheets/gems)、[`docs/reference_sheets/text/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/reference_sheets/text)。

---

## 三、绝不能触碰的红线约束

1. **禁止修改现有正式资产与底代码**：不得篡改 `assets/characters/locked/`、`assets/gems/`、`assets/signs/`、`assets/dialogue_bubbles/`、`assets/fonts/`、`scripts/*.gd`、`scenes/*.tscn`、`project.godot` 及现有 `idle` / `stone_cutting` / `stone_showcase` / `stone_cutting_return` 文件夹中的任意字节。
2. **禁止画风回退或形变**：新动作主角造型必须严格对标 `flork_locked_*.png` 的 `C-SVG` 头身比例、唇檐小台阶、3px 厚实感（或等比放大画布下的清晰连通闭合框），**禁止回退旧 `96×96 / 1px` 细线**，亦禁止鼓肚与长鸭嘴。
3. **禁止偷工减料的水帧方式**：不得用静态图整图平移/旋转/缩放冒充补帧，不得出现无合理过程的手部瞬移、穿模或悬浮放置。
4. **禁止手拼字母像素点**：新增牌面、气泡或角标文本一律调用 [`tools/pixel_font.py`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/tools/pixel_font.py)。
5. **禁止改写外部关联项目**：所有工作限在 [`Flork-Godot-Prototype`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype) 推进，严禁触碰正式 Tauri 工程或 [`C:\Users\ASUS\Desktop\FLORK_BASELINE_2026-11-12`](file:///C:/Users/ASUS/Desktop/FLORK_BASELINE_2026-11-12) 只读冻结镜像。

---

## 四、新会话建议推进的下一批动作组路线

> 下列目录名称**目前尚未在磁盘创建**（零空目录污染），请按实际任务每次逐个设计与交付：

| 推荐批次 | 建议 `action_id` | 动作剧本核心看点 | 推荐核心调用资产 | 推荐模式 |
| :---: | --- | --- | --- | --- |
| **1** | `stone_inspection` | 拿手电 + 放大镜低头细照灰皮开窗石，露专注舔唇 + 荧光微闪 | `flork_locked_focus_lick` + `prop_flashlight` + `prop_magnifier` + `win_small_peek` + `bubble_checking` + `fx_green_sparkle` | `one_shot` → `idle` |
| **2** | `jade_polishing` | 双手打磨椭圆牌坯/手镯，配合擦拭顿挫与表面通透增亮 | `proc_polished_oval_preform` + `prod_bangle_two_tone` + `fx_green_sparkle` | `one_shot` 或分段 `hold` |
| **3** | `greet_customer` | 摇动蒲扇并举手微笑迎客，摊位招牌 `OPEN!` 呼应 | `flork_locked_smile` + `prop_hand_fan` + `sign_open` | `one_shot` → `idle` |
| **4** | `celebrate_sale` | 收款牌与翡翠成交后双手举宝微笑+亮星庆祝 | `flork_locked_hold_gem` + `prop_payment_sign` + `bubble_sold` + `tag_plus_100` + `fx_green_sparkle` | `one_shot` → `idle` |
| **5** | `cleaning_stall` | 戴手套清理切后碎石废渣与桌布拍灰反馈 | `prop_work_glove` + `scrap_table_debris` + `fx_stone_dust` | `one_shot` → `idle` |

---

## 五、新动作完成后的标准核验清单

每当完成一组新动作并放入 `assets/animations/<action_id>/` 后，请按序确认：
1. 运行 Godot 导入：`Godot_v4.7.2-stable_win64_console.exe --path C:\Users\ASUS\Desktop\Flork-Godot-Prototype --headless --import --quit`（`0 ERROR`）。
2. 检查热键注册、HUD 动态新增按钮不溢出 `480×280` 视口、播放全过程 `0` 像素裁切及自然 `on_complete` 回位 `idle`。
3. 核查未破坏已有 4 组核心动作（`idle` / `stone_cutting` / `stone_showcase` / `stone_cutting_return`）及已冻结素材库文件。

---

## 六、一键复用开场指令（可直接复制开启新会话）

```text
请先阅读 C:\Users\ASUS\Desktop\Flork-Godot-Prototype\docs\FLORK_BASELINE_FREEZE_REPORT.md、
ACTION_GROUP_AUTHORING_GUIDE.md、ANIMATION_ASSET_REFERENCE.md 与 NEW_SESSION_HANDOFF.md，
并运行 python C:\Users\ASUS\Desktop\Flork-Godot-Prototype\tools\verify_baseline.py 确认 FLORK_BASELINE_2026-11-12 完整无误。
不要重新设计 Flork 主体、不要重构 Godot 底层代码、不要修改已有 4 组动画。
请基于当前冻结基线，开始制作下一组正式动作动画：<在此填写目标动作名与剧本要求，如 stone_inspection 鉴石观察>。
```
