---
candidate_id: C-20261208T134959Z-A
status: promoted
source_raw: raw-20261208T134959Z
created_at: 2026-12-08
milestone: M-20261208T134959Z-A
---
## C-20261208T134959Z-A: claim 租约 TTL + 过期接管
- candidate_format_version: v2
- title: doing claim 记录租约字段 + 过期判定 + 安全接管
- milestone: M-20261208T134959Z-A
- status: promoted
- promoted_issue_id: I-20261208T134959Z-A
- promoted_issue_path: docs/B2-docs/ibm/claim-lease-atomic/raw-20261208T134959Z/issues/I-20261208T134959Z-A.md
- design_verdict: 实现不完整（无 TTL/心跳）
- anchor_refs: platform-adapter.py:1318/1486, wt-create:414, wt-close:134
- decision_reason: 崩溃后 claim 永久锁死；共享 session_id 需设备/身份字段区分。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: claim 契约或 wt-create 决策链变更。
- non_goals: git ref CAS（refs/freely/*）、平台 comment 可见性、TTL 心跳守护进程——均有 open questions，后续 lane。
- acceptance_criteria:
  - AC-1: claim 记录含 harness/heartbeat_at/lease_expires_at。
  - AC-2: 过期 foreign claim 可接管并留审计；未过期仍拒绝。
  - AC-3: 既有 doing 相关测试不回归。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 最小可行范围收敛合理，open questions 显式排除。
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
