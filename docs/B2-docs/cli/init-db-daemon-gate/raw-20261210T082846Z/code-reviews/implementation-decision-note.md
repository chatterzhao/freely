---
issue_id: I-20261210T082846Z-A
issue_path: docs/B2-docs/cli/init-db-daemon-gate/raw-20261210T082846Z/issues/I-20261210T082846Z-A.md
phase_state: completed
---

# Implementation Decision Note: I-20261210T082846Z-A

- issue_id: I-20261210T082846Z-A
- issue_path: docs/B2-docs/cli/init-db-daemon-gate/raw-20261210T082846Z/issues/I-20261210T082846Z-A.md
- verdict: pass

## Implementation Decision Note

- decision: init 在 DB daemon 轮询后增加 readiness 门禁，db.ping 失败即 log_error 并 return 1，不再打印 init complete。
- why_this: 原轮询循环无失败分支，DB daemon 起不来时 init 仍报成功并返回 0；raw issue 证据显示这是初版遗漏的 DB daemon 半边。
- alternatives_considered: 扩大轮询次数（掩盖根因）；全局 exit 1（影响调用方控制流）。
- boundary_non_goals: A2A 半边属既有 duplicate issue，不在本 issue 重复修；不改 daemon 启动方式；净增 0 行（runtime 已超预算，采用行内合并）。
- residual_risk: setsid 不可用时后台 daemon 仍可能被父进程退出信号终止，门禁会正确报错而非静默成功。
