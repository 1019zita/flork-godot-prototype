# Flork 像素桌宠 · 新动作组制作与接入操作指南（Authoring Guide）

> **适用阶段**：Phase G3+ / 批量动作组扩展期  
> **前置基线**：`FLORK_BASELINE_2026-11-12`（[`FLORK_BASELINE_FREEZE_REPORT.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/FLORK_BASELINE_FREEZE_REPORT.md)）  
> **阅读目标**：让任意新会话 Agent 无需重新研究底层或重构系统，直接依照本手册高质量产出符合冻结标准的新动作组并接入 Godot 自动注册系统。

---

## 一、生产铁律（动手画第一帧前必读）

1. **禁止篡改既有基线**：不得覆写 `idle`、`stone_cutting`、`stone_showcase`、`stone_cutting_return` 任意帧或 `manifest.json`；不得重绘或替换 [`assets/characters/locked/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/characters/locked)、[`assets/gems/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/gems)、[`assets/signs/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/signs)、[`assets/dialogue_bubbles/`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/dialogue_bubbles) 等已验收资产源图。
2. **禁止低成本水帧投机**：严禁对静态 PNG 做整图平移/旋转/缩放冒充补帧；严禁使用骨骼权重扭曲破坏像素线条；严禁在无合理过渡的情况下令道具瞬间凭空闪现或消失。
3. **坚持正统制作流派**：**“冻结角色视觉标准 + 引用标准像素零件 + 按关键帧与补间逐帧重绘 / 分层合成 + 非均匀时间轴 `manifest.json` 驱动”**。

---

## 二、标准画布与角色比例兼容规范

### 1. 逻辑展示尺寸与现有工程对齐

Godot 桌面宠物的目标视口与穿透基准为：
- **`logical_size = [480, 280]`**，`anchor = "bottom_center"`（所有新动作必须保持这两项不变，确保切换动作时桌宠在屏幕中不发生位置跳变或比例突兀变化）。
- 已有 4 组动画采用 `canvas_size = [240, 140]`（Godot [`AnimationRegistry`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_registry.gd) 根据 `logical_size / canvas_size` 自动计算 `2.0x` 最近邻缩放）。
- **扩展兼容性优势**：[`AnimationRegistry`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/scripts/animation_registry.gd) 按单个动画的 `manifest.json` 独立读取 `canvas_size` 并对齐到 `480 × 280` 逻辑窗口！
  - 若沿用 `240 × 140` 场景格栅以直接贴合 `scene_table_complete.png (128×72)`、`prop_*`、`gems/*`：场景中的 Flork 身高按 Phase A1.5 验证尺度（[`FLORK_CHARACTER_LOCK.md`](file:///c:/Users/ASUS/Desktop/flork/pixel_assets/docs/FLORK_CHARACTER_LOCK.md) `0.557x` → 实体高约 `68 px`，脚底位于 `Y_ground = 114`），必须**保留冻结版粗线特征与 `3` 个闭合连通域**（主体一体 + 左眼 + 右眼，零断线），严禁退回旧版 `96×96 / 1px` 弱轮廓细线！
  - 若需要完整展现 `160 × 160 / 3 px` 粗线全部精微手指与面部细节（尤其近景互动/特写表情），可将动作 `canvas_size` 设为 `[480, 280]`（`1:1` 对齐窗口像素，此时表格与静态零件均按整数 `2x` 最近邻放大融入 `2x` 场景），脚底基线按比例锁定在 `Y_ground = 228`。

> **核心底线**：无论选用 `[240, 140]` 还是 `[480, 280]`，`frames/*.png` 内每张图尺寸必须与该动作 `manifest.json` 的 `canvas_size` **严格全等**，且像素风格必须严格还原 [`flork_locked_idle.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/characters/locked/flork_locked_idle.png) 的头身比例、唇檐台阶、`#18181B` 饱满外框、5×5 大豆眼及纯白 `#FFFFFF` 主体。

---

## 三、物理空间、桌面支撑与遮挡层级规则

所有桌前常规经营类动作，严禁破坏已验证的 2.5D 摊位物理世界：

1. **坐标基准与地面/桌面锁定**（以标准 `240 × 140` 场景为例；若用 `480 × 280` 则坐标统一 `× 2`）：
   - **地面水平基线**：`Y_ground = 114`（长桌前腿、落地牌底座严密咬合此线；Flork 站立脚底同位于 `Y = 114`，下蹲仅弯曲重心不漂移脚底）。
   - **长桌固定锚点**：`scene_table_wood` 与 `scene_table_cloth_*` 基准左上角位于 `(76, 44)`（中心底足稳定不动，仅在重物落桌冲击帧允许整体下压 `1 px` 并于下一帧回弹）。
   - **桌面有效放置深度**：`Y ∈ [62, 76]`（后沿 `Y = 62`，前沿桌面厚边起点 `Y = 76`）。桌面静置原石/道具底边接触线必须落在此区间内，不得飘离桌板，亦不得穿过桌边挂空。
2. **标准 10 层 Z-Order 遮挡顺序**（由远到近合成，确保前后关系 100% 物理成立）：
   - `Layer 0`：后景地面与配饰（如小木凳 `prop_small_stool`）
   - `Layer 1`：桌后收纳位（未取出前的隐藏道具，被长桌后缘自然遮挡）
   - `Layer 2`：Flork 角色躯干、头部与五官
   - `Layer 3`：Flork 后伸手臂（向桌后拿物或后背支撑之手）
   - `Layer 4`：身前/胸前空中搬运中道具
   - `Layer 5`：场景长桌 `scene_table_wood` + 桌布（**遮挡角色下半身及桌后隐藏区**）
   - `Layer 6`：落座于桌面的稳固设备与装饰（如 `prop_stone_cutter`、`prop_digital_scale`、`prop_jade_tray`）
   - `Layer 7`：被操作目标原石 / 玉石成品（或随手抬起高于桌面的 `Layer 7.5`）
   - `Layer 8`：Flork 伸向桌面操作工具/握持玉石的前手臂与三指手掌（**手掌必须绘制在握持物或桌面前沿正确遮挡层级**）
   - `Layer 9`：视觉特效（碎屑 `fx_stone_dust`、高光 `fx_green_sparkle`、汗滴/乌云、`dialogue_bubbles/`）
   - `Layer 10`：最左侧前景独立地标木牌（如 `sign_browse_freely`）

3. **接触连续性、惯性与特效规范**：
   - **Hand-to-Prop Contact**：取放道具瞬间必须有“手接近 → 手指扣牢/托底接触 → 离桌位移 → 落桌松手回缩”4 步物理状态，严禁物体不随手同步位移。
   - **桌面震动与连锁惯性**：重物（切石机、大原石）落桌帧触发长桌与已放置小物（小珠、笔帽、标牌）同向 `1 px` 瞬时下压 + 下一帧微小弹跳后静定，表现重量感。
   - **硬透明零糊边**：所有新增或合成帧推荐保持硬边缘渲染规范；若使用 `effects/` 或光晕像素，同样不得产生脏灰外廓。
   - **表情连贯性**：使用 `locked/` 既定表情逻辑（`idle` / `smile` / `blink_half` / `blink_closed` / `focus_lick`），切勿自行另造畸形大嘴或歪眼。

---

## 四、文字类资产与工具调用铁律

若新动作需要包含新的桌面标牌、对话气泡或 UI 字标：
1. **优先复用已有 `28` 张定稿**：先查 [`ANIMATION_ASSET_REFERENCE.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/ANIMATION_ASSET_REFERENCE.md) 中 `signs/`（8 张）、`signs/labels/`（10 张）和 `dialogue_bubbles/`（10 张）。
2. **新增文字必须编程生成**：调用 [`tools/pixel_font.py`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/tools/pixel_font.py)，禁止手工画字母像素点：
   ```python
   import sys
   from pathlib import Path
   sys.path.insert(0, r"C:\Users\ASUS\Desktop\Flork-Godot-Prototype\tools")
   from pixel_font import FONT_A, FONT_B, draw_text, render_text_bitmap

   # 仅支持 A-Z, 0-9, ! ? . , : ; - + / 及空格
   text = "SOLD OUT!"
   tw, th = FONT_B.measure_line(text)
   assert tw + 12 <= container_inner_width, f"文字溢出容器宽度: {tw}"
   ```
3. 字距固定 `1 px`、不裁剪、不混用小写字母、纯整数坐标绘制，`alpha ∈ {0, 255}`。

---

## 五、逐帧动画动作组标准制作流程（5 步闭环）

| 步骤 | 核心产出 | 操作要点 |
| --- | --- | --- |
| **Step 1：动作剧本与分镜设计** | 确认动作 `id`、起止姿态、核心道具与情绪曲线 | 先核查 `assets/` 内已有道具与玉石状态链（例如拿毛石 → 拿手电打光 → 出绿微笑或切垮叹气），确保动作首帧与尾帧可自然衔接回 `idle`（或按 `on_complete` 链式回位）。 |
| **Step 2：关键帧（Keyframe）定型** | 关键节点单帧图 + 审视对比表 | 先绘制 4–8 张核心关键帧（起手预备 Anticipation → 接触 Contact → 发力极限 Action Peak → 反馈展示 Follow-through → 回位过渡），人工确认角色比例（不走样）、桌面支撑 `Y∈[62,76]` 与手眼焦点成立后，再补间！ |
| **Step 3：补间重绘与图层合成** | 全序 `frames/F001.png .. Fxxx.png` | 根据节奏按 `125 ms` 基准步长逐帧补间；重要顿挫帧（蓄力停顿、聚焦舔唇、展示高光）设 `250–600 ms` 独立帧时长；快速动作/震动反馈用 `75–100 ms` 高频节奏。建议在生成后拼装一条 `storyboard` 预览供自检动作连贯度。 |
| **Step 4：编写 `manifest.json`（Schema 1.0）** | `assets/animations/<id>/manifest.json` | 完整遵循 [`ANIMATION_MANIFEST_SCHEMA.md`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/ANIMATION_MANIFEST_SCHEMA.md)，核对 `id` 唯一、帧文件名连续、每帧 `duration_ms > 0`、`on_complete` 目标存在、`trigger.order` 不与既有冲突。 |
| **Step 5：Godot 导入与实机闭环校验** | 通过引擎编译与自动化 QA | **必跑流程**：① Godot headless `--import --quit` 确认新帧均生成 `compress/mode=0` 无损 `.import`；② 运行 G2 单元测试或热重载检查触发键、优先抢占与碰撞凸包；③ 运行 `verify_baseline.py` 确认旧冻结基线 `0` 破坏。 |

---

## 六、标准目录结构与 `manifest.json` 模板

以未来待开发的 `jade_polishing`（或后续 `greet_customer` 等）为例，正确目录组织如下：

> **重要提示**：下列未来目录名称**仅为后续阶段结构示范**，当前仓库中**故意保持未创建状态**，请勿预设空文件夹或空帧。

- 规划目录命名示例（待逐个开发时按需创建）：
  - `assets/animations/greet_customer/`（待客招手欢迎）
  - `assets/animations/jade_polishing/`（盘玉擦拭抛光）
  - `assets/animations/stone_inspection/`（手电+放大镜鉴石）
  - `assets/animations/celebrate_sale/`（成交举牌/撒花庆祝）
  - `assets/animations/cleaning_stall/`（清洁桌面与扫落碎屑）

标准动作文件夹内容规范：

```text
assets/animations/<action_id>/
├── manifest.json          # 【必填】Godot AnimationRegistry 自动发现入口
├── timeline.json          # 【推荐】分阶段、帧注释与动作事件记录表
└── frames/
    ├── F001.png           # RGBA PNG，尺寸严格等于 manifest.json 的 canvas_size
    ├── F002.png
    └── ...
```

可直接复制修改的 **`manifest.json` v1.0 标准模版**：

```json
{
  "schema_version": "1.0",
  "id": "<action_id>",
  "display_name": "<2-4字短按钮名>",
  "description": "<动作一句话说明>",
  "playback_mode": "one_shot",
  "base_fps": 8,
  "priority": 10,
  "interruptible": false,
  "on_complete": "idle",
  "canvas_size": [240, 140],
  "logical_size": [480, 280],
  "anchor": "bottom_center",
  "trigger": {
    "type": "manual",
    "hotkey": "I",
    "ui_visible": true,
    "order": 40
  },
  "frames": [
    {
      "file": "frames/F001.png",
      "duration_ms": 150,
      "events": ["action_start"]
    },
    {
      "file": "frames/F002.png",
      "duration_ms": 125,
      "events": ["contact_prop"]
    }
  ]
}
```

### 字段关键约束速览

- `playback_mode` 仅允许：`"loop"` / `"one_shot"` / `"hold"`（停在末帧等待切回或下一段触发）。
- `priority`：日常 `idle = 0`，常规主动动作建议 `8–12`，高优先抢占动作可设 `15+`；当正在播放 `interruptible: false` 的动作时，只有 `new.priority > current.priority` 才允许打断。
- `trigger.type`：默认待机用 `"default"`；左键/快捷键交互用 `"click_or_hotkey"`；仅 HUD 按钮与热键触发用 `"manual"`；多段链路过渡用 `"chain"`（同时建议 `ui_visible: false`）。
- 若动作包含“伸手 → 核心循环 → 收回”，推荐参照 `stone_cutting` → `stone_showcase` → `stone_cutting_return` 的三段式 `on_complete` 链路设计，使收尾极其干脆且复用性强。

---

## 七、Godot 验证与视觉 QA 标准检查指令

新增或修改动作组后，每次均应依次跑完以下 3 道门禁验证（无报错、无像素裁切、无旧基线漂移方可视为合格）：

```powershell
# 1. 重新导入全部新增 PNG（确认全部自动匹配无损 Nearest .import，且无 ERROR）
& "C:\Tools\Godot\Godot_v4.7.2-stable_win64_console.exe" --path "C:\Users\ASUS\Desktop\Flork-Godot-Prototype" --headless --import --quit

# 2. 确认既有 4 组基线冻结文件未遭到任何污染或篡改（扩展动作时 verify_baseline 应只提示新增目录或配合新清单检查）
python C:\Users\ASUS\Desktop\Flork-Godot-Prototype\tools\verify_baseline.py

# 3. 启动真实桌宠检查 HUD 自动出现新按钮、热键触发、非均匀帧节奏、透明无黑边、全帧不被碰撞凸包裁切
& "C:\Tools\Godot\Godot_v4.7.2-stable_win64.exe" --path "C:\Users\ASUS\Desktop\Flork-Godot-Prototype"
```

*(注：若在新增动作目录后运行 `verify_baseline.py`，校验器会显式报错提醒目录清单发生变化；待该新动作组人工验收通过后，需同步升级下一阶段正式基线清单或单独注册扩展清单，严禁私自关闭哈希校验。)*
