---
issue_id: I-20261210T082641Z-A
issue_path: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082641Z/issues/I-20261210T082641Z-A.md
verdict: pass
---

# Implementation Decision Note
- decision: 在 cmd_init 内前移既有模板复制循环到存在性校验之前（--auto 路径）
- why_this: 零新增行、满足 runtime 行数预算；直接修复 greenfield bootstrap
- alternatives_considered: 新增 bin/init-materialize 脚本（行数不占优）；要求用户手动建文档（status quo bug）
- boundary_non_goals: 不改非 --auto 语义；不放宽行数预算；不处理同批其他 init issue
- residual_risk: 模板循环前移可能改变已有项目的 skip 日志顺序，需 AT-001 回归
