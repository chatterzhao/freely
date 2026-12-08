---
candidate_id: C-20261208T115303Z-A
status: promoted
source_raw: raw-20261208T115303Z
created_at: 2026-12-08
milestone: M-20261208T115303Z-A
---
## C-20261208T115303Z-A: 同步 gitee search 测试
- candidate_format_version: v2
- title: 同步 gitee search 契约测试与 develop
- milestone: M-20261208T115303Z-A
- status: promoted
- promoted_issue_id: I-20261208T115303Z-A
- promoted_issue_path: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T115303Z/issues/I-20261208T115303Z-A.md
- design_verdict: bug
- anchor_refs: test-gitee-issue-search.py:231, test-gitee-search-state-all-fix.py
- decision_reason: 代码已合并但测试未同步，CI 红。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: gitee search 原语再次变更。
- non_goals: 不改 adapter 代码。
- acceptance_criteria:
  - AC-1: test-gitee-issue-search.py 断言 open/closed。
  - AC-2: test-gitee-search-state-all-fix.py 纳入 develop。
  - AC-3: 两条测试全绿。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 根因明确，补齐测试即可。
- session_refs:
  - tool: codebuddy
  - session_id: current
