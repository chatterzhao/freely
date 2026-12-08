---
issue_id: I-20261208T162158Z-A
issue_path: docs/B2-docs/runtime/db-daemon-detach/raw-20261208T162158Z/issues/I-20261208T162158Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T162158Z-A
- issue_path: docs/B2-docs/runtime/db-daemon-detach/raw-20261208T162158Z/issues/I-20261208T162158Z-A.md
## Implementation Decision Note
- decision: setsid 脱离会话 + 回退。
- why_this: 前台进程 + `&` + disown 仍在同一进程组，调用方退出即 SIGTERM。
- alternatives_considered: 加监督者（超出本轮 scope）；改 socket 策略（不解决进程生命周期）。
- boundary_non_goals: 不改 socket 哈希；不加监督者。
- residual_risk: 无 setsid 平台仍可能随调用方退出；已记录为后续。
