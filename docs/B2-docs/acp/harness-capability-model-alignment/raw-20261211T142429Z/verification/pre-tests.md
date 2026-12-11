# Pre-Tests: I-20261211T142429Z-A
- issue_id: I-20261211T142429Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: handshake_supported=false 时 harness_config 与 harness_status 均报 unsupported；支持握手的工具两模型均 satisfied；真实 registry hwdevspace 降级
- acceptance_target: raw 期望：消除第二套语义分叉
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 直接调用两个模型的 capabilities 函数，对 false/true 两种声明断言；读取真实 tool-registry.toml 断言 hwdevspace 降级
- target_environment: fix/raw-20261211T142429Z-harness-config-role-align
- required_evidence: OK_CONFIG_UNSUPPORTED / OK_MODELS_AGREE / OK_SUPPORTED_UNCHANGED
- evidence_level: mock
- artifact_ref: docs/B2-docs/acp/harness-capability-model-alignment/raw-20261211T142429Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-harness-config-handshake-align.py
- expected_output: OK_CONFIG_UNSUPPORTED / OK_MODELS_AGREE / OK_SUPPORTED_UNCHANGED
- expected_RED_output: AssertionError: harness_config session_new not unsupported
- actual_RED_output: AssertionError: harness_config session_new not unsupported
- evidence_file: docs/B2-docs/acp/harness-capability-model-alignment/raw-20261211T142429Z/verification/test-evidence/acceptance-1.log
- actual_output: OK_* all green
- red-green-status: green
- status: passed
- red_how: fix — 基线 harness_config 忽略 handshake_supported；修复后两模型一致。

## Unit
- acceptance_target: 能力判据一致性单测
- testing_layer: unit
- target_environment: fix/raw-20261211T142429Z-harness-config-role-align
- required_evidence: AT-001 三行 OK
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-harness-config-handshake-align.py 三行 OK。

## Integration
- acceptance_target: 既有 harness 测试无回归
- testing_layer: integration
- target_environment: test-pre-merge-20261211T142429Z-harness-config-role-align
- required_evidence: test-hwdevspace-acp-adapter.py / test-harness-role.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. test-hwdevspace-acp-adapter.py 3 tests OK；test-harness-role.py 2 tests OK。

## End-to-End
- acceptance_target: 沿 fix → develop 晋级
- testing_layer: end_to_end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 含对齐判据。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯 Python 判据，单测覆盖两模型与真实 registry；dogfood 配置已在 raw-20261211T100443Z 验证。
