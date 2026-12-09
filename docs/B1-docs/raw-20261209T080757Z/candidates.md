# Candidates

## C-20261209T080757Z-A: slot base_tool 以 registry 为准

- candidate_format_version: v2
- title: 单一 resolver 替代硬编码 slot 解析
- status: promoted
- decision_reason: 硬编码 [a-z]+ 与首段切分拒绝合法工具名且各处解析分歧
- next_action: 共享 resolver + 三处接入 + 单测
- revisit_trigger: N/A
- acceptance_criteria:
  - qoder-cli/qoder2/my_tool 等已注册名可通过校验并正确解析
  - 未注册 base_tool 仍被拒且列出支持列表
  - 现有 4 工具解析不变
  - 多处解析收敛到同一实现
- promotion_gate: B1 判定继续
- open_questions: []
- design_verdict: 实现未完成（多处硬编码）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/freely:125
  - docs/system/workspace/scripts/runtime/harness_config.py:35
  - docs/system/workspace/scripts/runtime/tool-registry.toml
- promoted_issue_id: I-20261209T080757Z-A
- promoted_issue_path: docs/B2-docs/config/tool-registry/raw-20261209T080757Z/issues/I-20261209T080757Z-A.md
- milestone: M-20261209T080757Z-A
- session_refs: []
