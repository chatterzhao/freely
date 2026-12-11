---
candidate_id: C-20261211T080723Z-A
status: promoted
source_raw: raw-20261211T080723Z
created_at: 2026-12-11
milestone: M-20261211T080723Z-A
---

## C-20261211T080723Z-A: 适配层角色消费点接 config 真源
- candidate_format_version: v2
- title: 三处 role 消费点 + reconciliation gate 改用 config 基线
- status: promoted
- design_verdict: 实现未完成
- milestone: M-20261211T080723Z-A
- anchor_refs: platform-adapter.py:1545 role_env_with_config; platform_roles.resolve_roles; raw-20261211T080723Z 实测证据
- decision_reason: 复用既有 role_env_with_config，最小改动统一判据，不放宽门禁
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: N/A
- acceptance_criteria:
  - _issue_write_targets 在 config 角色下只把 primary 作为必需，intake 已有副本才 best-effort
  - _claim_platforms 在 config 角色下只认领 primary
  - pr_open_check 在 config 角色下优先探测 primary
  - raw-reconciliation-gate 以 config 为角色基线，receipt 出现 primary_platform/intake_platforms
  - primary 不可用仍 fail-closed
- promotion_gate: RED→GREEN 单测通过 + gate role-based 实测
- open_questions: []
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 统一角色判据来源，复用既有 helper
  - verdict: pass
- promoted_issue_id: I-20261211T080723Z-A
- promoted_issue_path: docs/B2-docs/platform/adapter-roles-config-env/raw-20261211T080723Z/issues/I-20261211T080723Z-A.md
