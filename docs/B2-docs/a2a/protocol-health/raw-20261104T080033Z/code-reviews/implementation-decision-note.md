---
issue_id: I-20261104T080033Z-A
issue_path: docs/B2-docs/a2a/protocol-health/raw-20261104T080033Z/issues/I-20261104T080033Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261104T080033Z-A
- issue_path: docs/B2-docs/a2a/protocol-health/raw-20261104T080033Z/issues/I-20261104T080033Z-A.md

## Implementation Decision Note

- decision: 以 runtime 代码为准更新文档；schema 拆出独立 JSON；补契约测试。
- why_this: 文档是 A2A 能力的真源之一，漂移会误导新 agent；机器校验可防回归。
- alternatives_considered: 仅勾选状态（不可持续）；改 runtime 迎合文档（拒绝，实现已落地）。
- boundary_non_goals: 不改 A2A runtime、不新增运行时依赖、不改门禁判据。
- residual_risk: Markdown 内嵌 schema 与独立文件需人工同步；契约测试校验存在性与字段，不逐字比对。
