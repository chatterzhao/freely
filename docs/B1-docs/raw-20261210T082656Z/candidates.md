---
candidate_id: C-20261210T082656Z-A
status: promoted
source_raw: raw-20261210T082656Z
created_at: 2026-12-10
milestone: M-20261210T082656Z-A
---

## C-20261210T082656Z-A: 远端 master 提示修复
- candidate_format_version: v2
- title: master 提示按本地存在性分支，远端-only 给正确指引
- status: promoted
- design_verdict: 实现未完成
- milestone: M-20261210T082656Z-A
- anchor_refs: freely:1285-1320; I-20261208T155929Z-A 复盘
- decision_reason: 只修提示不放宽门禁；follow-up 既有 owner
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: 若决定用 --allow-legacy-remote-branches 开关再立项
- acceptance_criteria:
  - 本地 master 存在才提示 git branch -m
  - 远端-only master 说明平台侧处理
- promotion_gate: RED→GREEN 单测 + bash -n
- open_questions: []
- accepted_reviews: []
- promoted_issue_id: I-20261210T082656Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/branch-gate-remote-master/raw-20261210T082656Z/issues/I-20261210T082656Z-A.md
