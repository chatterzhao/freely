---
issue_id: I-20261211T075636Z-A
issue_path: docs/B2-docs/runtime/develop-push-platform-sync/raw-20261211T075636Z/issues/I-20261211T075636Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261211T075636Z-A
- issue_path: docs/B2-docs/runtime/develop-push-platform-sync/raw-20261211T075636Z/issues/I-20261211T075636Z-A.md

## Implementation Decision Note
- decision: clean 态下对互为祖先的平台 develop 漂移自动快进并推送到落后平台。
- why_this: pr-merge 只推 primary 使 intake 落后，纯快进关系可安全收敛；否则 wt-create 死锁。
- alternatives_considered: 放宽 wt-create 分叉检查——掩盖真分叉，否决。
- boundary_non_goals: 真分叉（非祖先）不自动处理；pending followthrough 路径不变。
- residual_risk: 多平台同时推进产生真分叉时仍需人工合并，符合预期。

## Review Verdict
- reviewer: reviewer_01
- verdict: pass
- summary: 边界清晰；functional AT-001 RED→GREEN 覆盖唯一改动面。
