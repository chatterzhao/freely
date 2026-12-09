---
issue_id: I-20261202T060135Z-A
issue_path: docs/B2-docs/command-wrapper/feedback-safe-delete/raw-20261202T060135Z/issues/I-20261202T060135Z-A.md
phase_state: completed
---

- issue_id: I-20261202T060135Z-A
- issue_path: docs/B2-docs/command-wrapper/feedback-safe-delete/raw-20261202T060135Z/issues/I-20261202T060135Z-A.md

# Implementation Decision Note

- decision: 把 `wt-create`、`runtime/freely`、`pr-merge-guarded` 三处生产 mktemp 固定为字面 `/tmp/...` 模板。
- why_this: CP-001 已明确禁止 `mktemp -t` 与 `${TMPDIR:-/tmp}`；Windows 下带盘符路径被 safe-delete 守卫拒绝，导致 feedback 提前退出。
- alternatives_considered: 修改 safe-delete 守卫（影响面过大）；保留 TMPDIR 但归一化盘符（重复造轮子）；只改报错点不改根因。均不采用。
- boundary_non_goals: 不改 safe-delete 守卫；不改平台适配器；不改测试夹具的豁免注释。
- residual_risk: 测试夹具中的 TMPDIR 模板仍存在，但已由 cpgate-allow CP-001 显式豁免，不在本轮范围。
