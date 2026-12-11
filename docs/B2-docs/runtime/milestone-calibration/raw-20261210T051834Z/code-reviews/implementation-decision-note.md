---
issue_id: I-20261210T051834Z-A
issue_path: docs/B2-docs/runtime/milestone-calibration/raw-20261210T051834Z/issues/I-20261210T051834Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T051834Z-A
- issue_path: docs/B2-docs/runtime/milestone-calibration/raw-20261210T051834Z/issues/I-20261210T051834Z-A.md

## Implementation Decision Note
- decision: 新增幂等校准脚本，只补有本地完成证据的 completed_issues 索引。
- why_this: 存量漂移不影响真实状态，只缺索引；自动全量平台查询易误判且依赖凭证。
- alternatives_considered: 全量平台自动重写——依赖凭证且可能误报，否决。
- boundary_non_goals: 不改任何 milestone 的 status/phase_state；不伪造 completed_at；不确定项只报告。
- residual_risk: 1 条 uncertain 仍需平台 closedAt 证据，报告中显式列出。

## Review Verdict
- reviewer: reviewer_01
- verdict: pass
- summary: AT-001..003 覆盖报告、已知实例与幂等。
