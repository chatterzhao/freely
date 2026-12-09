---
candidate_id: C-20261201T064305Z-A
status: promoted
source_raw: raw-20261201T064305Z
created_at: 2026-12-07
milestone: M-20261201T064305Z-A
---

## C-20261201T064305Z-A: raw 对账把 phase_state/canonical 行归一化为投影

- candidate_format_version: v2
- title: phase_state/canonical table rows 与 updated 一样用占位符比较，真 open/closed 分歧仍由 state 字段检出
- status: promoted
- design_verdict: 实现偏差
- anchor_refs: raw_reconciliation.py:34（严格表行）；raw_reconciliation.py:35-36（updated 占位范式）；raw_reconciliation.py:105-106（state 独立）；test-updated-row-reconciliation.py:78-80（需反转的旧断言）
- decision_reason: 投影行漂移是假漂移，真生命周期分歧由独立 state 字段承载；对齐 updated 范式最小且根治。
- next_action: B2 物化 I-20261201T064305Z-A：归一化 phase_state/canonical 行；反转既有测试旧断言；新增 test-raw-reconciliation-projection-rows.py；RED→dev→GREEN。
- revisit_trigger: 若未来把 phase_state 赋值语义纳入 state 之外，需重新审视。
- acceptance_criteria:
  - phase_state/canonical 表行漂移不产生 fingerprint 分叉。
  - 真 open/closed（state 字段）分歧仍检出。
  - 回归测试 RED 红、修复后绿；既有 test-updated-row-reconciliation 同步反转。
- promotion_gate: 归一化 + 测试通过，真 state 分歧检出不削弱。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核三源漂移与 state 字段独立性，确认实现偏差、Option A 最小。
    verdict: pass
- promoted_issue_id: I-20261201T064305Z-A
- promoted_issue_path: docs/B2-docs/gate/raw-reconciliation-projection-rows/raw-20261201T064305Z/issues/I-20261201T064305Z-A.md
- milestone: M-20261201T064305Z-A
- session_refs: []