# Candidates

## C-20261210T083002Z-A: 补 harness validator overlay 回归测试

- candidate_format_version: v2
- title: 恢复 bin/test-all 已注册的 harness 双模型 overlay 回归测试
- status: promoted
- decision_reason: bin/test-all CORE/CI_CORE 注册了全仓不存在的 test-harness-validator-overlay.py；实现 raw-20261209T080531Z 已落地但回归测试遗漏，需补齐而非删注册。
- next_action: B2 物化 I-* → RED 复现（test-all failing）→ 补测试 → GREEN → PR 生命周期
- revisit_trigger: 若 bin/test-all 测试注册契约被正式移除，需重审。
- acceptance_criteria:
  - docs/system/workspace/scripts/tests/test-harness-validator-overlay.py 存在且可执行
  - 显式 project overlay 对 harness_config 与 harness_status 均可见（异 cwd）
  - 两模型对 overlay 工具的 session_new/resume/fork/acp_handshake 判据一致
  - handshake_supported=false 在两模型均判 unsupported
  - bin/test-all 不再把该测试计为 failing
- promotion_gate: B1 判定继续；注册行与缺失文件均已实证；无覆盖者。
- design_verdict: bug（测试契约悬空）
- anchor_refs:
  - bin/test-all:30,126
  - docs/system/workspace/scripts/runtime/harness_config.py
  - docs/system/workspace/scripts/runtime/harness_status.py
  - https://github.com/chatterzhao/freely/issues/5277
- promoted_issue_id: I-20261210T083002Z-A
- promoted_issue_path: docs/B2-docs/tooling/acp-tool-config/raw-20261210T083002Z/issues/I-20261210T083002Z-A.md
- milestone: M-20261210T083002Z-A
- session_refs: []
