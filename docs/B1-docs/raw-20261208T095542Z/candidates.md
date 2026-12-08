---
candidate_id: C-20261208T095542Z-A
status: promoted
source_raw: raw-20261208T095542Z
created_at: 2026-12-08
milestone: M-20261208T095542Z-A
---
## C-20261208T095542Z-A: closeout unknown + evidence 路径修复
- candidate_format_version: v2
- title: PR 读取三态 + HARD_EXCLUDED 路径语义
- milestone: M-20261208T095542Z-A
- status: promoted
- promoted_issue_id: I-20261208T095542Z-A
- promoted_issue_path: docs/B2-docs/gate/closeout-unknown-semantics/raw-20261208T095542Z/issues/I-20261208T095542Z-A.md
- design_verdict: bug
- anchor_refs: raw_closeout_gate.py:90-111, test-evidence.py:38/200
- decision_reason: 读取失败被伪造为 absence；子串匹配误伤 epic 目录名。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 平台 PR API 语义或 sensitive paths 格式变更。
- non_goals: 不改 LAWS §79；不改 issue-sync 关单流程。
- acceptance_criteria:
  - AC-1: _open_pr_to_develop 三态，读失败返回 None。
  - AC-2: closeout gate 对 unknown 按 debt 放行并告警，confirmed-no-PR 仍拒绝。
  - AC-3: HARD_EXCLUDED 用分段前缀，docs/B2-docs 下 issue 文档不误伤。
  - AC-4: sensitive glob `**` 正确匹配深层路径。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 两处根因均有受控证据，不绕过门禁。
- session_refs:
  - tool: codebuddy
  - session_id: current
