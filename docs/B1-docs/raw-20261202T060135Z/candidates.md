---
candidate_id: C-20261202T060135Z-A
status: promoted
source_raw: raw-20261202T060135Z
created_at: 2026-12-02
milestone: M-20261202T060135Z-A
---
## C-20261202T060135Z-A: mktemp 字面 /tmp 模板
- candidate_format_version: v2
- title: feedback/raw-issue-pull 临时路径规避 Windows safe-delete
- status: promoted
- design_verdict: 实现不完整
- anchor_refs: CP-001；IKZQPG 原文
- decision_reason: 带盘符临时路径被 safe-delete 拒绝，导致 feedback 在适配器前退出。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: mktemp 模板规则变更。
- non_goals: 不改 safe-delete 守卫；不改平台适配器。
- acceptance_criteria: [AC-1: 三处生产 mktemp 用字面 /tmp, AC-2: 无 mktemp -t / TMPDIR 残留]
- promotion_gate: self-review pass
- open_questions: []
- acceptance_reviews: [{round: 1, reviewer: self-review, mode: inline, verdict: pass, summary: 单一根因，修复最小}]
- promoted_issue_id: I-20261202T060135Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/feedback-safe-delete/raw-20261202T060135Z/issues/I-20261202T060135Z-A.md
- milestone: M-20261202T060135Z-A
- session_refs: [{tool: codebuddy, session_id: current, jsonl_path: unavailable://session-api, role: worker}]
