---
issue_id: I-20261210T080507Z-A
issue_path: docs/B2-docs/hooks/protected-branch/raw-20261210T080507Z/issues/I-20261210T080507Z-A.md
phase_state: in_dev
---

- issue_id: I-20261210T080507Z-A

## Implementation Decision Note

- decision: 在 worktree-common.sh 定义 freely_wt_existing_dedicated_for_branch，复用 existing_for_branch 并排除 primary worktree。
- why_this: 与 post-checkout.sh 既有正确语义一致，一处修复即可恢复清晰拒绝信息。
- alternatives_considered: 直接改名不排除 primary（误判 develop）；改宪法放宽（设计正确无需改）。均否决。
- boundary_non_goals: 不放宽门禁；不改 protected branch 语义；不改 hook 包装层。
- residual_risk: 函数名仍有两套的风险，需测试钉住；后续可统一命名。

