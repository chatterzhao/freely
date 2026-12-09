---
candidate_id: C-20261208T154228Z-A
status: promoted
source_raw: raw-20261208T154228Z
created_at: 2026-12-08
milestone: M-20261208T154228Z-A
---
## C-20261208T154228Z-A: init 同步 agent-roles
- candidate_format_version: v2
- title: tooling sync 增补 agent-roles.toml
- milestone: M-20261208T154228Z-A
- status: promoted
- promoted_issue_id: I-20261208T154228Z-A
- promoted_issue_path: docs/B2-docs/runtime/init-agent-roles/raw-20261208T154228Z/issues/I-20261208T154228Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IL037T, runtime/freely sync_project_tooling_from_source
- decision_reason: 缺 agent-roles 导致 A2A skills 为空。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 同步清单或 A2A skills 来源变更。
- non_goals: 不改 A2A AgentCard 实现；不改 agent-table 语义。
- acceptance_criteria:
  - AC-1: sync 函数复制 agent-roles.toml。
  - AC-2: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 最小改动修复同步缺口。
- session_refs:
  - tool: codebuddy
  - session_id: current
