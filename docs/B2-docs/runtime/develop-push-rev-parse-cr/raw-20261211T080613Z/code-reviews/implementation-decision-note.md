---
issue_id: I-20261211T080613Z-A
issue_path: docs/B2-docs/runtime/develop-push-rev-parse-cr/raw-20261211T080613Z/issues/I-20261211T080613Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261211T080613Z-A
- issue_path: docs/B2-docs/runtime/develop-push-rev-parse-cr/raw-20261211T080613Z/issues/I-20261211T080613Z-A.md

## Implementation Decision Note
- decision: 对 clean 态收敛块中三处 git rev-parse 输出用 tr -d '
' 清洗。
- why_this: 尾部 CR 使 SHA 成 41 字符，merge-base 报 Not a valid object name，前驱修复失效。
- alternatives_considered: 用 bash 子串截断到 40 字符——脆弱；否决。
- boundary_non_goals: 不改收敛判定逻辑；不改其他 rev-parse 调用点。
- residual_risk: 其他命令若也依赖 rev-parse 输出仍可能受影响；本轮只修前驱修复所在路径。

## Review Verdict
- reviewer: reviewer_01
- verdict: pass
- summary: 边界最小；CR mock functional AT-001 RED→GREEN。
