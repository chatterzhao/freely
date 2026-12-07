---
issue_id: I-20261207T070858Z-A
issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261207T070858Z/issues/I-20261207T070858Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261207T070858Z-A
- issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261207T070858Z/issues/I-20261207T070858Z-A.md
## Implementation Decision Note
- decision: 投影排除 doing；Gitee update 写 labels；issue-sync close 成功后释放 doing。
- why_this: 三处配套消除结构性 label 分叉与认领语义失真。
- alternatives_considered: 只对账时忽略分叉（掩盖真问题，否决）；改一主多从（另一 issue，不做）。
- boundary_non_goals: 不提前到 pr-create/pr-review 释放；不改一主多从设计。
- residual_risk: 释放走平台 adapter，网络不可用时 fail-soft 需靠对账兜底。
