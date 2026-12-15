# FlorkPet Checkpoint

> 更新日期：2026-12-15
> 当前续接状态：项目已封存（2026-12-15，`TASK-ARCHIVE-001`），本地副本已全部删除，恢复方法见下方“项目封存”。封存前：`TASK-PUBLIC-REPO-001` 已完成——Living Rig 版已单独发布为公开仓库 https://github.com/1019zita/flork-jade-stall （v0.1.0 安装包 + 网页试玩）；发布前在新仓库里重做了控制台并改成隐藏入口，已同步回本工作区（`TASK-LIVING-PANEL-001`）并已提交到 `prototype/physics-feel`（未推送）。更早：`TASK-LIVING-PERF-001` 已完成——呈现改为按画面变化节拍（ADR-005），坐着时常驻 CPU 约减半，已应用户要求提交到 `prototype/physics-feel`（未推送）。下一步是用户实机手感验收（`TASK-ARCH-LIVING-002`，可顺带用开发面板“省电节拍”开关目检观感）、是否接受观感变化以继续降占用（`TASK-LIVING-PERF-002`），以及旧管线去留决定（`TASK-ARCH-LIVING-003`）。以下更早的续接点保留为历史。

## 项目封存（2026-12-15，`TASK-ARCHIVE-001`）

- 用户暂不继续开发，要求：处理旧仓库遗留的 PR、旧仓库公开作为创作历史、清理本地所有 flork 工作树和缓存，“有需要修改再从 GitHub 拉下来”。
- 东西都在哪：
  - 干净的发布版：https://github.com/1019zita/flork-jade-stall （公开，`main`；Release v0.1.0；网页 https://1019zita.github.io/flork-jade-stall/ ）。
  - 本仓库 https://github.com/1019zita/flork-godot-prototype （已改为公开）：`main`（Godot 逐帧原型，含已合并的 PR #10 J2-B/J3 加工垂直切片）、`prototype/physics-feel`（Living Rig 完整开发过程与这些管理文档）、`spike/window-passthrough`、`feat/j5a-daily-loop-actions`、`fix/stone-cutting-v3-visual`、`archive/phase-a0-spec-experiment`（A0 规格实验文件夹）。
- 已做：PR #10 合并为 `010e630`（main 自 PR 创建后未变、无冲突、36 项 Python 测试通过；GDScript 测试没跑）；本地独有分支推送前扫描全部历史，无密钥、无私人邮箱写进文件；Desktop 上的 `Flork-Phase-A0-Spec-Experiment`（非 git 文件夹）存成孤立分支 `archive/phase-a0-spec-experiment`。
- 本地删除：`Desktop/flork`（本工作区）、`flork-j2a`、`flork-j3a`、`flork-j3a0`、`flork-stone-inspection`、`Flork-Godot-Prototype`、`flork-jade-stall`、`.gemini/antigravity/worktrees/flork/*`、`Desktop/FlorkPet.lnk`，以及 FlorkPet 的 WebView2 数据、Godot 里 flork 项目的用户数据、Tauri 打包工具缓存。只在本地的 `backup/old-worktree-head`、`fix_flork_mouth_geometry`、`jade_crafting_design` 和本地 `main` 多出的 2 个提交都包含在 `prototype/physics-feel` 里，没有单独推送。
- 恢复：`git clone https://github.com/1019zita/flork-godot-prototype.git`，`git checkout prototype/physics-feel`，按 `AGENTS.md` 先读 `ACTIVE_TASKS.md`、本文件、`PROJECT_STATUS.md`；`references/AI-Live-Overflow` 需要时再从 https://github.com/Vael-KY/AI-Live-Overflow 克隆。Living Rig 本体也可以直接从 `flork-jade-stall` 继续。

## 最近完成点：`TASK-LIVING-PANEL-001`（2026-12-14）

- 用户要求把公开仓库里的新控制台和隐藏入口“同步回去”。只搬控制台相关改动；公开仓库专用的东西不搬：道具图路径（这里仍引用 `assets/flork-asset-pack/png/handdrawn_v2/`）、指向 `docs/HOW-IT-WORKS.md` 的注释（这里保留 ADR 编号）、精简过的窗口外壳（这里旧版 `index.html` 还要用校准/布局接口）、改写过的 catalog/products 注释、`vitest.config.ts`。
- 代码：新增 `src/living/app/tap-counter.ts`、`tests/living/control-panel.test.ts`（7 项）；替换 `src/living/devtools/dev-panel.ts`（`ControlPanel`）、`src/living/devtools/jade-gallery.ts`（抽出 `sampleBranch`，`?jade` 图鉴改用它）、`src/living/living.css` 控制台样式；`living-app.ts` 接线；`StallScene.forcedRecipe` 与 `craftStep` 选配方时生效；`living.html` 面板标签改为“Flork 控制台”。`living-app.ts` 与公开仓库只差 4 行注释。
- 证据：tsc 通过；vitest 20 个文件 153/153；`pnpm build`（两个入口）通过；无头浏览器打开 `living.html?dev&stone=white_mist_jade`：四页都能切换，选帝王绿、指定蛋面镶金戒指生效，连点招牌 5 下关上、再 5 下打开，无报错。我开的开发服务器和无头浏览器已关闭。
- 提交：已应用户要求连同上一轮的文档更新一起提交到 `prototype/physics-feel`（未推送，提交号见 `git log`）。
- 尚未做：没用真实鼠标在桌面窗口里点过新控制台。

## 上一完成点：`TASK-PUBLIC-REPO-001`（2026-12-14）

- 新仓库：本地 `C:/Users/ASUS/Desktop/flork-jade-stall`，远端 https://github.com/1019zita/flork-jade-stall （公开）。全新历史，首个提交 `9a2d0bb`，作者 `1019zita <321445634+1019zita@users.noreply.github.com>`（不暴露私人邮箱）。
- 内容：只带 Living Rig（`src/living`、窗口外壳、18 张道具图改放 `assets/props/`、`tests/living`、精简后的 Tauri 后端）；去掉旧版工坊的校准/布局接口与命令、gsap 依赖、`references/`、旧管线和本仓库的管理文档；`living.html` 改名为 `index.html`；新写 README（俏皮版，中英）、`docs/HOW-IT-WORKS.md`、MIT `LICENSE`、`assets/props/LICENSE.md`（CC BY-NC 4.0）；图标用角色自己的绘制代码重画；`vitest.config.ts` 放宽测试超时。
- 发布前按用户追加要求：控制台重做为营业 / 闲置 / 表情 / 设置四页；营业页 13 个结果分支可单独看样张（原石 → 打灯 → 擦窗 → 切开 → 每种成品）、点一下当场换料、可指定成品（`StallScene.forcedRecipe`）、流程按钮高亮下一步、速度 ¼ / 1 / ×6；发布版默认隐藏，入口是连点摊位前的小招牌 5 下（`TapCounter`），网页版 `?dev` 一进来就打开。
- 证据：新仓库 tsc、vitest 8 个文件 83/83、`pnpm build`、`pnpm build:web`、`pnpm tauri build` 通过；无头浏览器逐页核对控制台，正式构建默认隐藏、连点开关；发布版实机（1920×1032 工作区、控制台默认隐藏、连点招牌开关、控制台无报错）；GitHub Actions 网页部署成功，线上页面 200、安装包下载 200。我开的调试实例、开发服务器和无头浏览器都已关闭。
- 不要重复：README 配图（切石动图、四张场景图、控制台截图）与图标已生成并提交在新仓库。
- 尚未做：用户还没亲手装过安装包；Actions 有 Node 20 弃用提示（不影响部署）。

## 更早完成点：`TASK-LIVING-PERF-001`（2026-12-14）

- 决策：[ADR-005](docs/decisions/ADR-005-frame-pacing.md)（DEC-013）。用户选择在本会话做“降低桌宠常驻 CPU：静止时降帧”。原始美术目录、资产包 PNG、`references/AI-Live-Overflow` 均未修改。
- 代码：
  - 新增 `src/living/app/frame-pacer.ts`（节拍规则，纯函数）、`src/living/render/visual-signature.ts`（画面签名）。
  - `src/living/app/living-app.ts` 的主循环改为 `tick → present → schedule`：模拟照常 120 Hz，呈现由节拍器决定；动起来用 rAF，其余用 60 Hz 定时器，只挂一个回调。
  - 开发面板加“省电节拍”开关（`pacingEnabled`），读数行改为“画 N/s 拍 N/s 实时/省电”。
  - 测试新增 `tests/living/frame-pacer.test.ts`（11 项）和 `tests/living/support/recording-canvas.ts`（逐笔录像的假 Canvas，用于等价性检查）。
- 证据：
  - `npx tsc --noEmit` 通过；`npx vitest run` 19 个文件 146/146；`pnpm build` 通过。
  - 额外浸泡 5 种子 × 300 s 自主生活，被跳过帧的偏差最大 0.749 px（ε = 0.75），0 违例。
  - 调试版实机同会话交替 A/B：坐着节拍开 12.9 / 16.4 / 15.2%，关 40.1 / 34.0 / 32.8%；营业约省 20%；打瞌睡仍 60 fps（29.8% vs 34.8%）；控制台无错误。调试实例用完已关闭。
- 不要重复：改前基线、每帧固定开销、画布/窗口大小、软件画布、`desynchronized` 的 A/B 都已测过（ADR-005 §1），不必再测；“实时保持”和省电拍间隔的组合差别在噪声内。
- 提交：已应用户要求提交到 `prototype/physics-feel`（未推送，提交号见 `git log`）。
- 尚未做：人眼 A/B 观感（浏览器预览面板这次不出帧，没能核对）；10% 目标需要改观感（`TASK-LIVING-PERF-002`，待用户决定）。

## 更早完成点：`TASK-LIVING-JADE-008`、`TASK-LIVING-SEAT-001`、`TASK-LIVING-SCREEN-001`（2026-12-13）

- 决策：[ADR-004](docs/decisions/ADR-004-fullscreen-window-and-seat.md)（DEC-012）。用户已目检认可赌石摊营业（`TASK-LIVING-JADE-007` 关闭），本轮按其反馈修切割机图层、加坐凳等客、把窗口改成全屏透明。原始美术目录、资产包 PNG（凳子 `small_stool.png` 只读引用）、`references/AI-Live-Overflow` 均未修改。
- 代码：
  - 新增 `src/living/render/follow-canvas.ts`（画布只覆盖有内容的区域）；测试新增 `tests/living/stool.test.ts`（4 项）、`tests/living/screen.test.ts`（7 项）、`tests/living/follow-canvas.test.ts`（5 项），`jade-business.test.ts` 加切割机图层 1 项。
  - `src-tauri/src/lib.rs`：新增并注册命令 `fit_to_work_area`（窗口铺满所在显示器的工作区）。
  - `motor.ts`：坐姿支撑（`seatAt`/`sitOn`/`getUp`/`stepHop`、腿悬空摆动）、手目标的 `layer`、步速 `pace`、整体平移 `shiftX`、`maxThrow`、`edges`（按整个身体算墙和天花板）、不瞬移的坡道落地。
  - `stall-scene.ts`：凳子布局与 `stoolSeat`/`hitStool`；换层规则 `heldBox`/`clearOfTable`/`routeHand`；`screen`、`floorAt` 坡道、`atStall`、实时 `environment()`；导出 `FRONT_FLOOR_Y`/`STALL_SPAN`。
  - `action-library.ts`：`goSit`/`swingLegs`/`waitForCustomers`/`returnToStall`；`holdLocal`/`reach`/`grab` 的层级参数；`walkTo` 超时按距离放宽。`jade-actions.ts`：掏/收切割机、托盘、换料声明层级；`SHOW_WAIT`。
  - `brain.ts`：开张坐着、营业间隙回凳子等客、起身干活、打瞌睡条件、不在摊位就回摊。
  - `compositor.ts` / `character-painter.ts`：画凳子与 `legHalo`；`contentBounds`；影子与调试地面线用 `floorAt`。
  - `living-app.ts`：铺满工作区并每 2 s 复查、固定缩放 2.6、摊位位置（`localStorage["florkpet.living.stall"]`）与拖动、跟随画布、整窗指针事件（含 `lostpointercapture`）、`renderFrame`、`focus`/`unfocus` 整画布调试视图。
  - `dev-panel.ts` + `living.css`：开发面板可收起并记住；`assets.ts`：凳子贴图。
- 证据：`npx tsc --noEmit` 通过；`npx vitest run` 17 个文件 129/129；`pnpm build`、`cargo check`、`cargo build`（debug）通过；浏览器 1600×900 逐段核对（坐凳循环、满屏抛、远处落地后回摊、拖桌子、真实鼠标拖动后刷新位置保持）；调试版实机核对（1920×1032 工作区、60 fps、穿透、画布跟随、控制台与日志无错误、资源占用实测，见 ADR-004 §4）。调试实例用完已关闭。
- 实机调试方法（不要重新摸索）：Vite 在 1420 运行时于 `src-tauri` 执行 `cargo build`，以环境变量 `WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS=--remote-debugging-port=9333` 启动 `src-tauri/target/debug/florkpet.exe`；`http://127.0.0.1:9333/json` 取页面 websocket，用 Node 的全局 `WebSocket` 发 CDP：`Runtime.evaluate`、`Page.captureScreenshot`、`Performance.getMetrics`；`Runtime.enable` + `Log.enable` 会回放已有的控制台消息。窗口铺满桌面后用户可能正在用真鼠标玩：只做只读采样，不注入输入。用完按 PID 关掉调试实例（它开着调试端口）。
- 不要重复的工作：换层规则、坐姿支撑、按整个身体撞墙撞顶、坡道不瞬移、拎着时画布只扩不缩都已有测试；不要退回“按根点算墙”“按目标位置推断层级”。
- 追加 `TASK-LIVING-LEGS-001`（同日，用户反馈走路时膝盖朝后）：腿的弯曲侧改由 `CharacterMotor.kneeSide` 按身体实际前方（面朝 + 整体旋转）带滞回选择，站、走、坐、跳、拎着、倒挂都朝嘴的一侧；`restPose` 用 `kneeBend(facing)`。新增 `tests/living/knees.test.ts`（6 项）：旧规则下全部失败，只取 `-mirror` 时倒挂失败。证据：tsc 通过；vitest 18 个文件 135/135；`pnpm build` 通过；浏览器接触印样核对走路、坐凳、倒挂。见 ADR-004 §6。
- 提交：赌石摊营业（ADR-003）、本轮三项（ADR-004）与膝盖修正已应用户要求一并提交到 `prototype/physics-feel`（未推送，提交号见 `git log`）。
- 尚未做：真实鼠标手感、125%/150% DPI、多显示器（`TASK-ARCH-LIVING-002`）；降帧节能（`TASK-LIVING-PERF-001`）。

## 历史续接点：`TASK-LIVING-JADE-001`～`006`（2026-12-13）

- 决策：[ADR-003](docs/decisions/ADR-003-jade-business.md)（DEC-011）。设计依据为正式仓库 J0/J1/J4 文档；正式仓库、原始美术目录、`references/AI-Live-Overflow` 均未修改。
- 代码：
  - 新增 `src/living/jade/`：分支与配方目录（`catalog.ts`）、玉料单次抽样与读数（`material.ts`）、多边形切分（`geometry.ts`）、工件/切面/取料留洞（`piece.ts`）、成品形状（`products.ts`）、材质栅格化（`texture.ts`）、程序化绘制（`jade-painter.ts`）。
  - 新增 `src/living/motion/jade-actions.ts`：看石、擦窗、切石（4 种切法）、22 种工序、展示、清扫/敲解、换料、营业调度 `nextBusinessStep`、可重入收尾 `settleCut`。
  - 新增 `src/living/devtools/jade-gallery.ts`（`living.html?jade` 图鉴）、`src/living/devtools/contact-sheet.ts`（开发用接触印样 `__living.sheet`）。
  - 修改：`motor.ts`（弯腰改为查表几何求解；世界钉点目标的 `pinned` 标记）、`action-library.ts`（`place` 放完放手、`walkTo` 先放开空手钉点、`cleanup` 复位）、`props.ts`（实例握点 `regrip`、`restFor`、`flipHeld`）、`stall-scene.ts`（布局、工具、`WorkState`、`forced`）、`effects.ts`（喷水/火花/碎屑/飘浮贴图、工件气泡）、`compositor.ts`（工件与托座分层、切割机托槽前沿）、`images.ts`（只等 `onload`）、`brain.ts`（营业调度、展示计时）、`dev-panel.ts`、`living-app.ts`（`?stone=` 固定分支、`advance`/`focus` 调试、营业读数）、`main.ts`、`assets.ts`。
  - 测试：新增 `tests/living/jade-business.test.ts`（26 项）；`living-rig.test.ts` 改一处（`scene.stone`）。临时探针 `jade-probe.test.ts` 与打断探针已删除。
- 证据：`npx tsc --noEmit` 通过；`npx vitest run` 14 个文件 112/112 通过；`pnpm build` 通过；浏览器固定步长推进 + 接触印样逐工序目检（看石、擦窗、5 种分支的切法与开面反应、19 个配方的关键工序与成品特写、废料清扫、裂料敲解）；无人干预营业 15 分钟完成 3 单半。
- 浏览器调试方法（不要重新摸索）：`living.html?stone=<分支ID>&still&nodev`；控制台 `__living.brain.perform("jadeCut")`、`__living.advance(秒)` 冻结实时循环并按固定步长推进、`__living.focus(x, y, 倍数)`、`__living.sheet.snap(标签, x, y, 倍数)` / `.show(列数, 起始, 张数)`；配方可在切开后写 `__living.scene.work.recipe = "rcp_..."` 强制。浏览器面板隐藏时页面计时器被节流，先显示面板。
- 不要重复的工作：弯腰求解、托盘单手展示、取料留洞、画线衬底、`settleCut` 打断恢复、`craftStep` 不依赖主料、展示计时都已修好并有测试或截图证据，不要回退。
- 尚未做：用户目检（`TASK-LIVING-JADE-007`）；音效；雕件细节；本轮代码未提交（用户未要求提交）。

## 历史续接点：`TASK-ARCH-LIVING-001`（2026-12-13）

- 决策与诊断：[ADR-002](docs/decisions/ADR-002-living-rig.md)（DEC-010）。
- 代码（全部为新增文件，未覆盖任何既有未提交代码）：
  - `src/living/core/`：向量数学、二阶动力学（`Dyn1`/`Dyn2`、`SPRING` 预设）、可复现随机与噪声。
  - `src/living/rig/`：母版地标模型、袜子形身体形变与嘴部缺口、软管四肢、姿态向量、纯函数 `solveCharacter`。
  - `src/living/motion/`：表情与手势、`CharacterMotor`（120 Hz 运动层）、协程运行时、动作库（打灯看石、放大镜、吹口哨、东张西望、伸懒腰、打瞌睡、挥手、溜达、被戳、落地、惊醒）。
  - `src/living/behavior/brain.ts`：注意力、抚摸、戳的升级、拎起/落地反应、空闲调度、打瞌睡。
  - `src/living/scene/`：摊位布局、道具（握点/瞄准/归位）、气泡与粒子。
  - `src/living/render/`：角色画笔、漫画标记、合成器（桌子遮挡、光束透石、放大镜放大、像素风）、贴图与 alpha 掩码。
  - `src/living/app/living-app.ts`：固定步长主循环、输入、复用 Phase 1 `PassthroughController` 的轮廓穿透、开发面板。
  - `living.html`、`src/living/main.ts`、`src/living/living.css`、`tests/living/living-rig.test.ts`。
- 修改的既有文件（仅两处；改前 `git diff` 为空，内容与 HEAD 一致）：`vite.config.ts` 增加 `index.html`/`living.html` 双入口；`src-tauri/tauri.conf.json` 窗口增加 `"url": "living.html"`（删掉这一行即回退到旧入口）。
- 证据：`npx tsc --noEmit` 通过；`npx vitest run` 13 个文件 86/86 通过（新增 16 项）；`pnpm build` 通过并产出两个入口；浏览器预览按固定步长推进后逐段截图核对；Tauri debug 构建冒烟（WebView2 远程调试）确认加载 `living.html`、外壳接线、命中判定正确、日志无错误，检查后已关闭进程。
- 不要重复的工作：表情图集（`living.html?gallery`）、打灯看石、放大镜、拎起/抛出/落地、抚摸、连戳都已逐段截图验证；手的桌沿换层路径点和“够不着就弯腰”的积分已经修好，不要回退成固定局部坐标。
- 已修的视觉逻辑问题：软管最多弯成半圆（更近时压缩），放大镜随行手位改为 `MAGNIFIER_CARRY`，困惑/恼火/担心三个手势目标移入可达范围；抛出限速 460 + 天花板反弹 + 拖拽目标限制在可见世界内。
- 尚未做：用户用真实鼠标的实机验收（`TASK-ARCH-LIVING-002`）；切石/画线/称重的协程迁移；音效；DPI 实测；本轮代码未提交（用户未要求提交）。

## 最近完成点

- `TASK-ANIM-PIXEL-V3` 顺利完成：
  1. 依据 `老板本体/FLORK_MOUTH_EXPRESSION_LOGIC.png` 将嘴部与面部逻辑正式规范化，镜像至 Godot 工程并输出 `docs/FLORK_FACE_AND_MOUTH_GUIDE.md` 与 `docs/FLORK_EXPRESSION_ATLAS.png`（包含 15 个表情及 正确 Head Opening vs 错误悬浮卡通嘴 权威对比）。
  2. 资产扩充与 10 大展示分支全览：输出 `docs/JADE_RESULT_ASSET_CATALOG.png` 与 `docs/JADE_RESULT_MAPPING.md`，覆盖原石到成品的连续形态逻辑。
  3. 动画重绘：Base 56 帧、10 个 Showcase 各 12 帧、Return 12 帧，总计 188 张独立绘制无损 PNG，硬 Alpha 100% 达标；单次完整播放严格为 56 + 12 + 12 = 80 帧（约 14.0 秒）。
  4. 交付全套故事板与演示：`docs/STONE_CUTTING_V3_STORYBOARD.png`、`docs/STONE_CUTTING_V3_BRANCH_OVERVIEW.png`、`docs/screenshots/v3/stone_cutting_v3_branch_flow.png`、`docs/STONE_CUTTING_V3_PREVIEW.gif`。
  5. Godot 接入与实机全绿验证：23 动画注册零错误、500 次抽样 100% 覆盖 10 分支、固定指定分支调试正常、运行时动态改权生效、动态点击穿透凸包全覆盖、单次 80 帧推进链路实测跑通、V1 与 V2 完好向后兼容。详细报告见 `docs/STONE_CUTTING_V3_REPORT.md`。

- `TASK-WORKTREE-001` 已按用户决定处置：穿透实验保存在 `spike/window-passthrough`（`86da320`），`prototype/physics-feel` 工作区回到 `17cd209` 干净基线。
- 穿透机制定案并落地（DEC-008）：整窗 `setIgnoreCursorEvents` 切换 + Rust 侧 `GetCursorPos` / `ScreenToClient` 轮询喂光标。`WM_NCHITTEST` / `HTTRANSPARENT` 因只对同线程窗口生效而被否决（证据见 ADR-001 §4.1）。
- 新增系统托盘退出（右键菜单 → 退出 FlorkPet）与 `tray-icon` feature。
- 新增 `PassthroughController`：滞回（进入 4 px / 离开 10 px）、最小切换间隔 30 ms、拖拽锁定、初始为穿透。
- 新增单元测试 `tests/window/passthrough-controller.test.ts`（5 例，覆盖恢复交互、滞回、拖拽锁定、抖动节流）。
- `vite.config.ts` 的 dev server 绑定改为 `127.0.0.1`：本机 Vite 8 只监听 `[::1]`，导致 `tauri dev` 等前端就绪 180 s 超时失败。
- 删除了 `VERIFIED_WINDOW_SHELL_CAPABILITIES`（无人引用，且曾被写入未验证的 `trayExit`/`hitRegionPassthrough` 声明）。
- 第一批“赌石摊老板”风格锚点素材已交付：`assets/flork-asset-pack/`，包含9个独立512×512 RGBA透明PNG、9个对应SVG源稿、`manifest.json` 与说明文档。
- 锚点批次覆盖围裙、手电筒、小切割机、普通灰皮原石、半开窗带绿原石、帝王绿切面石、`等客中...` 气泡、`出绿了！！！` 气泡和 `随便看看` 招牌。
- 线宽已按 `老板本体/flork.svg` 的视觉参考从初版收窄为8 px主线；PNG已重新导出并检查透明像素。
- 用户要求对第一批素材进行 style correction + vector cleanup；已先重绘3个锚点：`raw_stone_gray`、`raw_stone_half_open_green`、`stone_cutter`。
- 三个返工PNG已重新导出为512×512 RGBA，并验证SVG path均闭合、无 `fill="none"` 开放构造线、透明通道正常。
- 本轮继续清理 `apron`、`bubble_waiting`、`bubble_green_hit`：删除围裙顶部无语义绿色弧线，删除两个气泡中的弧线和孤立点；`bubble_green_hit` 仅保留明确的绿色 sparkle。
- 三个PNG已重新导出为512×512 RGBA；预览确认气泡文字、边框和透明边距保持清晰。
- 第一批风格确认后，已新增第二批首轮10项样稿：`magnifier`、`marker_pen`、`spray_bottle`、`digital_scale`、`stone_basket`、`stone_white`、`stone_light_green`、`stone_purple`、`bubble_checking`、`bubble_fail`。
- 10个新增素材均为512×512 RGBA透明PNG与对应闭合SVG；未编辑第一批已通过素材文件。


## Phase 2 首轮完成点

- 已在现有 Tauri 桌宠窗口接入 Workshop Scene，共用 `-45 -30 230 205` scene viewBox；运行时加载灰布桌、原石、手电筒、记号笔和电子秤。
- 已建立 runtime SVG 工作副本的 `flork__animation`、upper/forearm/hand nested groups、shoulder/elbow/wrist/hip anchors 和 hand attachment。
- 已实现 `CharacterRig`、`JointController`、`AnimationDirector`、`AnimationRegistry`、`AttachmentPoints` 与 `WorkshopScene`。
- 已实现 `Idle` 循环、`Reach`、`Pickup`、`Place`、取消、Reset、唯一 active timeline 和 dev-only Animation Playground。
- Pickup → Place smoke：binding 从 `raw_stone → hand_right` 到 `none`，原石最终恢复 `translate(78 111) rotate(0) scale(1)`；快速连续触发后 RESET 无漂移。
- production preview smoke：Playground、physics tuning 和 debug overlay 均不可见。
- `老板本体/flork.svg` SHA-256 仍为 `2E9FDFBFF6E96869A2E1BC4700FB71F1B99AE406D882F6B8020BF020FA69B7FA`。
- 证据与边界见 [ANIMATION_RUNTIME.md](docs/ANIMATION_RUNTIME.md)。

## 动画知识基础设施完成点

- 已建立 `.omp/skills/` 下五个 Flork Skill：空间、身体力学、道具接触、SVG/GSAP、视觉 QA；每个包含项目级 `references/`。
- 已逐字节引入官方 `gsap-core`、`gsap-timeline`、`gsap-utils`、`gsap-plugins`、`gsap-performance`，固定 upstream commit 和 MIT License；未安装新 npm 包。
- 已建立 `docs/animation/`：场景空间契约、身体力学、道具模型、运动原则、QA 协议、Skill 路由、来源/License、动作模板、OMP 发现报告、Phase 2.1 计划。
- `.omp/agents/animation-director.md` 已验证 `autoloadSkills` 加载全部10个 Skill，工具集只读；`AGENTS.md` 仅增加精简路由，不复制专业知识。
- fresh OMP launch 发现全部10个项目 Skill；standalone `omp read skill://...` 的解析不一致已记录并报告，不伪装为通过。

## Phase 2.1 空间与动作重构完成点

- 空间契约与语义锚点落地：`src/animation/spatial-foundation.ts` 导出经可见轮廓测量的 `groundAnchorY` (`120.8`)、`characterFootLeft/Right`、`tableTopBackY` (`60.73`)、`tableTopFrontY` (`80.00`)、`workSurface` 以及 `stoneRestAnchor` (`88.0, 74.07`)。
- 分层与遮挡重构：统一在 `public/assets/rigs/flork.svg` 内建立 `flork__root`（双腿与躯干，在桌后）、`workshop__table_layer`（桌子与桌布，遮挡双腿）、`workshop__props_layer`（桌面静止道具）、`flork__arms_root`（双臂在桌面前方探出）和 `workshop__held_layer`（手持道具层）。
- 手臂真关节拆分：肩腕中点 `(103.46, 58.95)` 拆分上臂与前臂，圆头端点无缝重叠，静止状态与原始 Flork 线条 100% 吻合，同时支持肘部顺时针真实屈曲（+108°）与肩部协同。
- 连续道具接触模型：实现 `Reach → Contact → Grasp → Lift → Hold` 与 `Move → Lower → Contact → Release → Settle`。接触前石头保持静止，抓取瞬间空间无缝衔接（位移差 0），抬起时跟随手部，放置时先触碰桌面再解绑释放，无瞬移、无悬浮、无穿透。
- 增强 Playground：新增 Scrub 进度条与时间显示（`0.75s / 1.65s`）、速度切换（`0.25×` / `0.5×` / `1×`）、骨骼/抓取点 Overlay 开关、道具显式状态（`RESTING ON SURFACE` / `APPROACHING` / `CONTACTING` / `HELD`）指示。
- 自动化测试全覆盖：新增 3 个测试文件，总测试套件增至 7 个文件、25/25 单元测试全部通过。
- 视觉验证：已在 Windows 11 实机 Tauri 透明窗口中捕获 Idle、Reach、Contact、Lift、Hold、Place 完整姿态，老板自然立于桌后，遮挡与工作区比例正确。

## Phase 2.2 角色柔性 Rig 与布局编辑器完成点

- Tauri 单实例聚焦落地：引入 `tauri-plugin-single-instance = "2"`，第二实例启动时通过 Windows API 聚焦现有窗口并恢复最小化，进程计数保持为 1，杜绝重复重叠窗口。
- 交互式场景布局编辑器：实现 `src/devtools/scene-layout-editor/scene-layout-editor.ts`，支持 Flork 角色、桌子、原石、手电筒、记号笔、电子秤的直观拖拽、等比例缩放手柄、精确数值微调、对象选中边界与锚点、地面线/桌面线/工作面辅助线、Reset All、Undo/Redo 历史栈。
- 空间约束与配置持久化：子锚点随父对象 Transform 联动，Pickup/Place 自动取更新后的对象坐标；新增 `load_scene_layout` / `save_scene_layout` 命令保存版本化配置到磁盘（浏览器环境回退 localStorage）。
- 编辑模式与窗口拖拽隔离：进入布局编辑模式时锁定交互防止穿透，并暂时屏蔽窗口拖拽事件，退出编辑模式后完全恢复正常桌宠交互与穿透。
- 柔性三次贝塞尔角色 Rig：实现 `src/animation/curve-deformation.ts`，由 GSAP 控制曲线锚点与控制点，肩肘腕形成 C1 切线连续的复合三次贝塞尔曲线，彻底消除了分段旋转时的三角形阴影与折断感；躯干采用二次脊柱曲率柔性弯曲模型，前倾与后仰自然无断点，静止状态与原始 Inkscape 手绘线条 100% 吻合。
- 动作重调：基于柔性 Rig 重新打磨 Idle（呼吸起伏）、Reach（柔和延伸）、Pickup（前倾抓取与后仰提重）、Hold（平稳持握）、Place（触桌释放）。
- 测试全通过：单元测试扩展至 9 个文件、36/36 测试全部通过，构建通过，实机 Tauri 透明窗口与桌面截图已归档。


## 已实测证据（开发构建，Windows 11 Build 26300，100% 缩放）

| 项 | 结果 | 方法 |
|---|---|---|
| 光标喂给前端 | 前端算出的客户端 CSS 坐标与 OS 光标位置完全一致（0 误差） | 临时页面探针方块 + 截图定位 |
| 命中区域 | 椭圆 ∪ titlebar ∪ dev 面板；水平/垂直扫描边界与 manifest 椭圆一致（±30 px 网格分辨率） | `WindowFromPoint` + 顶层祖先窗口比对 |
| 透明区穿透 | 角色外点击由下层窗口接收（H-02/H-03） | 同上 |
| 穿透后恢复交互 | 穿透态再次进入命中区即恢复（H-04） | 50 次循环 0 失败 |
| 拖拽 | 拖动 120×100 px，角色位移 112×94 px（差值来自亮像素掩码噪声） | 截图质心比对 |
| 快速拖拽离开命中区与窗口 | 松手后正常回落；命中区随 body offset 精确跟随（预测 (695,451)，实测 INTERACTIVE） | 563 px / ~25 ms 拖拽 + 扫描 |
| 50 次交互/穿透切换 | 0 次失败；5 次最小化/恢复后窗口均可见 | 脚本循环 + `WM_SYSCOMMAND` |
| 透明区视觉 | 透明区采样点与关闭应用后的桌面截图逐像素一致，无黑底 | 截图差分 |

## 发布产物复测（`target/release/florkpet.exe`）

完整结果见 [ADR-001 §5.5](docs/decisions/ADR-001-window-shell.md)。要点：

- V-01..V-04、H-01..H-05、D-01、§3.4 轻量矩阵、E-01/E-02、§3.6 资源基线全部 PASS。
- 透明区（左/右/下三条边带共 224,449 px）与桌面基线最大差 6、>30 的像素 0；50 次切换后复测相同。
- 命中区实测 = body 椭圆 + 4 px 外扩 ∪ titlebar；dev 面板在发布构建中不存在，其矩形不再计入。
- 资源：idle CPU 0.4–0.5%、拖动 0.2–1.9%；florkpet private 8.1–8.2 MB、WS 29.6–29.7 MB；WebView2 子进程 WS 126–130.5 MB，采样期间无增长。
- 托盘退出：UIA 名称 `FlorkPet`（位于 Win11 溢出面板），菜单项 `退出 FlorkPet`，激活后进程计数 0。
- 观察：4 次启动中有 1 次窗口落在 (1141,419)（预期 (580,166)），连续 3 次重启未复现；窗口位置/工作区边界属 Phase 4。

## 未完成 / 不能声称通过

- D-02/D-03（125%/150% 缩放）：需手动改 Windows 显示设置后执行，见 ADR-001 §5.4-B。
- 多显示器坐标（本机只有单显示器 1920×1080）。

## 资产包续接点

-2. `TASK-ANIM-PIXEL-A1` 切石头逐帧动画已完成 Gate B（40 帧完整动作组补齐与 Godot 资源导出）：
   - 10 张 Gate A 关键帧 100% 比特级无损继承（0 像素差异），保持经用户核准的“舌头自左边嘴角向斜左上方舔舐左上唇”专注神态；
   - 补全 30 张过渡帧，动作涵盖探身取机(F01-08)、前送落桌与物理冲击(F09-15，桌沉1px/玉石跳2px)、推石进槽与神态渐进(F16-21)、飞屑切割抛物线(F22-31，含火花与翠斑)、关机取石与惊喜翻面(F32-35)、帝王绿透光与4角星芒高光衰减(F36-40)，并在 F40 形成平稳温和微笑收尾定格；
   - 已导出完整 40 帧透明 PNG 序列（`frames/frame_01.png` ~ `frame_40.png`）、5列×8行 Storyboard 看板（4X/1X）、40 帧动态预览 GIF、Godot 适配 Spritesheet（`stone_cutting_sheet.png` 1920×700 + `stone_cutting_sheet.json`）与完整时间轴文件（`timeline.json` / `timeline.md`）；
   - 当前在 40 帧完成节点停止，等待用户最终验收，验收后进入 Phase A2（Godot 接入验证）。
-1. `TASK-ASSET-PIXEL-001` 已完成 45° 角色重绘与第一批核心组件空间物理重构：
   - 角色层面：按 `老板本体/flork.svg` 重绘为标准 **45° 侧前方主视角**，吻部突出、下巴内收、3/4非对称眼神、长横线嘴角与软线条手臂。
   - 组件层面：按用户指令完成第一优先级 10 大类组件的精致度重绘与空间物理修正：
     ① 统一 3/4 俯斜视角（30°~35°），桌板具备 15 px 真实进深与 5 px 实木厚板，桌布拆分为台布 runner 版与下垂 drape 版；
     ② 机器与仪器（切石机、电子秤）具备顶面/侧面三维厚度，切石机锯片、称盘呈透视椭圆；
     ③ 原石具有风化砂壳、切线规划与开窗起荧；翡翠蛋面呈 3/4 椭圆、水头通透、双点高光；手镯呈透视椭圆环；
     ④ 手电筒与放大镜具备真实桌上平放/支点接触，六角防滚圈与镜圈柄尾稳固着桌；
     ⑤ 招牌改为稳固三角木斜撑底座；气泡采用柔和像素倒角与阴影；
     ⑥ 所有桌面组件均具备标准落桌接触基线（Contact Line）与贴地遮挡阴影（Contact Shadow），彻底消除悬浮与漂移。
   - 交付物：`COMPONENT_AUDIT.md`、`PIXEL_COMPONENT_SPACE_GUIDE.md`、重构组件 PNG、总览板 `COMPONENT_SHOWCASE.png`；按用户反馈精确修正 `SPATIAL_ASSEMBLY_TEST.png`（招牌移至左侧空地，牌子底脚与桌子前腿底脚严格共线对齐在同一水平地面基准线 Y=114，附带纯净实景版 `SPATIAL_ASSEMBLY_TEST_clean.png`）。
0. `TASK-ASSET-HANDDRAWN-002` 已完成：四张新增手绘总图按内容确认后，生成 `assets/flork-asset-pack/png/handdrawn_v2/` 内37个独立RGBA PNG、`CONTACT_SHEET.png`、`ASSET_MANIFEST.csv`、`ASSET_MANIFEST.md`、`ASSET_EXTRACTION_REPORT.md` 与 `qc.json`。
1. 最终检查已通过：37/37 文件存在且唯一；RGBA、Alpha 0/255、四边透明、透明RGB清零；四张原图哈希与提取时一致。原始总图和旧资产目录未被覆盖。
2. 需人工复核但已明确记录的项目：`bubble_cutting.png` 右侧边缘、`raw_stone_open_green.png` 主石+切开片段组合、`table_gray_cloth.png` 家具完整轮廓。详见 `ASSET_EXTRACTION_REPORT.md`，不要将这三项复核重复解释为自动通过。
3. Anchor 01 清稿保持6/9完成；`flashlight`、`imperial_green_cut_stone`、`sign_browse` 未改动。
4. 第二批首轮样稿已完成10/28；先等待用户确认这一批是否完全继承STYLE ANCHOR，再继续其余扩展项。
5. 不修改已通过第一批素材，不新增未列入当前扩展计划的内容。

## 精确续接点

1. `TASK-P3-CHAIN-006` 已完成（2026-11-07）：笔尖 -19°（用户调校）；推石/拿石全部改为实时连续性绑定（石头永不闪现到手上）；原石推到秤后方（底部在灰桌布、图层在秤下、颤动基准 = 推送后位置——修复了颤动窗口石头闪回初始位的缺陷）；切割窗口原石组 re-append 到切石机组后（石头视觉在机器前方）；开窗石由左手单手收回平铺在秤后（props 层被秤遮挡）→ 双手抱机归位原方位。
2. `TASK-P3-CHAIN-005` 已完成（2026-11-07）：记号笔拆体/帽（marker_cap 常驻桌面）；切线 = 石右缘黑虚线画进石头对象组（随推/滑/切全程移动）；切石链 v4 编排 = 双手推石到秤后 → 桌后抱机落老板正前（颤动）→ 右手扶机左手持石凑近砂轮 → 进给切割 → 左手单手收回开窗石到秤后 → 双手抱机归位原方位原图层；画线按钮并入"画线切石链"（26.0s）。
2. `TASK-P3-CHAIN-004` 已完成（2026-11-07）：marker_pen.png 按连通域拆分为 marker_body/cap（笔帽=新对象 marker_cap 常驻桌面）；画切线改为石头右侧边黑色虚线（clip 揭示顺笔尖轨迹）；切石链 v3 全编排——左/右手接力推石让位、双臂下桌抱出 2× 切石机、落桌颤动、接力滑石入托盘、进给切割、举开窗石+左手掏放大镜观察、依次归位（机/开窗石入 stash）、左手从桌后摆新原石回静止位；手臂下潜 = 整条臂 animation 组 z-order 移入 stash 层（CTM 不变）。
2. `TASK-P3-CHAIN-003` 已完成（2026-11-07）：新增 `workshop__stash_layer`（老板后/桌前）与 `chains/prop-storage.ts`（STOW_SPOTS/applyStowState/applyPropStorage）；手电链 v3 与切石链 v2 改为"桌后掏出→使用→归位"全流程，图层 stash↔held/props 在道具完全离开桌沿处切换（无跳变）；切石机 definition scale 2（静置态仍 1.25 不受影响），落桌触发 updateTableShake 阻尼颤动（桌+秤+石+笔同抖）；标记链不变（笔在桌面白名单内）。
3. `TASK-P3-CHAIN-002` 已完成（2026-11-07）：共享原语抽到 `chains/chain-kit.ts`（solveArmForHandTarget 等，手电链 re-export 兼容）；新链 `chains/marking-stone-chain.ts`（渐进画线：SVG dash 揭示与笔尖同路径采样）、`chains/cutting-stone-chain.ts`（拿石→托盘定位→进给→开窗换石，可见底边对齐 + 尘埃遮罩，随机品质留待 computeCuttingPlan 的 swap 步替换）、组合链 `chains/chain-mark-cut.ts`（18.3s）。全部从实时 rest 变换读布局。
2. stateOnly 道具（切石机/开窗石/碎屑）由各链 prepareFor + 状态机显式控制可见性；loop 回绕时原石自动复原（纯时间函数）。
3. 最新证据：77/77 测试（新增 16 项：锚点/路径/进给/换石对齐/相变/三链导演集成）、build 通过；实拍验收帧——画线中（笔斜握 nib 朝石）、画完（石顶绿线）、搬运、切割（机器+原石+手在石顶）、开窗（绿石 HELD）、放回（开窗石留托盘）。
4. 下一安全动作：按用户反馈微调节奏/幅度；新链按 CHAIN_INTERFACE.md 接入清单扩展。
5. 边界：未做打磨/销售/随机品质/营业状态机（TASK-P3-STATE-001 仍 TODO）；手电链与用户场景布局未被覆盖。
6. `TASK-P2-RIG-001` 与 Phase 1 D-02/D-03 仍未完成。

（已完成并由用户确认：§3.4 10 分钟混合使用无异常；物理鼠标托盘退出成功。）

## 不要重复

- 不重新实现或重新调参 Prototype P physics。
- 不再回退 `TASK-WORKTREE-001`（已完成）；`spike/window-passthrough` 仅作存档，不合并。
- 不把 `WM_NCHITTEST`/`HTTRANSPARENT` 当作可用升级路线。
- 不重新推导光标坐标换算（已实测一致）。
- 不重跑已完成的可自动执行验收项（结果见 ADR-001 §5.1/§5.5）。
- 不自动扩展到 walking、stall、cut、particles、AI 或 installer。

## 运行状态

- 本轮保留原生开发预览：服务 `flork-states-native` ready；最终 OS 查询为 `src-tauri/target/debug/florkpet.exe`，PID `43056`。服务与进程状态仅为2026-11-05采样，续接时重新查询，不盲启第二实例。
- 本轮生产 renderer preview（1425端口）已停止，测试浏览器句柄已释放；`target/release/florkpet.exe` 未在本轮重新构建，不把renderer smoke当作native release验收。
- 验证脚本位于 `%TEMP%`：`florkpet-verify.ps1`（探测/截图/拖拽）、`florkpet-stability.ps1`（循环矩阵）、`florkpet-uia.ps1`（任务栏/托盘枚举）、`florkpet-tray.ps1`（托盘键盘路径）、`florkpet-resources.ps1`（资源采样）、`florkpet-monitors.ps1`（显示器布局）。它们不属于仓库内容。
