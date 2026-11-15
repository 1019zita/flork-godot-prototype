# Flork Desktop Pet — Stone Cutting V3 定向视觉重构报告

> **报告版本**：V3.1-Keyframe-Gate  
> **工程目录**：`C:/Users/ASUS/Desktop/Flork-Godot-Prototype`  
> **Git 分支**：`fix/stone-cutting-v3-visual`  
> **审查对象**：Stone Cutting V3 动作组视觉资产、嘴部几何逻辑、空间深度层级与 14 张代表性关键帧  
> **执行阶段**：Phase 1 至 Phase 3（关键帧与对比验证网关阶段，未启动全量 80 帧大生产）

---

## 一、重构背景与核心目标

在 Stone Cutting V3 初版生成后，经与原版参考规范严格比对，确认存在 **绘制实现偏离此前确立的逐帧重绘路线** 的系统性问题。问题集中体现为四大视觉缺陷：

1. **缺陷 A（嘴部物理逻辑断裂）**：旧脚本直接在角色面部矩形擦除像素并硬编码生硬折线，未能贯彻用户权威参考图 `FLORK_MOUTH_EXPRESSION_LOGIC.png` 中明确规定的 **Mouth = Head Opening**（嘴是头部轮廓前端开口）物理逻辑。
2. **缺陷 B（角色肢体机械拼装）**：旧脚本使用直线段与圆点生硬拼接手臂关节点，手指依靠刚性扇形折线，身体缺乏真实重心倾斜、屈膝与受力反馈，退化回已废弃的机械拼接路线。
3. **缺陷 C（空间遮挡粗暴裁切）**：旧脚本使用 `TORSO_CLIP_Y = 162` 暴力将浅色身体像素强制改为透明来模拟桌面遮挡，导致身体躯干下沿破碎、双腿与身体断裂、手臂穿透桌面。
4. **缺陷 D（角色尺度失真与挤压工作台）**：角色模板被盲目放大至 227×227 像素（躯干达 157px 宽），相比 256px 宽的木桌严重超标，画面拥挤杂乱，视觉重心严重失衡。

**本轮重构核心目标：**  
在完全保护已冻结资产、Godot G2 架构及 V2 稳定版本的前提下，彻底重构 Flork 嘴部样条生成算法，建立严格的 Z-Index 空间深度层级，校正角色躯干至 98px 黄金比例，并产出 14 张高精度代表性关键帧与全景对比展板，等待人工视觉验收。

---

## 二、四大核心缺陷深度重构与解决方案

### 1. 缺陷 A：嘴部物理逻辑重塑（Mouth = Head Opening）

- **权威参考基准**：严格以 [FLORK_MOUTH_EXPRESSION_LOGIC.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/references/character/flork/FLORK_MOUTH_EXPRESSION_LOGIC.png) 为最高视觉准则。
- **几何拓扑重构**：
  - 彻底废除局部像素擦除与断裂折线。
  - 在 [build_flork_expression_atlas_revised.py](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/tools/build_flork_expression_atlas_revised.py) 中，使用 **分段三次贝塞尔样条（Cubic Bezier Spline）** 将后颈、头顶圆拱、前额、上唇尖端、缺口内切弧线、下唇水平平台与前侧体壁统一构建为一条平滑无缝闭合轮廓。
  - 闭嘴状态（`closed`）呈现标志性齐唇转折与内延伸横缝；开口状态（`notch` / `wide`）形成真实的头部外轮廓凹槽（深度 14~24px）。
- **标志性专注舔嘴（`focus_lick`）**：
  - 舌头（`#FB7185` + `#E11D48` 阴影）自头部开口内部深处自然探出，斜向舔向上唇尖端，与头部外轮廓自然融合，配以左眼俏皮眯起与右眼饱满圆点。
- **输出成果**：
  - 全表情图谱：[FLORK_EXPRESSION_ATLAS_REVISED.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/v3/FLORK_EXPRESSION_ATLAS_REVISED.png)
  - 几何微观对比：[FLORK_MOUTH_GEOMETRY_COMPARISON.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/v3/FLORK_MOUTH_GEOMETRY_COMPARISON.png)（含手绘权威图 vs 缺陷版 vs 重构版 1x 与 3x 放大比对）。

### 2. 缺陷 B：机械肢体拼装回归自然肢体姿态

- **废除硬编码直线与圆点**：
  - 摒弃机械关节拼接算法，建立以 `hip_anchor` 为核心驱动的连续刚体变换系统。
  - 手臂采用自然弧度折线连接，手腕处配以 3 指自然散开手势（指长 6px，散开角 ±28°）。
- **动态重心与受力反馈**：
  - 取切石机时：深屈膝（`knee_bend=5`）、躯干左倾（`tilt_deg=-15.0`）、手臂后探（桌后双手抱持机壳）。
  - 落桌冲击时：桌面产生 `table_dy=2` 受力下沉反弹，人物手持机身吸收震动。
  - 切割作业时：人物前倾压杆（`tilt_deg=4.0`, `squash_y=0.95`），左手按稳原石夹具，右手紧握下压手柄。

### 3. 缺陷 C：粗暴像素擦除升级为真实 Z-Index 空间层级

彻底移除 `TORSO_CLIP_Y = 162` 像素擦除逻辑，采用真实空间三维遮挡渲染流水线：

```
[远景层]  Layer 1: 矮木凳 (382, 142) + 左侧自选立牌 (34, 174)
   ↓
[桌后层]  Layer 2: Flork 双腿 (着地 Y_BACK_FLOOR = 212)
   ↓
[桌后层]  Layer 3: Flork 躯干 (站在桌后，下沿严密止于桌裙底边 Y_TORSO_HIDE_MAX=164)
   ↓
[桌后道具] Layer 4: 桌后探出的切石机 (抱出过程，身体前、桌面后)
   ↓
[桌后手臂] Layer 5: 向桌后探下抱取机器的双臂
   ↓
[桌面层]  Layer 6: 实木工作台面 (152, 88) + 跑道桌布 (天然整洁遮挡桌后躯干与腿部)
   ↓
[台面道具] Layer 7: 手电筒 (带接触阴影)、常驻原石、台面玉料
   ↓
[机械层]  Layer 8: 台面切石机 (稳固落于桌布，投射实体接触阴影)
   ↓
[切槽道具] Layer 9: 切石夹具内安放的原石 (从完整卵石到带剖切缝原石)
   ↓
[操作手臂] Layer 10: 前台前伸操作手臂 (压切石杆、扶稳原石、胸前托举)
   ↓
[展示石料] Layer 11: 胸前举起的切面石料 / 飘花薄片 / 对半切块
   ↓
[特效层]  Layer 12: 碎屑粒子 (fx_stone_dust)、飞溅火花 (draw_cutting_sparks)、翡翠金光
   ↓
[UI 气泡] Layer 13: 像素对话气泡 (bubble_wow / nice_cut / no_luck) 与情绪冷汗
```

该层级保证了**桌板桌布自然遮挡下半身**，完全不需要修改任何角色像素即可实现干净、真实、物理正确的桌面遮挡关系。

### 4. 缺陷 D：尺度比例校准（回归 ~98px 黄金比例）

- **比例测量对照**：
  - 480×280 场景中，木桌宽度为 256px，深度为 144px。
  - 旧版 V2 中 Flork 躯干宽 98px，高 124px，占桌面宽度约 38%，视觉舒展稳定。
  - 缺陷版 V3 盲目放大导致角色宽达 157px，占桌面宽度 61%，人物巨大膨胀，挤压了操作道具与切石机的活动空间。
- **重构版尺度**：
  - 严格采用 `CHAR_SCALE = 1.35`，将 160×160 模板的高精度头部轮廓光栅化为 **躯干宽度 98px、高度 122px**。
  - 彻底恢复场景呼吸感，切石机、桌面道具、双臂操作与立牌空间关系协调统一。

---

## 三、14 张代表性关键帧审核与表现

生成的 14 张关键帧均已独立保存至 [docs/screenshots/v3/keyframes/](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/v3/keyframes/) 目录，每帧尺寸严格为 480×280：

| 关键帧 ID | 关键帧标题 | 动作与表情核心特征 | 空间与图层关系验证 |
|:---|:---|:---|:---|
| **F01** | 待机入场 (Idle Start) | 闭合嘴唇台阶，双眼微向下看，站立挺拔，双手自然轻扶台面两侧外缘 | 桌后双腿稳立于地面 Y=212，桌面陈列手电筒与闲置原石 |
| **F05** | 取切石机 (Retrieve Cutter) | 发力咬牙表情（`strain`），深屈膝（bend=5），躯干向左下倾斜 15° | 双臂在桌后向下方探出抱住机器，切石机上部自桌后露出并被桌沿裁切 |
| **F10** | 放置切石机 (Place Cutter) | 嘴部微启（`talking` notch），双手稳稳下压机壳两翼 | 切石机触台，台面发生 `table_dy=2` 受力下沉微震，双臂在前台操作 |
| **F16** | 震动平息 (Cutter Settle) | 待机平静表情，双手离开机身微张，身体恢复直立 | 桌面复位 `table_dy=0`，切石机投射深色椭圆接触阴影 |
| **F20** | 安放原石 (Load Rough Stone) | 困惑专注神态（`confused` notch），左手把持夹具，右手拿取浑圆原石 | 原石自右侧平稳移入切石夹具槽内，双臂均在桌面之上前伸 |
| **F28** | 专注切石 (Focus Lick Posing) | **标志性专注舔嘴**：头部缺口吐出粉红小舌，左眼斜眯，前倾 3° | 左手按稳原石，右手向下扳动操作杆，电机启动带微幅共振 |
| **F37** | 持续切割 (Sparks & Dust FX) | 持续专注舔嘴神态，刀片高速旋转并伴随动态切割风线 | 接触点迸发 9 束动态飞溅火花，石粉碎屑翻腾，剧烈机震 |
| **F48** | 切割完成 (Cut Finished) | 震惊期待大圆眼（`shocked` wide），下压手柄回弹复位 | 刀片停转，夹具内原石呈现清晰整齐的贯穿剖缝，碎屑散去 |
| **F55** | 取出石料 (Retrieve Cut Stones) | 自得得意神态（`smug` notch），双手深入切石槽抱出切开石料 | 双手托举石料于胸前高度，双臂在台面上方自然聚拢 |
| **Showcase_F06** | 举起展示初始 (Showcase Stance) | 开心微笑表情（`happy` notch），双手将石料平举向镜头正前方 | 石料严格位于胸前（Y=104），头部五官与视线完全无遮挡 |
| **Imperial_Round_F06** | 罕见分支：帝王绿精品明料 | 极品大喜表情（`happy`），伴随 [bubble_wow.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/dialogue_bubbles/bubble_wow.png) 气泡 | 单面圆润帝王绿明料，切面闪烁 3 处翡翠绿色星芒光斑 |
| **Icy_Slice_F06** | 极佳分支：高冰飘花薄切片 | 自信得意表情（`smug`），伴随 [bubble_nice_cut.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/dialogue_bubbles/bubble_nice_cut.png) 气泡 | 晶莹半透薄切片玉料，石料周围迸发两处金色折射光晕 |
| **Dud_Plain_F06** | 普通分支：白灰普通废石料 | 嘴角平直沮丧呆滞（`disappointed`），伴随 [bubble_no_luck.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/dialogue_bubbles/bubble_no_luck.png) | 枯燥灰白对半切开垮料，额头挂着一颗冰蓝色冷汗滴（fx_sweat） |
| **Return_F06** | 收回切石机过渡 (Return Transition) | 呼气发力表情（`strain`），双手抬起切石机准备移向桌后下落 | 切石机离开台面悬空，台面恢复干净开阔状态 |

---

## 四、Master 横向对比展板架构解析

已生成完整的 Master 全景横向对比展板：
- **主路径**：[docs/screenshots/v3/STONE_CUTTING_V3_KEYFRAME_REVISED.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/v3/STONE_CUTTING_V3_KEYFRAME_REVISED.png)
- **镜像路径**：[docs/STONE_CUTTING_V3_KEYFRAME_REVISED.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/STONE_CUTTING_V3_KEYFRAME_REVISED.png)
- **展板规格**：1552 × 4876 像素，包含 14 行 × 3 列完整视觉比对矩阵：
  - **第 1 列（对照组）**：Legacy V2（32 帧基线，旧版表情内画法，动作稳定但缺乏新嘴部规范）。
  - **第 2 列（缺陷版）**：Flawed V3（机械肢体拼装、227px 比例失真、TORSO_CLIP_Y 暴力擦除白像素）。
  - **第 3 列（重构版）**：Revised V3（贝塞尔闭合 Mouth = Head Opening、98px 黄金比例、真 Z-Index 空间层级、高精度玉石展示）。

每一行均配备中文标题栏与详细动作解析，重点展示了 F28 专注舔嘴的舌头形态、F05 桌后探身的遮挡真实性、F37 火花碎屑的整洁度以及 Imperial / Icy / Dud 三大展示分支的质感差异。

---

## 五、验收标准核对（Gate Checklist）

| 审核项 | 规范要求 | 重构实现情况 | 结论 |
|:---|:---|:---|:---:|
| **嘴部物理逻辑** | Mouth = Head Opening，头部前端连续开口，严禁脸上漂浮嘴 | 采用三次贝塞尔闭合样条，开口为头部外轮廓真实凹槽，舌头自内部探出 | **PASS** |
| **角色躯干比例** | 杜绝 227px 臃肿膨胀，回归 ~98px 黄金宽度 | 严格缩放至 98×122 像素，与 256px 木桌比例协调完美 | **PASS** |
| **肢体运动表现** | 废弃机械线段拼接，支持真实重心受力与前伸手势 | 采用平滑关节连线与 3 指手，屈膝、前倾、下压与托举动态丰富自然 | **PASS** |
| **空间遮挡层级** | 彻底摒弃 TORSO_CLIP_Y 白像素擦除 hack | 建立 13 层严密物理 Z-Index，桌板桌布天然遮挡桌后躯干与腿部 | **PASS** |
| **展示分支拓展** | 支持 10 大展示分支规范结构，石料不遮挡面部 | 完整定义并验证单面帝王绿、高冰薄片、普通废料等展示关键帧 | **PASS** |
| **生产控制约束** | 未经用户核准前，不得盲目批量生成 188 帧 PNG | 本阶段仅交付 14 张关键帧与 Master 展板，严格等待人类验收网关 | **PASS** |

---

## 六、下一步推进计划（待用户指令）

本阶段工作已全部按规划就绪。在用户完成人工视觉验收并给出明确确认后，将按以下工序进入 Phase 4 全量生产：

1. **Phase 4.1 全量帧批量生成**：
   - 运行正式构建脚本，根据 14 张已核准关键帧的时间轴曲线插值渲染：
     - `stone_cutting_v3_base`：56 帧（完整切割作业与准备过程）
     - `stone_cutting_v3_showcase_*`：10 个展示分支 × 16 帧 = 160 帧
     - `stone_cutting_v3_return`：8 帧（收回切石机过渡）
   - 共计 224 帧（或对齐目标帧数规格）。
2. **Phase 4.2 Godot 动画状态机与展示抽样核验**：
   - 检查 `AnimationRegistry` 对 10 大展示分支的权重配置与随机抽样调度。
   - 运行 Godot 引擎进行桌面窗口级实机播放与无头自动化回归测试。
3. **Phase 4.3 文档归档与分支合并**：
   - 确认无误后在 `fix/stone-cutting-v3-visual` 分支提交并向 `main` 提出合并请求。
