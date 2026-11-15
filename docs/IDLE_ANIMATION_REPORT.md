# Flork 像素待机与收工过渡动画报告（Phase G2）

本报告记录阶段 G2 新制作的真实逐帧待机循环 [`idle`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/manifest.json)（10 帧 / `3,100 ms`）与切石展示后归位过渡动画 [`stone_cutting_return`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_return/manifest.json)（6 帧 / `850 ms`）。

## 1. Idle 待机动画设计细节

### 1.1 艺术原则与风格一致性

- **纯离散像素风**：严格复用原 [`frame_01.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting/frames/frame_01.png) 的 240×140 RGBA 画布与 3 色 Flork 角色调色板（`#18181b` 黑轮廓、纯白 `#ffffff` 躯体、透明背景），禁用抗锯齿平滑或整图机械平移拉伸。
- **3/4 视角与标志性轮廓**：保留 Flork 前凸鼻尖轮廓、轻微不规则简笔头身曲线及憨憨微茫神态，同时通过 1px 头胸微抬呼吸、双段眨眼、右顾翡翠原石的眼神切换与 1px 桌沿轻点微动作赋予桌宠持久生命力。
- **静态桌面 0 像素漂移**：以 `F01` 桌面底图为准，实测验证全 10 帧在 `y >= 64`、`x < 108`（左侧“BROWSE”木牌）与 `x >= 160`（右侧木凳及桌面翡翠）区域均满足 **`diff = 0 px`**，手电筒、灰原石与桌面完全静止。

### 1.2 时间轴与动作事件分布（非均匀帧时长，总长 `3,100 ms`）

| 帧序号 | 文件名 | 时长 (`ms`) | 视觉表现与身体姿态 | 派发事件 (`events`) |
| :---: | :--- | :---: | :--- | :--- |
| `F01` | [`F001.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/frames/F001.png) | `350` | 与切石首帧 `frame_01.png` 逐像素一致：正坐桌后平视 | `[]` |
| `F02` | [`F002.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/frames/F002.png) | `300` | 轻吸气：头顶与上胸柔和上抬 1px，右指尖轻抬离开桌布 | `idle_breath_in` |
| `F03` | [`F003.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/frames/F003.png) | `140` | 吸气顶峰过渡至半闭放松眼睑 | `idle_blink_half` |
| `F04` | [`F004.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/frames/F004.png) | `110` | 完整 1px 细线闭眼眨眼，唇线微柔 | `idle_blink_closed` |
| `F05` | [`F005.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/frames/F005.png) | `450` | 睁眼回正并向右下方手电旁原石与翡翠斜视 | `idle_glance_jade` |
| `F06` | [`F006.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/frames/F006.png) | `420` | 保持右顾翡翠，嘴角内侧微微扬起 1px 呈现憨憨满意神情，右前臂放松外展 | `idle_soft_smile` |
| `F07` | [`F007.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/frames/F007.png) | `320` | 视线收回正前，呼气微沉肩 1px 懒散休息 | `idle_settle_exhale` |
| `F08` | [`F008.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/frames/F008.png) | `120` | 放松低姿伴随一次快速微眨眼（双段眨眼节奏感） | `idle_micro_blink` |
| `F09` | [`F009.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/frames/F009.png) | `350` | 起身恢复标准高度并睁眼，左指尖轻点桌沿 1px | `idle_desk_tap` |
| `F10` | [`F010.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/frames/F010.png) | `540` | 双手稳回桌沿预停，平稳无缝衔接下一周期 `F01` | `idle_cycle_end` |

- 分镜与预览：
  - 4× 放大静帧分镜表：[idle_storyboard_4x.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/idle_storyboard_4x.png)
  - 动态 GIF 预览：[idle_preview.gif](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/idle/idle_preview.gif)（已备份一份于 [docs/screenshots/idle_preview.gif](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/idle_preview.gif)）

## 2. 切石收尾归位动画设计（`stone_cutting_return`）

在 Phase G0 中，`F40`（展示末尾）状态下，Flork 双手高举切开翠绿翡翠原石、切石机依然占在桌布中央、手电筒也被向右推开；若直接跳回 `idle F01` 会造成切石机与手电瞬间“凭空消失/瞬移”。Phase G2 新增 6 帧过渡动画解决物理连续性（总长 `850 ms`）：

| 帧序号 | 文件名 | 时长 (`ms`) | 空间与物理衔接重点 | 派发事件 (`events`) |
| :---: | :--- | :---: | :--- | :--- |
| `R01` | [`F001.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_return/frames/F001.png) | `140` | 微笑收敛，向右下方平放手中翠绿原石准备收纳；手电筒向左回滑半程；左手搭向切石机左侧 | `lower_jade` |
| `R02` | [`F002.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_return/frames/F002.png) | `130` | 翡翠收妥、手电完整归位至 `F01` 原坐标（压于机台底右角后方），双手抓稳桌面切石机准备上提 | `grasp_cutter` |
| `R03` | [`F003.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_return/frames/F003.png) | `140` | 双手将切石机垂直抬离桌面，桌布与原石/手电完全干净显露 | `lift_cutter_clear` |
| `R04` | [`F004.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_return/frames/F004.png) | `140` | 将切石机抱回胸口并向左顾盼储物区（眼睛清晰左移 2px 给出预告） | `turn_to_stash` |
| `R05` | [`F005.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_return/frames/F005.png) | `150` | 俯身将切石机顺 `y=61` 桌沿轮廓线顺畅降入桌后储物区，锯片顶弧自然遮挡于桌沿后方 | `stow_cutter_behind_desk` |
| `R06` | [`F006.png`](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_return/frames/F006.png) | `150` | 切石机已入库，Flork 起身转向 3/4 正前视角并将手臂回落桌沿，无缝接入 `idle F01` | `return_to_idle_ready` |

- 分镜与预览：
  - 4× 放大静帧分镜表：[return_storyboard_4x.png](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/docs/screenshots/return_storyboard_4x.png)
  - 动态 GIF 预览：[return_preview.gif](file:///C:/Users/ASUS/Desktop/Flork-Godot-Prototype/assets/animations/stone_cutting_return/return_preview.gif)

## 3. 锚点与轮廓穿透实测校核

1. `idle/frames/F001.png` 与 `stone_cutting/frames/frame_01.png` 逐字节内容像素完全一致（触发切石 `F01` 零像素跳变）。
2. 全 56 帧贴图（`idle` 10 + `stone_cutting` 35 + `stone_showcase` 5 + `stone_cutting_return` 6）在真实运行环境中经行极值凸包算法自动包络，共检测 **`331,949`** 个非透明像素边界点，**被裁切像素数 = `0`**。
