---
issue_id: I-20261210T083245Z-A
issue_path: docs/B2-docs/runtime/doctor-install-state/raw-20261210T083245Z/issues/I-20261210T083245Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261210T083245Z-A
- issue_path: docs/B2-docs/runtime/doctor-install-state/raw-20261210T083245Z/issues/I-20261210T083245Z-A.md
## Implementation Decision Note
- decision: 将 bin/init-materialize-templates 抽出到 bin/，cmd_init 在 --auto 模式下于存在性校验前调用。
- why_this: 直接把模板循环前移会令已超预算的 freely 继续增大；外抽实现净减行且修复 greenfield bootstrap。
- alternatives_considered: 在 freely 内直接前移模板循环（行数超标，否决）；要求用户手动建文档（status quo bug，否决）。
- boundary_non_goals: 不改非 --auto 语义；不放宽 runtime 行数预算；不处理同批其他 init issue。
- residual_risk: 模板循环调用顺序变化可能改变已有项目日志顺序，由 AT-001 回归覆盖。
## Review Verdict
- reviewer: self-review
- verdict: pass
- summary: AT-001 静态顺序 + 动态模板落地均通过。
