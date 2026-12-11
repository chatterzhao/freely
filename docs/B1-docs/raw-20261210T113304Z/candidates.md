---
candidate_id: C-20261210T113304Z-A
status: dropped
source_raw: raw-20261210T113304Z
created_at: 2026-12-10
milestone: M-20261210T113304Z-A
---

## C-20261210T113304Z-A: 项目级 ACP overlay（dropped — 已被覆盖）
- candidate_format_version: v2
- title: harness-status 项目级 overlay 已由 9ac45c00d 实现
- status: dropped
- design_verdict: 诉求已被覆盖者实现
- decision_reason: 覆盖者 commit 9ac45c00d / raw-20261210T120250Z；实测 harness-status --project 报 known=true satisfied=true
- next_action: N/A（dropped）
- revisit_trigger: 覆盖者被回滚且 known=false 复现时重开
- acceptance_criteria: []
- promotion_gate: N/A
- open_questions: []
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 实测覆盖者已生效，无剩余实现面
  - verdict: pass
- promoted_issue_id: ''
- promoted_issue_path: ''
- milestone: M-20261210T113304Z-A
- session_refs: []
