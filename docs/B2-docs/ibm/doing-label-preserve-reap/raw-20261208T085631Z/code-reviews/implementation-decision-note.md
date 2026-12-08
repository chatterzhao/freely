---
issue_id: I-20261208T085631Z-A
issue_path: docs/B2-docs/ibm/doing-label-preserve-reap/raw-20261208T085631Z/issues/I-20261208T085631Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T085631Z-A
- issue_path: docs/B2-docs/ibm/doing-label-preserve-reap/raw-20261208T085631Z/issues/I-20261208T085631Z-A.md
## Implementation Decision Note
- decision: promote-finalize 前复用 _primary_child 验证 I-* 真实存在；缺失即拒，在写状态与关单之前。
- why_this: raw 被 absorb 到不存在的 I-* 却关闭=假闭环；复用既有解析器单一真源。
- alternatives_considered: 新建 I-* 存在性函数（重复真源，否决）；关单后再校验（已晚，否决）。
- boundary_non_goals: 期望2/3（孤儿 doing 收敛+审计）范围大，后续；期望1 已由他人完成，不重复实现。
- residual_risk: _primary_child 仅查 docs/B2-docs 本地文件；若 I-* 只在平台未落地，仍判缺失（fail-closed，符合预期）。
