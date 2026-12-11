---
issue_id: I-20261211T082756Z-A
issue_path: docs/B2-docs/runtime/wt-create-platform-roles/raw-20261211T082756Z/issues/I-20261211T082756Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261211T082756Z-A
- issue_path: docs/B2-docs/runtime/wt-create-platform-roles/raw-20261211T082756Z/issues/I-20261211T082756Z-A.md

## Implementation Decision Note
- decision: wt-create 引入 platform-roles helper，仅对代码远端做 develop 一致性检查。
- why_this: github 为 intake 平台，develop 落后是设计使然，不应阻断工位。
- alternatives_considered: 让 pr-merge 强推 intake——违背平台角色，否决。
- boundary_non_goals: 代码远端间真分叉仍硬拦截；不放松其他门禁。
- residual_risk: 平台角色配置错误时需人工核对 config.toml。

## Review Verdict
- reviewer: reviewer_01
- verdict: pass
- summary: AT-001 覆盖 code remotes 使用与 intake 排除。
