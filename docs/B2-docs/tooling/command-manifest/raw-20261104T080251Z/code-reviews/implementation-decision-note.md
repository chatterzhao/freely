---
issue_id: I-20261104T080251Z-A
issue_path: docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/issues/I-20261104T080251Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261104T080251Z-A
- issue_path: docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/issues/I-20261104T080251Z-A.md
## Implementation Decision Note
- decision: scaffold 全量 manifest + 人工审计 3 个高危命令，覆盖率分离统计。
- why_this: 全量人工审计 100+ 命令不现实；把 scaffolded 伪装成 audited 会制造假指标。
- alternatives_considered: 只做 3 个 manifest（覆盖率低）；全量声明空副作用（不真实）。
- boundary_non_goals: 不做 bin/ 薄投影全量重构；不改 usage()/commands.md 生成链。
- residual_risk: 101 个 scaffolded 命令的副作用仍未审计，需后续逐条推进。
