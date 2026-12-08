---
issue_id: I-20261207T125145Z-A
issue_path: docs/B2-docs/ibm/feedback-edit-metadata-fidelity/raw-20261207T125145Z/issues/I-20261207T125145Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261207T125145Z-A
- issue_path: docs/B2-docs/ibm/feedback-edit-metadata-fidelity/raw-20261207T125145Z/issues/I-20261207T125145Z-A.md
## Implementation Decision Note
- decision: discovery 回读平台真实 body 解析 metadata/workflow_kind；edit 用 platform_body 投影。
- why_this: 平台为真相源，复用统一契约避免第二套格式；读失败时降级不阻塞 edit。
- alternatives_considered: 要求本地必须有 issue.md（否，discovery fallback 设计目标就是可直接编辑平台）；直写 YAML（制造格式回退，否决）。
- boundary_non_goals: 不改平台写入适配层；不改 create/pull 侧契约。
- residual_risk: 平台不可读时退回最小 frontmatter，元数据仍可能降级——记 debt，靠对账兜底。
