---
issue_id: I-20261104T080047Z-A
issue_path: docs/B2-docs/docs/entry-doc/raw-20261104T080047Z/issues/I-20261104T080047Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261104T080047Z-A
- issue_path: docs/B2-docs/docs/entry-doc/raw-20261104T080047Z/issues/I-20261104T080047Z-A.md
## Implementation Decision Note
- decision: 新增单一首跳入口与链接检查。
- why_this: README 引用 18+ 文档，首跳成本高且真源难辨。
- alternatives_considered: 精简 README（会丢权威性）；重写全部能力文档（块过大）。
- boundary_non_goals: 不改 README/AGENTS.md；不批量重写能力文档。
- residual_risk: 入口需随命令变更同步维护。
