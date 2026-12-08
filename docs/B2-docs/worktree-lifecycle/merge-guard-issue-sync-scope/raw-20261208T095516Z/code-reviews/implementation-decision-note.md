---
issue_id: I-20261208T095516Z-A
issue_path: docs/B2-docs/worktree-lifecycle/merge-guard-issue-sync-scope/raw-20261208T095516Z/issues/I-20261208T095516Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T095516Z-A
- issue_path: docs/B2-docs/worktree-lifecycle/merge-guard-issue-sync-scope/raw-20261208T095516Z/issues/I-20261208T095516Z-A.md
## Implementation Decision Note
- decision: checked-out target 用 git merge --ff-only 替代 update-ref。
- why_this: update-ref 只移动 ref，不更新 index/worktree，checked-out develop 会产生假脏。
- alternatives_considered: 移除同步（违背 raw-20261208T050226Z gate 基线最新化）；保留 update-ref（bug 本身）。
- boundary_non_goals: 不改 wt-create/wt-close；不放宽 dirty 守卫。
- residual_risk: ff-only 在脏工作树上失败，由既有 _assert_develop_clean 先行拦截。
