---
issue_id: I-20261130T153553Z-A
issue_path: docs/B2-docs/command-wrapper/sync-tooling-project-root/raw-20261130T153553Z/issues/I-20261130T153553Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261130T153553Z-A
- issue_path: docs/B2-docs/command-wrapper/sync-tooling-project-root/raw-20261130T153553Z/issues/I-20261130T153553Z-A.md
## Implementation Decision Note
- decision: 入口导出 PROJECT_ROOT，worker assign 用 set -u 安全展开。
- why_this: sync-tooling 是合法的非主工位入口，但 worker assign 路径假设 PROJECT_ROOT 已加载。
- alternatives_considered: 去掉 set -u（不可接受）；要求调用方手动 export（易漏）。
- boundary_non_goals: 不改其它入口的 PROJECT_ROOT 语义；不改 agent_working。
- residual_risk: 无。
