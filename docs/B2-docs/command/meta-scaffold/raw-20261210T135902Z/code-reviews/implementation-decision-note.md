---
issue_id: I-20261210T135902Z-A
issue_path: docs/B2-docs/command/meta-scaffold/raw-20261210T135902Z/issues/I-20261210T135902Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261210T135902Z-A
- issue_path: docs/B2-docs/command/meta-scaffold/raw-20261210T135902Z/issues/I-20261210T135902Z-A.md
## Implementation Decision Note
- decision: scaffold 增加 --output，emit helper 直写文件。
- why_this: 重定向路径脆弱；banner 已在 stderr，不需改动它。
- alternatives_considered: 移动 banner——不解决根因，否决。
- boundary_non_goals: 不变更 stdout 默认行为；不改其它子命令。
- residual_risk: --output 写路径需调用方确保目录存在。
## Review Verdict
- reviewer: reviewer_01
- verdict: pass
- summary: AT-001 验证产物首行与 stdout 行为。
