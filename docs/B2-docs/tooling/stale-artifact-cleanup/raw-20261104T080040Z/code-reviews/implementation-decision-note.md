---
issue_id: I-20261104T080040Z-A
issue_path: docs/B2-docs/tooling/stale-artifact-cleanup/raw-20261104T080040Z/issues/I-20261104T080040Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261104T080040Z-A
- issue_path: docs/B2-docs/tooling/stale-artifact-cleanup/raw-20261104T080040Z/issues/I-20261104T080040Z-A.md
## Implementation Decision Note
- decision: 删除无引用 .bak.py，新增 stale artifact lint。
- why_this: 死文件造成改错和审计噪音，.githooks 副本造成门禁双实现。
- alternatives_considered: 移入 docs/archive（增加噪音）；批量清理 DEPRECATED（块过大）。
- boundary_non_goals: 不批量处理 33 处 DEPRECATED；不改既有 hook 语义。
- residual_risk: DEPRECATED 仍仅报告，需后续 owner/期限治理。
