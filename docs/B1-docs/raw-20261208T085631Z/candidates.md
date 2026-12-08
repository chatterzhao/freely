---
candidate_id: C-20261208T085631Z-A
status: promoted
source_raw: raw-20261208T085631Z
created_at: 2026-12-08
milestone: M-20261208T085631Z-A
---
## C-20261208T085631Z-A: 假闭环门禁（I-* 存在性）
- candidate_format_version: v2
- title: promote-finalize 前复用 _primary_child 验证 I-* 真实存在
- milestone: M-20261208T085631Z-A
- status: promoted
- promoted_issue_id: I-20261208T085631Z-A
- promoted_issue_path: docs/B2-docs/ibm/doing-label-preserve-reap/raw-20261208T085631Z/issues/I-20261208T085631Z-A.md
- design_verdict: 实现不完整（期望1已由他人完成）
- anchor_refs: cmd-promote-finalize.sh, raw_lifecycle_effects.py:20, raw-20261125T071429Z
- decision_reason: raw 被 absorb 到不存在的 I-* 却关闭=假闭环；复用既有 _primary_child 单一真源。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: issue-sync promote-finalize 或 I-* 解析契约变更。
- non_goals: 期望2/3（孤儿 doing 收敛+审计）范围大，记为后续；期望1 不重复实现。
- acceptance_criteria:
  - AC-1: promote-finalize 前调用 _primary_child 验证 I-* 存在，缺失即拒绝。
  - AC-2: 验证在写本地状态与平台关单之前。
  - AC-3: 既有 doing-preserve 测试不回归（7 ok）。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 假闭环根因清晰，复用既有解析器，范围收敛合理。
- promoted_issue_id: I-20261208T085631Z-A
- promoted_issue_path: docs/B2-docs/ibm/doing-label-preserve-reap/raw-20261208T085631Z/issues/I-20261208T085631Z-A.md
- milestone: M-20261208T085631Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
