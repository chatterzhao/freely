---
issue_id: I-20261130T114703Z-A
issue_path: docs/B2-docs/worktree-lifecycle/wt-create-develop-sync/raw-20261130T114703Z/issues/I-20261130T114703Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261130T114703Z-A
- issue_path: docs/B2-docs/worktree-lifecycle/wt-create-develop-sync/raw-20261130T114703Z/issues/I-20261130T114703Z-A.md
## Implementation Decision Note
- decision: checked-out develop 用 ff-only + dirty preflight；非 checkout 保留 update-ref。
- why_this: update-ref 只移动 ref，checked-out 分支产生假反向 staged diff。
- alternatives_considered: 直接从 remote ref 建工位（本地 develop 仍落后）；去掉 dirty 检查（不安全）。
- boundary_non_goals: 不改 pr-merge 修复；不放宽门禁；不改平台分叉守卫。
- residual_risk: 主工作树脏时明确阻断（预期行为）。
