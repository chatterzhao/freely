---
candidate_id: C-20261209T075227Z-A
status: promoted
source_raw: raw-20261209T075227Z
created_at: 2026-12-09
milestone: M-20261209T075227Z-A
---

## C-20261209T075227Z-A: docs-migrate.py CLI 入口补齐

- candidate_format_version: v2
- title: 新增 bin/docs 薄封装并暴露 freely docs migrate/scan
- status: promoted
- design_verdict: 实现不完整
- anchor_refs: scripts/quality/docs-migrate.py:138（subcommand 定义）；bin/docs-validate（薄封装范式）；tests/unit/test-docs-migrate.py（现有单测）；Gitee IL1MWB 原文
- decision_reason: 能力实现已落盘但入口缺失；薄封装转发参数即可恢复可达性，零重写、零第二套实现。
- next_action: B2 物化 I-20261209T075227Z-A → RED → dev 新增 bin/docs + freely 派发 → GREEN → PR → merge → wt-close
- revisit_trigger: 若 docs-migrate.py 新增 subcommand 且需同步派发时再评估
- acceptance_criteria:
  - bin/docs 存在且可执行，转发参数到 docs-migrate.py
  - freely docs migrate/scan 可派发（默认 dry-run / 只读）
  - 既有 tests/unit/test-docs-migrate.py 全绿
- promotion_gate: 上述三条在 pre-tests 中可执行
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: plan-subagent
  - summary: 根因为双 lane 合入遗漏 CLI 入口；Option B 与既有 bin/docs-validate 同构
  - verdict: pass
- promoted_issue_id: I-20261209T075227Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/docs-migrate-cli/raw-20261209T075227Z/issues/I-20261209T075227Z-A.md
- milestone: M-20261209T075227Z-A
- session_refs: []
