# `stone_inspection` 鉴石关键姿态分镜

本轮交付 10 个关键姿态原型，服务后续 `stone_inspection` 完整动作组的视觉评审。姿态 PNG 位于 `assets/animations/stone_inspection_preview/`，每个姿态同时保存独立层源图。当前没有创建 AnimationRegistry 可播放的 `manifest.json`，也没有生成完整逐帧动画。

## 流程分镜

| 关键姿态 | 规划帧号 | 建议停留 | 主动作与接触关系 | 主要视觉检查 |
|---|---:|---:|---|---|
| P01 Idle 起始 | F001 | 450 ms | 原石稳定落在桌面，手电和放大镜藏于桌后 | 脚底、桌面和原石接触稳定，表情 `neutral_closed` |
| P02 伸手取手电筒 | F006 | 350 ms | 右手从桌后伸向后层手电，手指接近握柄 | 手臂从桌后出现，手电下半部被桌后沿遮挡 |
| P03 手持手电筒 | F011 | 500 ms | 右手扣住手电，左手仍未拿石 | 手电与手掌连续，光束朝向原石开窗 |
| P04 拿起原石 | F017 | 600 ms | 双手托住原石两侧，原石离开桌面 | 双手承托，原石不穿桌，手电暂放桌面 |
| P05 手电照射原石 | F025 | 800 ms | 左手托石，右手把光束压到开窗区域 | 光束、手电头和开窗位置三者同向 |
| P06 转动原石观察 | F033 | 650 ms | 双手保持承托，原石开窗方向改变 | 使用独立姿态变体，不能只平移同一张原石贴图 |
| P07 放下手电、拿起放大镜 | F041 | 700 ms | 原石回桌，右手从后层取放大镜，手电落桌 | 工具交换有明确过渡，手电不凭空消失 |
| P08 放大镜检查开窗 | F049 | 900 ms | 左手稳住石头，右手把镜片压到开窗上方 | 镜片与开窗保持空间关系，`confused` 作为审慎表情候选 |
| P09 满意表情候选 | F061 | 550 ms | 工具暂放桌面，原石回到展示位置 | 当前主候选为 `happy`，另有 `confused` 选项图，不增加动作数量 |
| P10 工具归位并恢复 Idle | F069 | 650 ms | 手电和放大镜回到桌后，原石留在桌面 | 收纳层回到桌后，尾帧可接 `idle` |

规划全长约 7.2 秒。后续补帧应在 P01→P02、P03→P04、P06→P07、P08→P09、P09→P10 之间增加接近、扣握、抬升、转腕、放下和回缩帧。

## 图层与遮挡顺序

每个姿态的层源位于 `assets/animations/stone_inspection_preview/layers/Pxx/`，顺序固定为：

1. `legs.png`，桌后双腿。
2. `body.png`，锁定 Flork 躯干和表情。
3. `rear_props.png`，桌后收纳中的手电或放大镜。
4. `scene_table.png`，木桌、桌布、左侧浏览牌。
5. `table_props.png`，桌面工具与落桌原石。
6. `stone_held.png`，抬起时的原石层。
7. `arms_fg.png`，前景手臂和三指手掌。
8. `fx.png`，光束、火花、气泡和接触标记。

桌面使用既有 V3 坐标 `TABLE_POS=(152,88)`。木桌和桌布前沿落在现有桌面区间，静置物体底边保持在约 `Y=152`，不使用 `stone_cutting_v3_return` 作为鉴石归位动作。

## Idle 进入与退出

- 起始条件为 `idle` 完成一个自然循环后进入 P01。
- 正式动作未来应采用 `one_shot`，尾段 P10 直接回到 `idle`。
- 现阶段不新增 manifest、不注册 UI 热键、不修改控制器。

## 后续补帧清单

- 从桌后取出手电筒的肩肘路径和手指扣握。
- 手电头由桌后转向开窗的腕部旋转。
- 双手托石的抬升、停顿和回落。
- P05→P06 的原石转腕与开窗方向变化。
- 放下手电、取放大镜的双工具交接。
- 放大镜镜片接近开窗时的轻微停顿和检查焦点。
- P09 `happy` / `confused` 结果表情的候选确认。
- 手电和放大镜回到桌后、原石落桌后的手掌回缩。
- 全序列非均匀时长、事件标记和最终 `idle` 对齐。

## 视觉验收入口

- `docs/animations/previews/stone_inspection_overview.png`
- `docs/animations/previews/stone_inspection_storyboard.png`
- `docs/animations/previews/stone_inspection_hand_detail.png`
- `docs/animations/previews/stone_inspection_occlusion.png`
- `docs/animations/previews/stone_inspection_expression_options.png`
