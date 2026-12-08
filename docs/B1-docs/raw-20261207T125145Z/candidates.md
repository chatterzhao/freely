---
candidate_id: C-20261207T125145Z-A
status: promoted
source_raw: raw-20261207T125145Z
created_at: 2026-12-08
milestone: M-20261207T125145Z-A
---
## C-20261207T125145Z-A: feedback edit 平台元数据保真
- candidate_format_version: v2
- title: discovery 回读平台真实 body；edit 用 platform_body 投影
- milestone: M-20261207T125145Z-A
- status: promoted
- promoted_issue_id: I-20261207T125145Z-A
- promoted_issue_path: docs/B2-docs/ibm/feedback-edit-metadata-fidelity/raw-20261207T125145Z/issues/I-20261207T125145Z-A.md
- design_verdict: 实现不完整
- anchor_refs: feedback_edit_discovery.py:47, runtime/freely:25205, issue_create_contract.py:183/243
- decision_reason: 复用统一契约，避免第二套格式；平台为真相源。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: 平台 body 格式或 feedback edit 流程变更。
- non_goals: 不改平台写入适配层；不改 create/pull 侧契约。
- acceptance_criteria:
  - AC-1: discovery 回读平台 body 解析出完整 metadata 与真实 workflow_kind。
  - AC-2: edit 推送平台 body 用 platform_body 投影（HTML 注释格式），不回退 YAML。
  - AC-3: 既有 discovery 测试与 RED 测试全绿。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实，复用统一契约，边界清晰。
- promoted_issue_id: I-20261207T125145Z-A
- promoted_issue_path: docs/B2-docs/ibm/feedback-edit-metadata-fidelity/raw-20261207T125145Z/issues/I-20261207T125145Z-A.md
- milestone: M-20261207T125145Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
