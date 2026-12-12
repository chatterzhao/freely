---
candidate_id: C-20261210T082916Z-A
status: promoted
source_raw: raw-20261210T082916Z
created_at: 2026-12-10
milestone: M-20261210T082916Z-A
---

## C-20261210T082916Z-A: config upsert 保留注释
- candidate_format_version: v2
- title: 原地编辑 config.toml，保留模板注释与已有值
- status: promoted
- design_verdict: 实现未完成
- milestone: M-20261210T082916Z-A
- anchor_refs: freely_config.py:131-154; templates/config.toml.example:5-8
- decision_reason: 兑现模板自述契约；freely_config.py 不受行数门禁
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: N/A
- acceptance_criteria:
  - upsert 保留注释与已有值
  - write_config_toml 不再双写
  - 换行值产出合法 TOML
- promotion_gate: RED→GREEN 单测
- open_questions: []
- accepted_reviews: []
- promoted_issue_id: I-20261210T082916Z-A
- promoted_issue_path: docs/B2-docs/config/config-upsert-preserve/raw-20261210T082916Z/issues/I-20261210T082916Z-A.md
