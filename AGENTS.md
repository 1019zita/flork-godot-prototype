# FlorkPet 项目协作约定

本文件定义本仓库的项目管理入口和跨会话恢复规则。产品架构、开发阶段和平台验收标准分别以 `docs/ARCHITECTURE.md`、`docs/ROADMAP.md` 和 `docs/decisions/` 为准。

## 管理文件职责

- `ACTIVE_TASKS.md` 是唯一的未完成任务队列。新增、暂停、取消、完成或改变优先级的任务必须先记录在这里。
- `CHECKPOINT.md` 记录当前精确续接点、已经完成的证据和下一次开始前不能重复做的工作。
- `PROJECT_STATUS.md` 记录项目总体阶段、已通过的 gate、当前风险和工作区状态。
- `DECISIONS.md` 是根目录决策索引；具体技术决策应链接到 `docs/decisions/` 下的 ADR。

## 状态约定

任务使用以下状态：`[ ] TODO`、`[~] IN_PROGRESS`、`[x] DONE`、`[!] BLOCKED`、`[?] DECISION_REQUIRED`、`[-] CANCELLED`。

优先级使用 `P0` 到 `P4`：P0 为管理正确性或阻塞性问题，P1 为当前阶段 gate，P2 为下一阶段核心工作，P3/P4 为内容扩展和可选工作。

不得根据聊天历史猜测下一步。恢复工作时，先读 `ACTIVE_TASKS.md`，再读 `CHECKPOINT.md`，最后核对 `PROJECT_STATUS.md` 与 Git 工作区。

## 本项目特殊约束

- 原始美术目录和 `references/AI-Live-Overflow` 不得被管理文档或实现任务覆盖。
- 当前项目是 Windows 桌面应用，没有服务器运行目录；桌面验证使用仓库命令、Tauri 进程和人工验收证据记录。
- Prototype P 已完成并收编。没有用户明确指令时，不自动开始 Phase 1，也不扩展到 idle、walking、stall、cut、particles 或 AI。
- 工作区中已有的未提交代码必须先核对归属和意图，再与后续任务合并或拆分；文档任务不得顺手清理或重写它们。

## 动画 Skill 路由

动画专业知识位于项目级 `.omp/skills/`，不要复制回本文件：

- 场景布局、坐标、锚点、Bounds、遮挡 → `animation-spatial-foundation`
- 人物姿势、重心、支撑、Reach / Bend / Turn / Lift → `character-body-mechanics`
- 人物与道具接触、Attach / Detach、状态和连续性 → `prop-contact-interaction`
- SVG 层级、Pivot、关节、IK、GSAP 生命周期 → `svg-rigging-gsap`
- 动画检查、采样、慢放、逐帧、A/B 和人工视觉验收 → `animation-visual-qa`
- GSAP 实现按任务组合 `gsap-core`、`gsap-timeline`、`gsap-utils`、`gsap-plugins`、`gsap-performance`

项目可选的只读 `.omp/agents/animation-director.md` 使用 `autoloadSkills` 组合上述能力。新会话优先按任务显式调用 `/skill:<name>`；不要修改全局 Skills 或 `config.yml`。本阶段只建设知识和 QA 方案，不据此自动修改 Workshop Scene、SVG、PNG 或 GSAP runtime。
