---
candidate_id: C-20261211T101019Z-A
status: promoted
source_raw: raw-20261211T101019Z
created_at: 2026-12-11
milestone: M-20261211T101019Z-A
---

## C-20261211T101019Z-A: pr-create gate 基线切换
- candidate_format_version: v2
- title: develop dirty 时 gate 基线改用 origin ref
- status: promoted
- design_verdict: 实现未完成
- milestone: M-20261211T101019Z-A
- anchor_refs: pr-create-guarded:179-215,265-277; raw-20261208T050226Z
- decision_reason: 不放宽门禁；仅换 gate 基线，消除并发误报
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: 若 Step 1b 同步策略重构再对齐
- acceptance_criteria:
  - dirty/ff 失败时 _gate_base 指向 origin ref
  - 三处 gate --range 使用 _gate_base
- promotion_gate: RED→GREEN 单测 + bash -n
- open_questions: []
- accepted_reviews: []
- promoted_issue_id: I-20261211T101019Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/pr-create-gate-base/raw-20261211T101019Z/issues/I-20261211T101019Z-A.md
