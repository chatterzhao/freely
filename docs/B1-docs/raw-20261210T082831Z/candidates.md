---
candidate_id: C-20261210T082831Z-A
status: promoted
source_raw: raw-20261210T082831Z
created_at: 2026-12-10
milestone: M-20261210T082831Z-A
---

## C-20261210T082831Z-A: ACP 二进制探测与 adapter 解耦
- candidate_format_version: v2
- title: init 无条件探测/下载 ACP binary
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: freely init ACP guard; tool_default_adapter_for_runtime; raw issue 实测
- decision_reason: 最小改动解耦，不影响 adapter 选路
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: N/A
- acceptance_criteria:
  - SDK 预检仍在 acp 守卫内
  - ACP 二进制探测在守卫外无条件执行
  - 默认 adapter 解析不变
- promotion_gate: RED→GREEN 单测通过
- open_questions: []
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 解耦探测与选路
  - verdict: pass
- promoted_issue_id: I-20261210T082831Z-A
- promoted_issue_path: docs/B2-docs/cli/init-acp-binary-detect/raw-20261210T082831Z/issues/I-20261210T082831Z-A.md
- milestone: M-20261210T082831Z-A
- session_refs: []
