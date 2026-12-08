---
candidate_id: C-20261201T050323Z-A
status: promoted
source_raw: raw-20261201T050323Z
created_at: 2026-12-01
milestone: M-20261201T050323Z-A
---
## C-20261201T050323Z-A: tasks 路径 POSIX 化
- candidate_format_version: v2
- title: derive_tasks_path 返回 POSIX 形式
- milestone: M-20261201T050323Z-A
- status: promoted
- promoted_issue_id: I-20261201T050323Z-A
- promoted_issue_path: docs/B2-docs/gate/pretests-gate/raw-20261201T050323Z/issues/I-20261201T050323Z-A.md
- design_verdict: bug
- anchor_refs: quality/pretests-gate:252, gitee IKZ9GK, CROSS_PLATFORM_CONTRACT
- decision_reason: WindowsPath str() 反斜杠使 git show :path 读不到已存在的 tasks.md。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: staged 读取方式变更。
- non_goals: 不改显式 tasks_path 字段；不改其它路径判定。
- acceptance_criteria:
  - AC-1: 派生路径为 POSIX，无反斜杠。
  - AC-2: 显式 tasks_path 不变。
  - AC-3: bash -n 通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 单行规范化，保留 fail-closed。
- session_refs:
  - tool: codebuddy
  - session_id: current
