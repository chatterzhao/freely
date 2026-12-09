---
issue_id: I-20261208T155929Z-A
issue_path: docs/B2-docs/runtime/init-default-branch/raw-20261208T155929Z/issues/I-20261208T155929Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T155929Z-A
- issue_path: docs/B2-docs/runtime/init-default-branch/raw-20261208T155929Z/issues/I-20261208T155929Z-A.md
## Implementation Decision Note
- decision: master 特判提示一行修复。
- why_this: 复杂迁移步骤让用户卡住。
- alternatives_considered: 自动改分支（副作用）；只支持 master（违背规范）。
- boundary_non_goals: 不自动改分支；不放宽校验。
- residual_risk: 仅覆盖 master，其它非法名仍走通用提示。
