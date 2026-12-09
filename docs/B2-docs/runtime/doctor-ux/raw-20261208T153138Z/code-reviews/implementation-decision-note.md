---
issue_id: I-20261208T153138Z-A
issue_path: docs/B2-docs/runtime/doctor-ux/raw-20261208T153138Z/issues/I-20261208T153138Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T153138Z-A
- issue_path: docs/B2-docs/runtime/doctor-ux/raw-20261208T153138Z/issues/I-20261208T153138Z-A.md
## Implementation Decision Note
- decision: 子命令 --help + 可执行错误指引。
- why_this: 报错无下一步导致用户无法自助恢复。
- alternatives_considered: dump 全量 usage（噪音大）；去掉 fail-closed（不可接受）。
- boundary_non_goals: 不改 fail-closed 语义；不改 agent-table 结构。
- residual_risk: 仅覆盖 init/doctor，其它子命令 --help 仍待迭代。
