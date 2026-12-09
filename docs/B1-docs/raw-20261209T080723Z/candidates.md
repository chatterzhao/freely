---
candidate_id: C-20261209T080723Z-A
status: promoted
source_raw: raw-20261209T080723Z
created_at: 2026-12-09
milestone: M-20261209T080723Z-A
---

## C-20261209T080723Z-A: registry permission.mechanism 接线 + bridge_socket_suffix 移除

- candidate_format_version: v2
- title: 运行时按 registry permission.mechanism 决定是否 session/set_mode，移除死字段 bridge_socket_suffix
- status: promoted
- design_verdict: 实现不完整
- anchor_refs: docs/system/workspace/tools/tool-registry.toml:67「mechanism = "session_set_mode" # apply via ACP session/set_mode RPC」；runtime/acp-bridge.py:585「session/set_mode is claude-agent-acp specific」；B2-docs/tooling/acp-tool-config/raw-20261205T071215Z（overlay 整块覆盖语义）；本 raw issue qoder 实测证据
- decision_reason: 配置意图已声明且 overlay 可读取，但运行时消费端缺失。接线 mechanism 满足 qoder 等自定义 ACP 纯配置启用；bridge_socket_suffix 与 base_tool socket 命名重复，移除以消除死配置。不触碰 overlay 合并语义，保证 4 工具不回归。
- next_action: B2 物化 I-20261209T080723Z-A（prd/pre-tests/tasks/IDN）→ RED 测试 → dev 实现 freely 参数传递 + acp-bridge 机制判定 + registry 字段清理 → GREEN → PR 门禁合并
- revisit_trigger: 当出现第二种需要运行时读取的 permission 字段（如自定义 mode id 映射无法用 CLAUDE_CODE_PERMISSION_MODE 表达）时，再评估 registry 配置面扩展
- acceptance_criteria:
  - overlay 声明 `permission.mechanism = "session_set_mode"` 的自定义工具（binary 名不含 claude-agent-acp），bridge 在 session/new 与 session/resume 后确实发起 `session/set_mode`
  - `permission.mechanism != session_set_mode` 的工具（codex/opencode/cline 走 slot_config_toml/env_var/cli_flag）不发起 `session/set_mode`，行为与修复前一致
  - 未传 mechanism 参数时回退旧 binary 名判定，既有调用方不回归
  - `bridge_socket_suffix` 在 tool-registry.toml 与 tool-registry.toml.example 中零残留
- promotion_gate: 上述四条在 pre-tests 中逐条可执行；接线测试可在 core-runtime unit 门禁下运行，且静态断言验证字段零残留
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: plan-subagent
  - summary: 根因（配置声明与消费端断裂）与证据链已确认；Option B 以声明式 mechanism 判定替代 binary 名硬编码，保留回退兼容，避免引入与 base_tool 冲突的第二 socket 命名源
  - verdict: pass
- promoted_issue_id: I-20261209T080723Z-A
- promoted_issue_path: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/issues/I-20261209T080723Z-A.md
- milestone: M-20261209T080723Z-A
- session_refs: []
