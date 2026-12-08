---
issue_id: I-20261207T094311Z-A
issue_path: docs/B2-docs/runtime/projection-lock-gate/raw-20261207T094311Z/issues/I-20261207T094311Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261207T094311Z-A
- issue_path: docs/B2-docs/runtime/projection-lock-gate/raw-20261207T094311Z/issues/I-20261207T094311Z-A.md
## Implementation Decision Note
- decision: 加 record --sync（sync_projections）+ pre-commit/pr-merge 阻塞 verify。
- why_this: 自愈与门禁配套；无 waiver，保留 verify fail-closed。
- alternatives_considered: 只重录 lock（制造第二种不一致，否决）；只加 verify（漂移无法自愈，否决）。
- boundary_non_goals: 无 waiver；不照搬外部 fork-sync。
- residual_risk: 真源变更必须走 record --sync；直接 record 仍会保留漂移并被告警。
