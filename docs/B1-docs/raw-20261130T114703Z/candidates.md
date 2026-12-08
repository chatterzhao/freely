---
candidate_id: C-20261130T114703Z-A
status: promoted
source_raw: raw-20261130T114703Z
created_at: 2026-11-30
milestone: M-20261130T114703Z-A
---
## C-20261130T114703Z-A: wt-create develop 同步修复
- candidate_format_version: v2
- title: checked-out develop 用 ff-only 替代 update-ref
- milestone: M-20261130T114703Z-A
- status: promoted
- promoted_issue_id: I-20261130T114703Z-A
- promoted_issue_path: docs/B2-docs/worktree-lifecycle/wt-create-develop-sync/raw-20261130T114703Z/issues/I-20261130T114703Z-A.md
- design_verdict: bug
- anchor_refs: wt-create:1052/1066, pr-merge raw-20261208T095516Z, gitee IKZ3GJ
- decision_reason: update-ref 只移动 ref，checked-out develop 出现假脏，阻断后续提交。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: ref 同步策略变更。
- non_goals: 不改 pr-merge 既有修复；不放宽 dirty 守卫；不改平台分叉门禁。
- acceptance_criteria:
  - AC-1: checked-out develop 用 ff-only，且先 dirty preflight。
  - AC-2: 非 checkout 分支保留 update-ref。
  - AC-3: 契约测试 + bash -n。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 与 pr-merge 修复同构，保留 fail-closed。
- session_refs:
  - tool: codebuddy
  - session_id: current
