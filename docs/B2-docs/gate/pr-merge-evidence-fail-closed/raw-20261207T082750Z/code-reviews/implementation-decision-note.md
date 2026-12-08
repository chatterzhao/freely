---
issue_id: I-20261207T082750Z-A
issue_path: docs/B2-docs/gate/pr-merge-evidence-fail-closed/raw-20261207T082750Z/issues/I-20261207T082750Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261207T082750Z-A
- issue_path: docs/B2-docs/gate/pr-merge-evidence-fail-closed/raw-20261207T082750Z/issues/I-20261207T082750Z-A.md
## Implementation Decision Note
- decision: 证据携带失败时中止 merge；wt-close usage 改为 post-merge 检查。
- why_this: 与同文件 push fail-closed 语义一致，避免先合并后验证。
- alternatives_considered: 保留 || true（破坏门禁契约，否决）；加 waiver（范围外，否决）。
- boundary_non_goals: 不加显式 waiver；不改 CI 编排。
- residual_risk: fail-closed 会让 PR 在网络抖动时需重跑 test-gate，属预期代价。
