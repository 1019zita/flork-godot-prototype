# Flork 像素桌宠 · 正式基线冻结报告（FLORK_BASELINE_2026-11-12）

> **基线标识**：`FLORK_BASELINE_2026-11-12`  
> **所属阶段**：Phase A2 —— Final Asset & Engine Baseline Freeze  
> **工程根目录**：[`Flork-Godot-Prototype`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype)  
> **独立只读备份快照**：[`FLORK_BASELINE_2026-11-12`](file:///C:/Users/ASUS/Desktop/FLORK_BASELINE_2026-11-12)  
> **校验清单索引**：[`baselines/FLORK_BASELINE_2026-11-12/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/baselines/FLORK_BASELINE_2026-11-12)

---

## 一、冻结结论与引擎环境声明

本报告确认：经过 Phase G0、Phase G2、Phase A0 与 Phase A1.5 全流程验收后，Flork 桌面宠物独立 Godot 工程的**正式角色标准、像素素材库、位图字体系统、现有 4 组动画序列与 Godot 底层运行时**已全面完成标准化同步与基线冻结。

| 核验维度 | 当前正式冻结版本 / 数值 | 验证依据 |
| --- | --- | --- |
| **Godot 引擎版本** | `Godot Engine v4.7.2.stable.official.ed1daf0bf` | [`project.godot`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/project.godot) + headless `--import` |
| **渲染与窗口配置** | `480 × 280` 逻辑窗口，`borderless`、`always_on_top`、`transparent`、`no_focus`、`per_pixel_transparency/allowed=true`、`compress/mode=0`（无损）、`mipmaps/generate=false`、`default_texture_filter=0`（Nearest） | [`project.godot`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/project.godot#L1-L41) |
| **角色定稿版本** | **Phase A1.5 `C-SVG 160×160` 严格重绘定稿版**（`version_C_strict_svg_160`，`7` 张标准基准姿） | [`flork_locked_idle.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/characters/locked/flork_locked_idle.png) · [`flork_character_lock_sheet.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/reference_sheets/flork_character_lock_sheet.png) |
| **字体系统版本** | **Phase A1.5 统一像素位图字体库**（`FONT_A: display_6x8` + `FONT_B: ui_5x7`，45 标准字符全覆盖） | [`PIXEL_FONT_GUIDE.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/fonts/PIXEL_FONT_GUIDE.md) · [`pixel_font.py`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/tools/pixel_font.py) |
| **冻结文件总量** | **`207` 个受控核心文件**（其中 `184` 张资产 PNG 全部通过 Godot 无损 `.import` 校验；`95` 张 Phase A1.5/特效/角色 PNG 通过 `alpha ∈ {0, 255}` 严格硬透明校验） | [`SHA256_PNG_MANIFEST.json`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/baselines/FLORK_BASELINE_2026-11-12/SHA256_PNG_MANIFEST.json) |

---

## 二、正式冻结核心模块清单

### 1. Flork 正式主体形象（唯一视觉标准）

存放目录：[`assets/characters/locked/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/characters/locked)（`7` 张 `160 × 160 px` 硬透明 PNG），视觉对照表见 [`flork_character_lock_sheet.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/reference_sheets/flork_character_lock_sheet.png)。

必须无条件保持冻结的造型法则（源自 [`FLORK_CHARACTER_LOCK.md`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/docs/FLORK_CHARACTER_LOCK.md)）：
- **视角与头身比**：3/4 面向右前方，`Idle` 实体占位 `107 × 122 px`（`bbox = (28, 23, 134, 144)`），所有正常站立与浅蹲姿脚底锁死在 **`foot_y = 144`**。
- **外轮廓与线条体系**：主描边唯一使用 `#18181B`（`24, 24, 27, 255`），零抗锯齿（`alpha ∈ {0, 255}`）；在 `160 × 160` 母版下主轮廓为 **`3 px` 离散厚实描边**，双臂/双腿为 `3 px` 圆笔，三指分叉手部与闭眼/笑眼弧线为 **`2 px`**，中性平直口缝为 **`3 px` 等高横条**。
- **嘴部前凸与躯干结构**：紧凑前额唇檐台阶 + 向左延展修长横嘴；顶部略扁圆拱 + 斜溜背弧 + 微梯形直落右侧体壁；严禁圆鼓成椭圆蛋球或拉长成鸭嘴/鸟喙。
- **五官与特殊专注态**：`5 × 5 px` 去四角圆润大豆眼；专注舔唇表情（[`flork_locked_focus_lick.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/characters/locked/flork_locked_focus_lick.png)）左眼闭合眯起、右眼保持睁眼盯紧目标，粉色舌体（`#FB7185` / `#E11D48`）自左侧嘴角斜向左上伸出且与左轮廓线留出白色脸颊间隙。
- **缩放连通域下限**：按桌面比例 `0.557x`（实体高约 `68 px`）最近邻缩放时，全轮廓须保持 **`3` 个完整闭合连通域**（主体 + 左眼 + 右眼），零断线。
- **旧版兼容隔离说明**：[`assets/characters/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/characters) 根目录保留了 `6` 张 Phase G0 历史 `96 × 96` 角色参考图，仅作历史兼容审计，**后续全部新动作禁止回退至 `96 × 96` / `1 px` 细线体系**。

### 2. 像素素材库统计（184 张资产 PNG 全量就位）

| 目录分类 | 文件数 | PNG 数 | 规格与冻结状态 |
| --- | :---: | :---: | --- |
| [`assets/characters/locked/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/characters/locked) | 7 | 7 | Phase A1.5 `160×160` 硬透明定稿基准姿（**唯一角色标准**） |
| [`assets/characters/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/characters)（根目录） | 6 | 6 | 历史 `96×96` 参考姿（只读保留，不再用于新增动作主绘制） |
| [`assets/gems/rough_stones/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/gems/rough_stones) | 22 | 22 | 原石完整/开窗/半切/全切/碎屑，严格硬透明（`24×20` ~ `48×32`） |
| [`assets/gems/processed_stones/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/gems/processed_stones) | 11 | 11 | 切块、明料、牌坯、棱柱、飘花冰种，严格硬透明（`26×24` ~ `38×24`） |
| [`assets/gems/finished_products/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/gems/finished_products) | 16 | 16 | 手镯、吊坠玉牌、蛋面手串戒指、瑞兽/翠玉白菜/底座摆件，硬透明（`24×34` ~ `38×38`） |
| [`assets/gems/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/gems)（根目录） | 13 | 13 | Phase G0 旧版玉石兼容资产（含 8 张带软透光泽的历史图，只读兼容） |
| [`assets/props/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/props) | 14 | 14 | 围裙、电子秤、手电、蒲扇、托盘、放大镜、记号笔整/身/帽、收款牌、小木凳、喷水壶、切石机、手套 |
| [`assets/scene/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/scene) | 5 | 5 | 裸木桌、灰桌布、垂坠桌布、桌旗桌布、完整摊位桌 |
| [`assets/effects/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/effects) | 4 | 4 | 乌云、绿光闪烁、石粉碎屑、紧张汗滴（均严格硬透明） |
| [`assets/signs/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/signs) | 8 | 8 | Phase A1.5 重做/新增木牌与经营告示牌，严格硬透明（`68×36` ~ `114×54`） |
| [`assets/signs/labels/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/signs/labels) | 10 | 10 | 价格牌、品级牌与状态角标，严格硬透明（`29×13` ~ `71×13`） |
| [`assets/dialogue_bubbles/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/dialogue_bubbles) | 10 | 10 | Phase A1.5 重做对话气泡，严格硬透明（`52×29` ~ `87×31`） |
| [`assets/fonts/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/fonts) | 2 | 1 | [`PIXEL_FONT_ATLAS.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/fonts/PIXEL_FONT_ATLAS.png) (`1480×1080`) + [`PIXEL_FONT_GUIDE.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/fonts/PIXEL_FONT_GUIDE.md) |
| [`assets/animations/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations)（4 个已验收动作） | 65 | 57 | 见第三节明细（4 个 `manifest.json`、56 帧画面、`stone_cutting_sheet.png/json`、`timeline.json`、2 份 GIF） |

### 3. 统一像素字体系统（`tools/pixel_font.py`）

- 核心渲染器已内置到工程工具目录：[`tools/pixel_font.py`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/tools/pixel_font.py)。
- 标准字符集 `REQUIRED_CHARSET` 共 **45 个字符**：`A–Z`、`0–9`、`! ? . , : ; - + /` 与空格。
- 两套正式点阵字库：
  - `FONT_A`（`display_6x8`）：`8 px` 高粗体标题字（字宽 `2–7 px`，字距 `1 px`，行间距 `3 px`）。
  - `FONT_B`（`ui_5x7`）：`7 px` 高硬边正文字（字宽 `2–5 px`，字距 `1 px`，行间距 `2 px`）。
- 强制禁止再通过手工逐像素拼字母；凡需渲染文字资产，一律调用 `draw_text()` / `render_text_bitmap()` 并先通过 `measure_line()` 做宽边防裁切校核。

---

## 三、已冻结动画清单与运行机制基线

当前 [`assets/animations/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations) 仅包含且必须原封冻结以下 **4 个** 正式注册动画（共 **56** 个播放帧，串联循环总定义时长 `11,200 ms`）：

| 动画 ID | 模式 (`playback_mode`) | 优先级 (`priority`) | 可打断 | 帧数 | 总时长 | 结束跳转 (`on_complete`) | 触发方式 / 备注 | 画布 → 逻辑窗口 |
| --- | --- | :---: | :---: | :---: | :---: | --- | --- | --- |
| `idle` | `loop` | `0` | `true` | `10` | `3,100 ms` | `""`（循环） | `default`，`order=0`，HUD 可见；含 `F01–F10` 眨眼呼吸 | `240×140` → `480×280` |
| `stone_cutting` | `one_shot` | `10` | `false` | `35` | `5,475 ms` | `stone_showcase` | `click_or_hotkey (Space)`，`order=10`，HUD 可见；对应 `F01–F35` | `240×140` → `480×280` |
| `stone_showcase` | `one_shot` | `10` | `false` | `5` | `1,775 ms` | `stone_cutting_return` | `chain`，HUD 隐藏；复用 `../stone_cutting/frames/frame_36..40.png` | `240×140` → `480×280` |
| `stone_cutting_return` | `one_shot` | `10` | `false` | `6` | `850 ms` | `idle` | `chain`，HUD 隐藏；`F001–F006` 収机回位过渡 | `240×140` → `480×280` |

> **兼容约束提示**：现有 `stone_cutting`（`F01–F35` + `stone_showcase` `F36–F40`）与 `idle` / `stone_cutting_return` 属于 Phase G0/G2 实机已验收基线，已通过 SHA-256 锁定，**不得改写、覆盖或删除其任何帧与 `manifest.json`**。

---

## 四、Godot 工程目录树（冻结态总览）

```text
C:/Users/ASUS/Desktop/Flork-Godot-Prototype/
├── project.godot                     # 窗口、透明、无损纹理过滤与入口主场景配置 [FROZEN]
├── scenes/
│   ├── main.tscn                     # 桌宠主视口、SubViewport 容器与测试 HUD [FROZEN]
│   └── pet_scene.tscn                # 角色主体节点树（AnimatedSprite2D + 双控制器） [FROZEN]
├── scripts/
│   ├── animation_registry.gd         # 多目录 manifest.json 扫描、校验、SpriteFrames 编译 [FROZEN]
│   ├── animation_controller.gd       # 状态机、优先级抢占、one_shot/loop/hold/sequence 驱动 [FROZEN]
│   ├── interaction_controller.gd     # 多边形凸包烘焙、Win32/轮廓像素级鼠标穿透、左键拖拽/触发 [FROZEN]
│   └── pet_window.gd                 # Win32 WS_EX_TOPMOST/无焦点/右键菜单/热重载/HUD 交互 [FROZEN]
├── resources/animations/
│   └── stone_cutting_frames.tres     # 切石烘焙 SpriteFrames 资源缓存 [FROZEN]
├── assets/
│   ├── animations/                   # 仅含 idle / stone_cutting / stone_showcase / stone_cutting_return [FROZEN]
│   │                                 # 【EXTENSIBLE】：后续新增动作组按独立子目录注册放入此处
│   ├── characters/                   # locked/ (7 标准母版) + 6 历史参考 [FROZEN]
│   ├── gems/                         # rough_stones(22) + processed_stones(11) + finished_products(16) + legacy(13) [FROZEN]
│   ├── props/                        # 14 经营与桌面道具 [FROZEN]
│   ├── scene/                        # 5 张桌面/桌布切片 [FROZEN]
│   ├── effects/                      # 4 种像素特效素材 [FROZEN]
│   ├── signs/                        # 8 张主牌 + labels/(10 价签角标) [FROZEN]
│   ├── dialogue_bubbles/             # 10 张标准气泡 [FROZEN]
│   └── fonts/                        # PIXEL_FONT_ATLAS.png + PIXEL_FONT_GUIDE.md [FROZEN]
├── tools/
│   ├── pixel_font.py                 # 统一位图渲染库 [FROZEN]
│   ├── sync_baseline_assets.py       # 资产同步审计脚本 [FROZEN]
│   └── verify_baseline.py            # 基线 SHA-256、PNG 硬透明、字体、manifest 与归档一键校验器
├── baselines/
│   ├── .gdignore                     # 禁止 Godot 导入基线清单 JSON
│   └── FLORK_BASELINE_2026-11-12/    # SHA256_PNG_MANIFEST.json / CHECKSUMS.sha256 / ANIMATION_MANIFEST_CHECKLIST.json / BASELINE_SUMMARY.json
└── docs/
    ├── FLORK_BASELINE_FREEZE_REPORT.md   # 本冻结报告
    ├── ACTION_GROUP_AUTHORING_GUIDE.md   # 新动作组制作与接入唯一操作手册
    ├── ANIMATION_ASSET_REFERENCE.md      # 全量可调用像素资产参数速查手册
    ├── NEW_SESSION_HANDOFF.md            # 新会话直接开工引导交接书
    ├── ANIMATION_MANIFEST_SCHEMA.md      # Manifest Schema 协议规范
    ├── ANIMATION_PIPELINE.md             # 渲染管线说明
    ├── ENVIRONMENT_AND_REFERENCE_AUDIT.md# Godot 环境审计记录
    ├── IDLE_ANIMATION_REPORT.md          # Idle 动作验收记录
    ├── reference_sheets/                 # .gdignore 保护的角色/玉石/文字视觉参考展板
    └── screenshots/                      # .gdignore 保护的实机测试截图输出目录
```

---

## 五、版本保护机制与防回退核验方法

由于 `Flork-Godot-Prototype` 当前为独立工作目录（非 Git 仓库），基线冻结采用**双份 SHA-256 清单 + 桌面只读镜像快照 + 自动化回归验签脚本**构成防回退护城河：

1. **项目内基线清单**：[`baselines/FLORK_BASELINE_2026-11-12/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/baselines/FLORK_BASELINE_2026-11-12) 存放全量 `207` 个受控文件的 `SHA-256`（`CHECKSUMS.sha256` 与 `SHA256_PNG_MANIFEST.json`）、`4` 组动画逐帧与时长校验单（`ANIMATION_MANIFEST_CHECKLIST.json`）及全局汇总（`BASELINE_SUMMARY.json`）。
2. **独立外部只读存档镜像**：完整项目非缓存副本已归档至 [`C:\Users\ASUS\Desktop\FLORK_BASELINE_2026-11-12`](file:///C:/Users/ASUS/Desktop/FLORK_BASELINE_2026-11-12)，包含全部源码、资产与校验基线；若后续工作区误改任意冻结资产，可直接由该镜像按路径对比恢复。
3. **一键防漂移巡检命令**：任何后续会话在改动前、新增动作组后或交付验收前，均须执行：
   ```powershell
   python C:\Users\ASUS\Desktop\Flork-Godot-Prototype\tools\verify_baseline.py
   ```
   校验器将核对全部 `207` 个冻结文件 SHA-256 与桌面归档一致性、184 张 PNG 的损毁校验与 Godot 无损 `.import` 状态、`95` 张硬透明图 `alpha ∈ {0, 255}`、`45` 个位图字体字形以及现有 `4` 个基础动画框架完整度。

---

## 六、冻结边界 vs 可扩展边界

| 分类 | 明确包含范围 | 修改策略 |
| --- | --- | --- |
| **【严格冻结，禁止改动】** | `assets/characters/locked/`、`assets/gems/{rough_stones,processed_stones,finished_products}/`、`assets/signs/`、`assets/dialogue_bubbles/`、`assets/fonts/`、`assets/props/`、`assets/scene/`、`assets/effects/`、`assets/animations/{idle,stone_cutting,stone_showcase,stone_cutting_return}/`、`scripts/*.gd`、`scenes/*.tscn`、`project.godot`、`tools/pixel_font.py` | **禁止重绘、重压缩、覆盖、删减帧或修改既有坐标与代码架构**；发现缺失只许从冻结镜像恢复。 |
| **【唯一允许扩展区】** | `assets/animations/<new_action_id>/`（未来新动作组目录及其 `manifest.json`、`frames/`、`timeline.json`） | 按 [`ACTION_GROUP_AUTHORING_GUIDE.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/ACTION_GROUP_AUTHORING_GUIDE.md) 生产并自动注册接入；新增后现有 4 组动画仍必须保持原样与零冲突。 |

> 说明：对未来计划目录（如 `greet_customer/`、`jade_polishing/`、`stone_inspection/`、`celebrate_sale/`、`cleaning_stall/`）在本阶段**仅作规划记录**，磁盘上暂未创建任何空文件夹或占位帧。
