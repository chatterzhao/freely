---
issue_id: I-20261208T154228Z-A
issue_path: docs/B2-docs/runtime/init-agent-roles/raw-20261208T154228Z/issues/I-20261208T154228Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T154228Z-A
- issue_path: docs/B2-docs/runtime/init-agent-roles/raw-20261208T154228Z/issues/I-20261208T154228Z-A.md
## Implementation Decision Note
- decision: tooling sync 增补 agent-roles.toml。
- why_this: 缺文件导致 A2A 空 skills 与 AgentCard 不合规。
- alternatives_considered: A2A 内置默认 skills（掩盖配置缺失）。
- boundary_non_goals: 不改 A2A AgentCard；不改 agent-table。
- residual_risk: 源项目缺文件时静默跳过（保留既有行为）。
