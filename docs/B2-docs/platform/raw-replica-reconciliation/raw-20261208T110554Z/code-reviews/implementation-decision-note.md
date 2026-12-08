---
issue_id: I-20261208T110554Z-A
issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T110554Z/issues/I-20261208T110554Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T110554Z-A
- issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T110554Z/issues/I-20261208T110554Z-A.md
## Implementation Decision Note
- decision: `_local_record` 用 platform_state 作为平台 state 投影，legacy 回退 phase_state。
- why_this: phase_state 是生命周期态，platform_state 才是平台镜像态；混用导致 absorbed+open 永久 divergent。
- alternatives_considered: reconcile 特例放行（易滥用）；去掉 closeout PR 要求（削弱 durability）。
- boundary_non_goals: 不放宽门禁；不改平台事实比较；不改 closeout gate。
- residual_risk: legacy 无 platform_state 的 absorbed 文档仍按旧语义投影，保持向后兼容。
