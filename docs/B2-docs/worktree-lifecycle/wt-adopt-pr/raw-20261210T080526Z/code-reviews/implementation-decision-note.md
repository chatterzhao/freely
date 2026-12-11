---
issue_id: I-20261210T080526Z-A
issue_path: docs/B2-docs/worktree-lifecycle/wt-adopt-pr/raw-20261210T080526Z/issues/I-20261210T080526Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T080526Z-A
- issue_path: docs/B2-docs/worktree-lifecycle/wt-adopt-pr/raw-20261210T080526Z/issues/I-20261210T080526Z-A.md

## Implementation Decision Note

- decision: 在 wt-adopt-pr 内拆分 SELF_ROOT（工具根，FREELY_ROOT 覆盖 + 脚本相对 5 级）与 DEV_PROJECT_ROOT（cwd git 根），逐处替换 ROOT_DIR；测试 fixture 拆成 install-root / user-project 分离场景。
- why_this: 直接修复生产路径层级错误与用户项目场景双根混淆；命名与 raw-20261210T102417Z 的 freely_root/dev_project_root 约定对齐；所有 gate 保持不变。
- alternatives_considered: 仅改退级到 5 级（不修双根，否决）；由 bin/freely 注入两个根（外溢调用契约，否决）；等 #5292 全仓统一（周期长，改为依赖排序）。
- boundary_non_goals: 不做全仓根命名统一；不改 wt-create/bin/freely 分发；不碰 FREELY_HOME 读写分叉；不放宽任何 gate。
- residual_risk: FREELY_ROOT 在生产未注入时依赖脚本相对 5 级默认值，已与 runtime/freely 的 SELF_ROOT 一致；stub adapter 仅覆盖必要 action，真实 adapter 由既有测试保证。
