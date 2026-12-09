---
candidate_id: C-20261104T080139Z-A
status: promoted
source_raw: raw-20261104T080139Z
created_at: 2026-11-04
milestone: M-20261104T080139Z-A
---
## C-20261104T080139Z-A: agent 角色 schema
- candidate_format_version: v2
- title: agent roles schema + fail-closed validator
- status: promoted
- design_verdict: 实现缺失
- anchor_refs: IKSWBW 原文；agent-roles.toml
- decision_reason: 角色配置无 schema，路由失败无明确错误。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: agent-roles.toml 结构变更。
- non_goals: 不改 slot/pool（属 agent-table.toml）；不生成 agent-*.md（留后续）。
- acceptance_criteria: [AC-1: schema 定义, AC-2: 校验器 fail-closed]
- promotion_gate: self-review pass
- open_questions: []
- acceptance_reviews: [{round: 1, reviewer: self-review, mode: inline, verdict: pass, summary: 最小可验证切片}]
- promoted_issue_id: I-20261104T080139Z-A
- promoted_issue_path: docs/B2-docs/runtime/agent-roles-schema/raw-20261104T080139Z/issues/I-20261104T080139Z-A.md
- milestone: M-20261104T080139Z-A
- session_refs: [{tool: codebuddy, session_id: current, jsonl_path: unavailable://session-api, role: worker}]
