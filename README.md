# FlorkPet

Windows 桌面 Flork 桌宠，当前完成 Prototype P 手感验证及其正式模块收编。正式 Phase 1–4 尚未开始。

## 开发运行

```powershell
cd C:\Users\ASUS\Desktop\flork
pnpm install
pnpm tauri dev
```

开发构建会显示右侧 Physics Tuning 面板。生产构建不装配该面板。

## 验证

```powershell
pnpm test
pnpm build
cargo check --manifest-path src-tauri/Cargo.toml
```

架构与阶段边界见 `docs/ARCHITECTURE.md` 和 `docs/ROADMAP.md`；Prototype P 的参数与收编处置见 `docs/PROTOTYPE_P_CONSOLIDATION.md`。

## 项目管理

- [ACTIVE_TASKS.md](ACTIVE_TASKS.md)：唯一未完成任务队列
- [CHECKPOINT.md](CHECKPOINT.md)：跨会话精确续接点
- [PROJECT_STATUS.md](PROJECT_STATUS.md)：总体阶段、验证事实和风险
- [DECISIONS.md](DECISIONS.md)：决策索引
