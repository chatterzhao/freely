---
candidate_id: C-20261208T095516Z-A
status: promoted
source_raw: raw-20261208T095516Z
created_at: 2026-12-08
milestone: M-20261208T095516Z-A
---
## C-20261208T095516Z-A: pr-merge 受保护 ref 同步修复
- candidate_format_version: v2
- title: checked-out target 用 ff-only 替代 update-ref
- milestone: M-20261208T095516Z-A
- status: promoted
- promoted_issue_id: I-20261208T095516Z-A
- promoted_issue_path: docs/B2-docs/worktree-lifecycle/merge-guard-issue-sync-scope/raw-20261208T095516Z/issues/I-20261208T095516Z-A.md
- design_verdict: bug
- anchor_refs: pr-merge-guarded:797-805, wt-close:1738-1746, raw-20261208T083630Z
- decision_reason: update-ref 移动 checked-out develop 的 HEAD 而不更新 worktree/index，产生假脏。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: ref 同步策略变更。
- non_goals: 不改 wt-create/wt-close 的非 checkout 同步。
- acceptance_criteria:
  - AC-1: checked-out target 不再用 update-ref，改 ff-only。
  - AC-2: 非 checkout 分支仍可 update-ref。
  - AC-3: ff-only 前开发脏仍由 _assert_develop_clean 拒绝。
  - AC-4: 契约测试断言无 checked-out update-ref + bash -n。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 根因清晰，保留 raw-20261208T050226Z 的 gate 基线诉求。
- session_refs:
  - tool: codebuddy
  - session_id: current
