---
issue_id: I-20261104T080236Z-A
issue_path: docs/B2-docs/tooling/doc-schema/raw-20261104T080236Z/issues/I-20261104T080236Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261104T080236Z-A
- issue_path: docs/B2-docs/tooling/doc-schema/raw-20261104T080236Z/issues/I-20261104T080236Z-A.md
## Implementation Decision Note
- decision: schema YAML 为真源，gate 加载；docs validate 基线模式批量报告。
- why_this: 枚举复制在 5 处且无自动检测。
- alternatives_considered: 继续复制（漂移）；一次性迁移全部文档（块过大）。
- boundary_non_goals: 不迁移 658 份历史文档；不重写 skill 表生成链。
- residual_risk: 其他 schema（I-issue/raw/candidate/milestone）尚未抽取。
