---
candidate_id: C-20261207T042711Z-A
status: promoted
source_raw: raw-20261207T042711Z
created_at: 2026-12-07
milestone: M-20261207T042711Z-A
---

## C-20261207T042711Z-A: raw_reconciliation 内联 strip_local_h1

- candidate_format_version: v2
- title: _body 内联同义 strip_local_h1，与 platform_body 投影对齐
- status: promoted
- design_verdict: 实现偏差
- anchor_refs: issue_create_contract.py:123（strip_local_h1）；raw_reconciliation.py:_body（未 strip）
- decision_reason: 最小、无新依赖、语义与 platform_body 对齐；避免 import 链破坏纯函数定位。
- next_action: B2 物化 I-20261207T042711Z-A：内联 _strip_local_h1 并在 _body 调用；新增回归测试；RED→dev→GREEN。
- revisit_trigger: 若后续还需 strip_repeated_header 幂等，再评估是否抽共享 helper。
- acceptance_criteria:
  - feedback 形式（含 H1）本地 body 与 platform 投影同 fingerprint。
  - 真 human body 变化仍检出。
  - 回归测试 RED 红、修复后绿。
- promotion_gate: 内联 strip + 测试通过；真分歧检出不削弱。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核 platform_body 与 reconcile 的 strip 差异，确认实现偏差、Option A 最小。
    verdict: pass
- promoted_issue_id: I-20261207T042711Z-A
- promoted_issue_path: docs/B2-docs/gate/raw-reconcile-h1-strip/raw-20261207T042711Z/issues/I-20261207T042711Z-A.md
- milestone: M-20261207T042711Z-A
- session_refs: []