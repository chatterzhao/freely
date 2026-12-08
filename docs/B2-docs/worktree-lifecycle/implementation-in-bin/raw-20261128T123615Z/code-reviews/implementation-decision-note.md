---
issue_id: I-20261128T123615Z-A
issue_path: docs/B2-docs/worktree-lifecycle/implementation-in-bin/raw-20261128T123615Z/issues/I-20261128T123615Z-A.md
phase_state: completed
---

- issue_id: I-20261128T123615Z-A
- issue_path: docs/B2-docs/worktree-lifecycle/implementation-in-bin/raw-20261128T123615Z/issues/I-20261128T123615Z-A.md

# Implementation Decision Note

- decision: 把 `freely-review`/`git-worktree-guard`/`issue-index`/`test-pre-merge-selfhost` 从 bin/ 移到 scripts/ 对应目录，bin/ 改为 exec delegate wrapper；更新 projection.lock、bin-projections.yaml、bin-inventory.md。
- why_this: 收口 implementation-in-bin 债务，与批次①模式一致；实现归 scripts/，bin/ 仅保留入口投影。
- alternatives_considered: 保留实现在 bin/（债务延续）；重写命令（风险高）。均不采用。
- boundary_non_goals: 不改命令行为；不迁移批次①已迁移项。
- residual_risk: wrapper 依赖 ROOT_DIR 解析；与批次①模式一致。
