# Candidates

## C-20261209T080904Z-A: fork 能力改由 registry 声明驱动

- candidate_format_version: v2
- title: 消除两处硬编码 tool→fork dict，统一到 registry
- status: promoted
- decision_reason: registry 声明被绕过，自定义工具无法自证 fork；两处 dict 重复是长期漂移风险
- next_action: 共享 helper + registry 显式 fork_mode + 单测
- revisit_trigger: N/A
- acceptance_criteria:
  - overlay 声明支持 fork 的自定义工具，两个校验器结论一致且与 registry 一致
  - 4 个内建工具 fork 结论不变（claude/opencode native，codex/cline degraded）
  - 代码中不再存在硬编码 tool→fork dict
- promotion_gate: B1 判定继续，无覆盖者
- open_questions: []
- design_verdict: 设计不完整（声明与实现脱节）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/harness_status.py:24
  - docs/system/workspace/scripts/runtime/harness_config.py:66
  - docs/system/workspace/tools/tool-registry.toml
- promoted_issue_id: I-20261209T080904Z-A
- promoted_issue_path: docs/B2-docs/config/tool-registry/raw-20261209T080904Z/issues/I-20261209T080904Z-A.md
- milestone: M-20261209T080904Z-A
- session_refs: []
