---
issue_id: I-20261210T130754Z-A
issue_path: docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/issues/I-20261210T130754Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T130754Z-A
- issue_path: docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/issues/I-20261210T130754Z-A.md

## Implementation Decision Note

- decision: 在 doing 认领块前插入只读 dirty 预检（仅 develop checkout 时），dirty 即在认领前退出；保留原同步阶段检查作兜底。
- why_this: 用最小改动切断「写认领 → 后失败 → 无回滚」因果链；不碰 platform-adapter 契约，错误文案与既有行为一致，RED/GREEN 可精确验证。
- alternatives_considered: B 全失败路径回滚（失败点多、回滚可能失败并掩盖原错，超出最小边界）；C 把 develop 同步移到认领前（引入网络/ref 写副作用）。
- boundary_non_goals: 不改认领退出码 0/1/3 契约；不改本地 doing 归属语义；不修其他失败路径的残留认领；不修改 platform-adapter.py。
- residual_risk: 其他非 dirty 失败仍可能留认领，由独立后续 issue 处理；预检与同步阶段检查文案重复，但后者作为兜底保留。
