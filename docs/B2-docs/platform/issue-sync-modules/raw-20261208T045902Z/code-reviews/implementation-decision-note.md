---
issue_id: I-20261208T045902Z-A
issue_path: docs/B2-docs/platform/issue-sync-modules/raw-20261208T045902Z/issues/I-20261208T045902Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T045902Z-A
- issue_path: docs/B2-docs/platform/issue-sync-modules/raw-20261208T045902Z/issues/I-20261208T045902Z-A.md
## Implementation Decision Note
- decision: 统一 issue-sync id 解析到 `_issue_file_for`，并为其增加 `raw-` 前缀回退；promote/promote-finalize 改用它。
- why_this: 裸 key 与 raw-<key> 是同一 raw 的两种写法，提示/文档与目录命名不一致；一处解析器修复覆盖全命令族，最小且根治。
- alternatives_considered: 只改提示文本（治标，CLI 仍脆弱，否决）；要求调用方一律传 raw-（依赖自觉，易漂移，否决）。
- boundary_non_goals: 不改平台 adapter；不改 raw 状态机；不改门禁；不改目录命名。
- residual_risk: 若同一 key 同时存在 `$ISSUES_DIR/<id>` 与 `$ISSUES_DIR/raw-<id>`（异常并存），优先直连 `<id>`，属既有语义不变。
