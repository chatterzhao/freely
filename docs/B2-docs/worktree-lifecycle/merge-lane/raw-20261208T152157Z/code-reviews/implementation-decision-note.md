---
issue_id: I-20261208T152157Z-A
issue_path: docs/B2-docs/worktree-lifecycle/merge-lane/raw-20261208T152157Z/issues/I-20261208T152157Z-A.md
phase_state: completed
---

- issue_id: I-20261208T152157Z-A
- issue_path: docs/B2-docs/worktree-lifecycle/merge-lane/raw-20261208T152157Z/issues/I-20261208T152157Z-A.md

# Implementation Decision Note

- decision: 新增 `merge_lane.py` 纯函数核心：`stop_after()`（默认 full）、`classify_pr()`/`find_mergeable_prs()`（pickup/skip/takeover_eligible）。
- why_this: IL1FQI 指出多 agent 派 merge 会抢同一 PR；doing 认领+超时接管避免死等，同时不放宽门禁。
- alternatives_considered: 直接改 pr-merge-guarded 放行（放宽门禁，禁止）；重实现 wt-adopt-pr（重复能力，禁止）。均不采用。
- boundary_non_goals: 不放宽任何 pr-merge/promotion 门禁；不重复实现 wt-adopt-pr；接管仍需 --take-over --reason 审计。
- residual_risk: 本轮只提供调度核心，worker/agent 的编排接入留待后续；核心可独立验证。
