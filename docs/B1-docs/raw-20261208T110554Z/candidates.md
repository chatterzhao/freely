---
candidate_id: C-20261208T110554Z-A
status: promoted
source_raw: raw-20261208T110554Z
created_at: 2026-12-08
milestone: M-20261208T110554Z-A
---
## C-20261208T110554Z-A: 修复 raw 关单/pr-create 死锁
- candidate_format_version: v2
- title: 用 platform_state 修正 replica state 投影
- milestone: M-20261208T110554Z-A
- status: promoted
- promoted_issue_id: I-20261208T110554Z-A
- promoted_issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T110554Z/issues/I-20261208T110554Z-A.md
- design_verdict: bug
- anchor_refs: raw-reconciliation-gate.py:60, raw_closeout_gate.py:192, pr-create-guarded:113
- decision_reason: 生命周期态被误当平台态，导致 absorbed+open 永久 divergent。
- next_action: RED→dev→GREEN→PR→merge→platform close。
- revisit_trigger: platform_state 语义变更。
- non_goals: 不放宽任何门禁；不改 closeout gate 的 PR 要求。
- acceptance_criteria:
  - AC-1: local state 投影取 platform_state，legacy 回退 phase_state。
  - AC-2: absorbed + platform_state=open 不再触发 content_diverged。
  - AC-3: 平台 state 仍为事实维度，平台间不一致仍 block。
  - AC-4: 契约测试覆盖新映射与旧行为不回归。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 字段误用根因清晰，不绕过门禁。
- session_refs:
  - tool: codebuddy
  - session_id: current
