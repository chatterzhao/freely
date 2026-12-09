---
issue_id: I-20261207T034257Z-A
issue_path: docs/B2-docs/runtime/daemon/raw-20261207T034257Z/issues/I-20261207T034257Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261207T034257Z-A
- issue_path: docs/B2-docs/runtime/daemon/raw-20261207T034257Z/issues/I-20261207T034257Z-A.md

## Implementation Decision Note

- decision: 在 `stop_project_runtime()` 的局部声明里把 `supervisor_candidates` / `watchdog_candidates` / `dispatcher_candidates` 初始化为空字符串；并把 `${AGENT_AI_TOOL%%-*}` 改为 `${AGENT_AI_TOOL:-}` 再剥离后缀，使原来的 agent-table fallback 在 `set -u` 下可达。
- why_this: 三候选变量只声明未初始化，`set -u` 下无 pid 文件时被无条件引用会 unbound；`AGENT_AI_TOOL` 亦属同类未设变量，其后的 fallback 注释明确希望处理"fresh shell 未设"的场景却因 unbound 不可达。空串/`:-` 初始化一处覆盖，语义等价于"未发现候选/未设工具"，零副作用，符合 runtime 最小化修复原则。
- alternatives_considered: B) 引用处逐个 `${var:-}`（候选变量分散 5-6 处易漏、未治根因）；C) 改 bash 数组（bash 3.2 兼容陷阱、改动面大）。均否决。
- boundary_non_goals: 不改 stop 进程回收语义、不改命令签名、不改 `discover_*_pids`/`terminate_pid_with_graceful_wait`、不追加新功能。
- residual_risk: 仅覆盖已由回归测试实证的两处 unbound（三候选变量 + AGENT_AI_TOOL）；其它 stop 分支若存在同类未初始化变量不在本轮 scope，需另开 issue 再处理。
