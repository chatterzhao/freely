---
issue_id: I-20261201T084708Z-A
issue_path: docs/B2-docs/runtime/sync-tooling-windows/raw-20261201T084708Z/issues/I-20261201T084708Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261201T084708Z-A
- issue_path: docs/B2-docs/runtime/sync-tooling-windows/raw-20261201T084708Z/issues/I-20261201T084708Z-A.md
## Implementation Decision Note
- decision: PROJECT_ROOT 用 set -u 安全展开。
- why_this: 未绑定变量导致 worker 工位 sync 失败。
- alternatives_considered: 入口 export PROJECT_ROOT（已做，但 worker 路径仍可能缺）；去掉 set -u（不可接受）。
- boundary_non_goals: 不改 RPC 传输（AF_UNIX 需 daemon 配套，独立 issue）。
- residual_risk: Windows AF_UNIX 仍不可用，需后续 TCP/named pipe 支持。
