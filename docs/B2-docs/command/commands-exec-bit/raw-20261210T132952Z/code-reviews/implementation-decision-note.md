---
issue_id: I-20261210T132952Z-A
issue_path: docs/B2-docs/command/commands-exec-bit/raw-20261210T132952Z/issues/I-20261210T132952Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261210T132952Z-A
- issue_path: docs/B2-docs/command/commands-exec-bit/raw-20261210T132952Z/issues/I-20261210T132952Z-A.md
## Implementation Decision Note
- decision: git update-index --chmod=+x bin/commands → 100755。
- why_this: 工作区 chmod 不写入 git 索引；须改 git 模式才能覆盖干净 clone。
- alternatives_considered: 调用方改 bash——掩盖元数据错误，否决。
- boundary_non_goals: 不改脚本内容。
- residual_risk: 无。
## Review Verdict
- reviewer: reviewer_01
- verdict: pass
- summary: AT-001 验证 git 模式与命令可用性。
