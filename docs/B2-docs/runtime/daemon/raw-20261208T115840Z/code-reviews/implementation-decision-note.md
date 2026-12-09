---
issue_id: I-20261208T115840Z-A
issue_path: docs/B2-docs/runtime/daemon/raw-20261208T115840Z/issues/I-20261208T115840Z-A.md
phase_state: completed
---

- issue_id: I-20261208T115840Z-A
- issue_path: docs/B2-docs/runtime/daemon/raw-20261208T115840Z/issues/I-20261208T115840Z-A.md

# Implementation Decision Note

- decision: 新增静态回归测试，断言 `stop_project_runtime` 中 `supervisor_candidates` / `watchdog_candidates` / `dispatcher_candidates` 三变量在声明处已初始化为空串。
- why_this: 修复代码已在 develop，但缺回归证据与治理产物，导致旧 issue 长期 open；补测试可防止历史债务文件回退。
- alternatives_considered: 重复改代码（无意义）；真实 daemon stop 端到端（依赖运行时环境，不稳定）；不补测试直接关 issue（无证据，违反生命周期）。均不采用。
- boundary_non_goals: 不改 stop 语义、不改命令签名、不重构 runtime 历史债务文件。
- residual_risk: 静态断言不能覆盖全部运行时路径，但三变量初始化是 set -u 崩溃的直接防线。
