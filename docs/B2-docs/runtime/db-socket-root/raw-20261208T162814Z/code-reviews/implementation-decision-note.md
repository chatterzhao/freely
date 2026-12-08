---
issue_id: I-20261208T162814Z-A
issue_path: docs/B2-docs/runtime/db-socket-root/raw-20261208T162814Z/issues/I-20261208T162814Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T162814Z-A
- issue_path: docs/B2-docs/runtime/db-socket-root/raw-20261208T162814Z/issues/I-20261208T162814Z-A.md
## Implementation Decision Note
- decision: 用 git-common-dir 锚主仓，统一 socket/pid 哈希。
- why_this: 每 worktree 独立 socket 让客户端误判连接不稳。
- alternatives_considered: 客户端遍历所有 socket（复杂）；固定全局 socket（跨项目冲突）。
- boundary_non_goals: 不改 SQLite 层；不改 setsid 修复。
- residual_risk: 非 git 项目仍按原路径（兼容保留）。
