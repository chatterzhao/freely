---
issue_id: I-20261208T163522Z-A
issue_path: docs/B2-docs/platform/auth-discovery/raw-20261208T163522Z/issues/I-20261208T163522Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T163522Z-A
- issue_path: docs/B2-docs/platform/auth-discovery/raw-20261208T163522Z/issues/I-20261208T163522Z-A.md
## Implementation Decision Note
- decision: 分平台凭据发现 + 状态命令 + 模板说明。
- why_this: 凭据分散且无统一就绪检查。
- alternatives_considered: 直接实现 OAuth 浏览器流程（块过大）；只写文档（不可执行）。
- boundary_non_goals: 不实现 OAuth 流程；不改 token 存储位置。
- residual_risk: 仅探测与报告，OAuth 自动授权留后续 issue。
