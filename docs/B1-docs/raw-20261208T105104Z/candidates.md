---
candidate_id: C-20261208T105104Z-A
status: promoted
source_raw: raw-20261208T105104Z
created_at: 2026-12-08
milestone: M-20261208T105104Z-A
---
## C-20261208T105104Z-A: gitee search state=all 修复
- candidate_format_version: v2
- title: GiteeHandler.search_raw_issue 用 open+closed 两次 server-side 搜索替代 state=all
- milestone: M-20261208T105104Z-A
- status: promoted
- promoted_issue_id: I-20261208T105104Z-A
- promoted_issue_path: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T105104Z/issues/I-20261208T105104Z-A.md
- design_verdict: bug
- anchor_refs: platform-adapter.py:970/1002-1006, gitee-issue.py:282/465, test-gitee-issue-search.py:232/241, raw-20261208T060346Z
- decision_reason: 平台 API 不接受 all，读失败被当作 no hit 阻断所有 gitee 平台 issue 的 wt-create。
- next_action: B2 → RED → dev → GREEN → PR → merge → closeout。
- revisit_trigger: Gitee v5 支持 state=all 或搜索原语重构。
- non_goals: 不改 GitHubHandler（其 --state all 合法）；不恢复 list 全枚举。
- acceptance_criteria:
  - AC-1: GiteeHandler.search_raw_issue 不再传 state=all，改为 open + closed 两次 search。
  - AC-2: 两次均成功时合并结果并按 identity title 过滤；任一读失败返回 None（unknown），不返回空命中。
  - AC-3: 契约测试更新为 open/closed 两次读取断言，新增读失败 unknown 与合并覆盖 closed 副本用例。
  - AC-4: 直接调用 gitee-issue.py search --state all 不再由 adapter 触发。
- promotion_gate: self-review pass（根因清晰、不重叠其它 raw、不违反 raw-20261208T060346Z 契约）。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 平台语义差异明确，fail-closed 保留，不回归 server-side search。
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
