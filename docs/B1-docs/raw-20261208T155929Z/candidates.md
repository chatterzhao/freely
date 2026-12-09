---
candidate_id: C-20261208T155929Z-A
status: promoted
source_raw: raw-20261208T155929Z
created_at: 2026-12-08
milestone: M-20261208T155929Z-A
---
## C-20261208T155929Z-A: master 分支最简修复提示
- candidate_format_version: v2
- title: init 错误分支提示增补 master 一行修复
- milestone: M-20261208T155929Z-A
- status: promoted
- promoted_issue_id: I-20261208T155929Z-A
- promoted_issue_path: docs/B2-docs/runtime/init-default-branch/raw-20261208T155929Z/issues/I-20261208T155929Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IL037I, runtime/freely branch validation
- decision_reason: 缺最简修复导致用户被复杂迁移步骤卡住。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 分支规范或错误提示变更。
- non_goals: 不自动改分支名；不放宽分支校验。
- acceptance_criteria:
  - AC-1: master 检测给出 `git branch -m master main`。
  - AC-2: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 仅改善提示，不放宽校验。
- session_refs:
  - tool: codebuddy
  - session_id: current
