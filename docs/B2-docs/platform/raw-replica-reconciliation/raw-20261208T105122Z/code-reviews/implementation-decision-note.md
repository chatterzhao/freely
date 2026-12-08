---
issue_id: I-20261208T105122Z-A
issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T105122Z/issues/I-20261208T105122Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261208T105122Z-A
- issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T105122Z/issues/I-20261208T105122Z-A.md

## Implementation Decision Note

- decision: Gitee search 的 state=all 归一化为空 state（单次读覆盖 open+closed）；GitHub gh 调用禁用颜色输出并保留解析异常为 unknown。
- why_this: 实测 Gitee 空 state 同时返回 open 与 closed，既不破坏既有「一次服务端读」测试断言，也保留历史副本覆盖；gh 颜色问题从源头禁用比事后剥离更稳。
- alternatives_considered: open+closed 两次查询（破坏一次读断言）；json.loads 前剥离 ANSI（依赖彩色输出恰好出现）；放宽 wt-create 门禁（改判据而非修根因，违反 Q4）。
- boundary_non_goals: 不改 protected branch、不改门禁语义、不引入新依赖、不处理其他 CLI 的颜色输出。
- residual_risk: Gitee 若改变空 state 语义，回归测试会失败；GitHub GraphQL/REST 双通道仍需未来统一治理。
