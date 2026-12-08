---
issue_id: I-20261205T063823Z-A
issue_path: docs/B2-docs/platform/external-issue-adoption/raw-20261205T063823Z/issues/I-20261205T063823Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261205T063823Z-A
- issue_path: docs/B2-docs/platform/external-issue-adoption/raw-20261205T063823Z/issues/I-20261205T063823Z-A.md
## Implementation Decision Note
- decision: 新增 issue-adopt 入口，发现时铸造 raw-key 并物化 B1。
- why_this: 无 key 的外部 issue 被扫描跳过，用户无法知道处理结果。
- alternatives_considered: 从 created_at 猜 key（身份不可靠）；平台写绕过 adapter（破坏单一写入口）。
- boundary_non_goals: 不改 CONSTITUTION/PROJECT_INTENT；不破坏已有标题规范化与 I-* 保护。
- residual_risk: 平台写失败不落本地文档（fail-closed）。
