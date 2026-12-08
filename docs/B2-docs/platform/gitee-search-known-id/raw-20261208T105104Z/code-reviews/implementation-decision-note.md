---
issue_id: I-20261208T105104Z-A
issue_path: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T105104Z/issues/I-20261208T105104Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261208T105104Z-A
- issue_path: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T105104Z/issues/I-20261208T105104Z-A.md

## Implementation Decision Note

- decision: GiteeHandler.search_raw_issue 用 open + closed 两次 server-side 搜索合并替代 state=all；读失败保留 None（unknown）。
- why_this: Gitee v5 不接受 state=all（HTTP 400），而 adapter 把读失败当 no hit 会阻断所有 gitee raw issue 的 wt-create；平台差异应在 adapter 层适配。
- alternatives_considered: ①在 gitee-issue.py cmd_search 展开 all（面更大，影响所有调用方）；②恢复 list 全枚举（raw-20261208T060346Z 已否决）。
- boundary_non_goals: 不改 GitHubHandler（--state all 合法）；不恢复全枚举；不改 is_identity_title；不改 gitee-issue.py CLI 契约。
- residual_risk: 两次读取使平台请求数从 1 变 2；若 Gitee 未来支持 all 可回退为单请求（revisit_trigger 已记录）。
