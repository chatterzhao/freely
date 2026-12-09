# Implementation Decision Note — I-20261209T032410Z-A

- issue_id: I-20261209T032410Z-A
- issue_path: docs/B2-docs/docs/entry-doc/raw-20261209T032410Z/issues/I-20261209T032410Z-A.md

## Implementation Decision Note

- decision: 以根 `AGENTS.md` 为真相用 `cp` 回写 example（逐字一致）；删重复目录行；`ibm-framework.md:149` 物化目录改回 `docs/B2-docs/`；`project-docs/README.md` 补相对前缀并登记进 AGENTS/README/CONSTITUTION；补强 `check_agents` 与 `test-project-docs.py` 断言。
- why_this: 漂移的根因是 example 未随根回写、单行笔误、索引落地后未收尾登记。docs-only，最小改动是对齐真源 + 用测试钉住不变式。
- alternatives_considered: 「运行时生成 example 模板链」——引入生成复杂度，超出 docs-only 范围，否决；「只修文档不加测试」——漂移会复发，否决。
- boundary_non_goals: 不改门禁判据/runtime/契约/hook；不重做 project-docs 索引内容；不新增第二套目录真源。
- residual_risk: 未来根 AGENTS.md 变更若未回写 example，parity 测试会 fail（已由逐字断言兜底）；project-docs 链接相对路径正确性由加重后的 test-project-docs.py 兜底。