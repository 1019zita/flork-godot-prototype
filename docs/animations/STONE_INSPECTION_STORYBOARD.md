# `stone_inspection` 鉴石关键姿态分镜

本轮交付 12 个关键姿态原型（SI-01 返修轮），服务后续 `stone_inspection` 完整动作组的视觉评审。姿态 PNG 位于 `assets/animations/stone_inspection_preview/`，每个姿态同时保存独立层源图。返修后的姿态建立在显式接触几何模型上（锚点全部由道具像素实测），并通过 `tools/animation/generate_stone_inspection_key_poses.py` 内置的像素级程序化检查。当前没有创建 AnimationRegistry 可播放的 `manifest.json`，也没有生成完整逐帧动画。

SI-01 返修要点：P07 拆分为 P07（放回原石）+ P07B（桌后取出放大镜）两个辅助姿态；P10 拆分为 P10（双手释放工具入桌后）+ P10B（手臂撤回恢复 Idle）。P01、P09 保持原参考姿态（输出与 f29dcb0 逐字节一致）。

## 流程分镜

| 关键姿态 | 规划帧号 | 建议停留 | 主动作与接触关系 | 主要视觉检查 |
|---|---:|---:|---|---|
| P01 Idle 起始 | F001 | 450 ms | 原石稳定落在桌面，手电和放大镜藏于桌后（未渲染） | 与 f29dcb0 基线逐字节一致 |
| P02 伸手取手电筒 | F006 | 350 ms | 右手越过桌后沿，指尖扣住收纳中手电的握柄顶部；手电下半部被桌体遮挡 | 手掌压在可见握柄上，后沿遮挡线 Y=124 以下全部被桌体盖住 |
| P03 手持手电筒 | F011 | 500 ms | 右手掌心扣握手电（工具完全离开收纳位），光束从真实发光端射向原石开窗 | 光束起点 = 发光端像素切片质心，方向与握持姿态一致 |
| P04 拿起原石 | F017 | 600 ms | 双手托住原石下侧两翼，原石明显离开桌面；手电已在桌面 | 石底悬空（y<140），双手石上像素交叠 ≥4px |
| P05 手电照射原石 | F025 | 800 ms | 左手托石，右手持电筒，光束压到开窗区域 | 光束终点与开窗质心偏差 ≤3px，火花对准开窗 |
| P06 转动原石观察 | F033 | 650 ms | 双手继续承托，原石为真实 180° 旋转变体（轮廓与开窗纹理同时翻转） | 与基础原石像素差异 >40%，开窗位置移动 ≥3px |
| P07 放回原石 | F041 | 500 ms | 左手把原石压回桌面静置锚点 (218,110)；手电保持桌面 | 原石位置与 P01 静置锚点一致，手掌与原石保持接触 |
| P07B 取出放大镜（辅助） | F045 | 400 ms | 右手越过桌后沿扣住放大镜手柄末端，镜身上半部露出桌沿 | 指尖与可见手柄像素交叠 ≥4px，桌下像素全部被桌体遮挡 |
| P08 放大镜检查开窗 | F049 | 900 ms | 右手握放大镜手柄末端，左手稳住原石，镜片玻璃正对开窗 | 镜心-开窗偏差 ≤6px 且开窗在玻璃圆内，手远离镜片与脸部 |
| P09 满意表情候选 | F061 | 550 ms | 工具暂放桌面，原石回到展示位置 | 与 f29dcb0 基线逐字节一致 |
| P10 双手释放工具入桌后 | F069 | 450 ms | 左手释放手电、右手释放放大镜，双工具沉入桌后沿之下，张掌松开 | 双工具低于后沿的像素全部被桌体遮挡，指尖与工具保持释放接触 |
| P10B 手臂撤回恢复 Idle（辅助） | F073 | 300 ms | 空手撤回，恢复 Idle 站姿 | 输出与 P01 逐字节一致，可直接接 `idle` |

规划全长约 7.4 秒。后续补帧应在 P01→P02、P03→P04、P06→P07、P07→P07B、P08→P09、P09→P10 之间增加接近、扣握、抬升、转腕、放下和回缩帧。

## 图层与遮挡顺序

每个姿态的层源位于 `assets/animations/stone_inspection_preview/layers/Pxx/`，顺序固定为：

1. `legs.png`，桌后双腿。
2. `body.png`，锁定 Flork 躯干和表情（自定义手臂姿态时原臂已剥离）。
3. `rear_props.png`，**桌后道具层**：收纳中/正在收纳的手电或放大镜。
4. `scene_table.png`，**桌体遮挡层**：木桌、桌布、立牌，绘制在桌后道具之上，天然完成"桌后收纳遮挡"。
5. `table_props.png`，**桌面道具层**：落桌手电、放大镜、原石。
6. `held_props.png`，**空中搬运道具层**：手中的原石、手电、放大镜（原 `stone_held` 层的泛化命名）。
7. `arms_fg.png`，**前景手臂层**：手臂与石板灰握持掌（配色取自锁定母版 `flork_locked_hold_gem.png` 的托玉手掌）。
8. `fx.png`，光束、火花、气泡。

遮挡机制：桌后道具层位于桌体遮挡层之下，任何低于桌面后沿 `Y=124` 的道具像素都会被桌面盖住；收纳交互的手臂只允许指尖卷入后沿 4px 以内（程序化检查强制）。旧 `stone_held.png` 层源文件保留在原处不再参与合成，可随时从 f29dcb0 回滚。

桌面使用既有 V3 坐标 `TABLE_POS=(152,88)`。桌面有效区间 `Y=124..152`，静置物体底边保持在约 `Y=152`，不使用 `stone_cutting_v3_return` 作为鉴石归位动作。

## Idle 进入与退出

- 起始条件为 `idle` 完成一个自然循环后进入 P01。
- 正式动作未来应采用 `one_shot`，尾段 P10B 与 P01 逐字节一致，直接回到 `idle`。
- 现阶段不新增 manifest、不注册 UI 热键、不修改控制器。

## 后续补帧清单

- 从桌后取出手电筒的肩肘路径和 P02→P03 的完整抽出过程。
- 手电头由收纳朝向转向开窗的腕部旋转。
- 双手托石的抬升、停顿和回落（P03→P04）。
- P05→P06 的原石转腕（180° 变体之间的中间角度）。
- P07→P07B 的右手移向桌后收纳位路径。
- 放大镜手柄从桌后握点到检查位的换握过程。
- P09 `happy` / `confused` 结果表情的候选确认。
- P09→P10 双手分别拿起桌面两件工具的路径。
- 全序列非均匀时长、事件标记和最终 `idle` 对齐。

## 视觉验收入口

- `docs/animations/previews/stone_inspection_overview.png`
- `docs/animations/previews/stone_inspection_storyboard.png`
- `docs/animations/previews/stone_inspection_hand_detail.png`
- `docs/animations/previews/stone_inspection_occlusion.png`
- `docs/animations/previews/stone_inspection_expression_options.png`
- `docs/animations/previews/stone_inspection_review_fix_before_after.png`（SI-01 前后对比）

返修明细见 `STONE_INSPECTION_REVIEW_FIX_01.md`。
