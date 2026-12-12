---
candidate_id: C-20261210T083034Z-A
status: promoted
source_raw: raw-20261210T083034Z
created_at: 2026-12-10
milestone: M-20261210T083034Z-A
---

## C-20261210T083034Z-A: init 下一步提示按实际结果生成
- candidate_format_version: v2
- title: 移除「至少需确认 FREELY_REPO_PLATFORMS」，指向 config.toml.example
- status: promoted
- design_verdict: 实现未完成
- milestone: M-20261210T083034Z-A
- anchor_refs: freely:21327 自动探测; freely:21695-21697 旧提示; check-runtime-size 预算
- decision_reason: 删行修复，契合行数门禁，不改变 init 行为
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: N/A
- acceptance_criteria:
  - 下一步框不再出现「至少需确认: FREELY_REPO_PLATFORMS」
  - 下一步框指向 .freely/config.toml.example
  - 净减行数（不增加 runtime 行数）
- promotion_gate: RED→GREEN 单测通过 + 行数不增
- open_questions: []
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 删行修复，指向模板
  - verdict: pass
- promoted_issue_id: I-20261210T083034Z-A
- promoted_issue_path: docs/B2-docs/cli/init-next-steps/raw-20261210T083034Z/issues/I-20261210T083034Z-A.md
