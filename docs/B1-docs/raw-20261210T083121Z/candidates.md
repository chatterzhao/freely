---
candidate_id: C-20261210T083121Z-A
status: promoted
source_raw: raw-20261210T083121Z
created_at: 2026-12-10
milestone: M-20261210T083121Z-A
---

## C-20261210T083121Z-A: 占位直接写入产物
- candidate_format_version: v2
- title: freely-package 占位写 OUTPUT 不写源码树
- status: promoted
- design_verdict: 实现未完成
- milestone: M-20261210T083121Z-A
- anchor_refs: bin/freely-package:216-232,291-295
- decision_reason: 保持生成占位的刻意设计，只修正写入位置
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: N/A
- acceptance_criteria:
  - 占位写入 $OUTPUT/$line
  - allowlist 分支不再写 $src、不再 cp
- promotion_gate: RED→GREEN 单测 + bash -n
- open_questions: []
- accepted_reviews: []
- promoted_issue_id: I-20261210T083121Z-A
- promoted_issue_path: docs/B2-docs/packaging/package-output-only/raw-20261210T083121Z/issues/I-20261210T083121Z-A.md
