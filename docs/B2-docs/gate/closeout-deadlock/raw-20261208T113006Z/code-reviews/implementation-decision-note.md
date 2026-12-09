---
issue_id: I-20261208T113006Z-A
issue_path: docs/B2-docs/gate/closeout-deadlock/raw-20261208T113006Z/issues/I-20261208T113006Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T113006Z-A
- issue_path: docs/B2-docs/gate/closeout-deadlock/raw-20261208T113006Z/issues/I-20261208T113006Z-A.md
## Implementation Decision Note
- decision: gate 接受「本地 committed + platform_state=closed + platform_ids 非空」；batch 跳过已关副本 raw；_no_open_replicas 扩展 raw-* kind=raw。
- why_this: 关平台需 PR、PR 需关平台 → 互锁；缓存 closed 是已同步事实，unknown/open 仍按 debt。
- alternatives_considered: 直接删 durability 检查（放宽门禁，否决）；gate 内查平台（破坏 read-only 单一职责，否决）。
- boundary_non_goals: 不碰 112238Z（doing 他人认领）、095542Z（用户要求不实现）；不改 closeout gate 的其它判定维度。
- residual_risk: platform_state 为缓存，stale closed 仍可能被 gate 接受；batch 用真实平台核实兜底。
