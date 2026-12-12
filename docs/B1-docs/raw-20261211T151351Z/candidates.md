---
candidate_id: C-20261211T151351Z-A
status: promoted
source_raw: raw-20261211T151351Z
created_at: 2026-12-11
milestone: M-20261211T151351Z-A
---

## C-20261211T151351Z-A: pr-review 环境 fail-closed 自检
- candidate_format_version: v2
- title: 分支/工位/diff 三项自检，缺失即阻断
- status: promoted
- design_verdict: 实现未完成
- milestone: M-20261211T151351Z-A
- anchor_refs: pr-review-guarded:189-193; :511-512
- decision_reason: 先做 fail-closed 子集；自动还原原语属另一 raw 边界
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: 环境还原原语落地后再补自愈
- acceptance_criteria:
  - 分支不存在时阻断并提示还原
  - 工位回退到 ROOT_DIR 时阻断
  - diff 为空时阻断
- promotion_gate: RED→GREEN 单测
- open_questions: []
- accepted_reviews: []
- promoted_issue_id: I-20261211T151351Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/pr-review-env-selfcheck/raw-20261211T151351Z/issues/I-20261211T151351Z-A.md
