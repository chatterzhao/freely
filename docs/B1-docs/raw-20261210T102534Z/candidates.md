---
candidate_id: C-20261210T102534Z-A
status: promoted
source_raw: raw-20261210T102534Z
created_at: 2026-12-10
milestone: M-20261210T102534Z-A
---

## C-20261210T102534Z-A: 正文截断告警
- candidate_format_version: v2
- title: platform_body 截断时 stderr 告警并指出丢弃行数
- status: promoted
- design_verdict: 实现未完成
- milestone: M-20261210T102534Z-A
- anchor_refs: issue_create_contract.py:45,301
- decision_reason: 最小改动加可观测性，不改 rc 与调用方契约
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: 若决定取消硬上限再立项
- acceptance_criteria:
  - 超 80 行时 stderr 有 WARNING 且含丢弃行数
  - rc 不变、截断行为不变
- promotion_gate: RED→GREEN 单测
- open_questions: []
- accepted_reviews: []
- promoted_issue_id: I-20261210T102534Z-A
- promoted_issue_path: docs/B2-docs/platform/issue-body-truncation-warning/raw-20261210T102534Z/issues/I-20261210T102534Z-A.md
