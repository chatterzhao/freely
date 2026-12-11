# Pre-Tests: harness validator overlay 回归测试
- issue_id: I-20261210T083002Z-A
- owner_issue: docs/B2-docs/tooling/acp-tool-config/raw-20261210T083002Z/issues/I-20261210T083002Z-A.md

## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: 显式 project overlay 对 harness_config 与 harness_status 均可见
- acceptance_target: 验收标准 1——异 cwd 下两模型均解析出 testoverlay 工具
- testing_layer: unit
- target_environment: fix-raw-20261210T083002Z-acp-test-config
- required_evidence: 两模型 registry 都包含 testoverlay
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/acp-tool-config/raw-20261210T083002Z/verification/test-evidence/at-001.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: 异 cwd 下给两模型传同一显式 project，断言 overlay tool 出现在两者解析的 registry 中。
- test_command: python3 docs/system/workspace/scripts/tests/test-harness-validator-overlay.py HarnessValidatorOverlayTest.test_01_both_models_see_explicit_project_overlay
- expected_output: ok
- expected_RED_output: 修复前测试文件不存在，bin/test-all 计入 failing
- actual_output: ok（3/3 全绿，见 GREEN 证据）
- evidence_file: docs/B2-docs/tooling/acp-tool-config/raw-20261210T083002Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass

### acceptance-2
- id: AT-002
- requirement: 两模型对 overlay 工具能力判据一致，且 fork=native
- acceptance_target: 验收标准 2——session_new/resume/fork/acp_handshake 两模型一致
- testing_layer: unit
- target_environment: fix-raw-20261210T083002Z-acp-test-config
- required_evidence: 两模型能力字典在关键字段上相等
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/acp-tool-config/raw-20261210T083002Z/verification/test-evidence/at-002.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: 对比 harness_config._capabilities 与 harness_status.capabilities_for 的关键字段。
- test_command: python3 docs/system/workspace/scripts/tests/test-harness-validator-overlay.py HarnessValidatorOverlayTest.test_02_capability_truth_aligned_between_models
- expected_output: ok
- expected_RED_output: 修复前测试文件不存在
- actual_output: ok（关键字段一致，fork=native）
- evidence_file: docs/B2-docs/tooling/acp-tool-config/raw-20261210T083002Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass

### acceptance-3
- id: AT-003
- requirement: handshake_supported=false 在两模型均 unsupported
- acceptance_target: 验收标准 3——非握手 ACP 工具被两模型一致降级
- testing_layer: unit
- target_environment: fix-raw-20261210T083002Z-acp-test-config
- required_evidence: 两模型 session_new/resume/fork 均为 unsupported
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/acp-tool-config/raw-20261210T083002Z/verification/test-evidence/at-003.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: overlay 声明 handshake_supported=false，断言两模型关键能力均为 unsupported。
- test_command: python3 docs/system/workspace/scripts/tests/test-harness-validator-overlay.py HarnessValidatorOverlayTest.test_03_handshake_false_is_unsupported_in_both
- expected_output: ok
- expected_RED_output: 修复前测试文件不存在
- actual_output: ok（两模型一致 unsupported）
- evidence_file: docs/B2-docs/tooling/acp-tool-config/raw-20261210T083002Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass

## Unit
- acceptance_target: 三个 acceptance item 的单元判据
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 新增测试文件 3/3 OK
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. python3 docs/system/workspace/scripts/tests/test-harness-validator-overlay.py → Ran 3 tests, OK。

## Integration
- acceptance_target: bin/test-all 注册面不再悬空
- testing_layer: integration
- target_environment: feature-local
- required_evidence: bin/test-all:30,126 注册的文件存在且可执行
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. bin/test-all 两处注册路径指向的测试文件存在（git ls-files 含该文件，mode 100755）。

## End-to-End
- acceptance_target: 用户级 bin/test-all 不再把该测试计为 failing
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop merge chain
- required_evidence: test-gate run 绑定新 HEAD 且 rc=0
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. freely test-gate run --worktree <test-pre-merge> --command '<新测试>' → rc=0。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 worktree 下新增测试 3/3 OK，test-gate 绑定到 test-pre-merge HEAD。
