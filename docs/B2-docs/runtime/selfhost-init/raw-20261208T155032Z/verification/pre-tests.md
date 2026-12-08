# Pre-Tests: self-host hook 同步
- issue_id: I-20261208T155032Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: source==target 短路
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T155032Z-selfhost-init-hooks
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言身份比较与 return 0
- artifact_ref: docs/B2-docs/runtime/selfhost-init/raw-20261208T155032Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-selfhost-hook-sync.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/runtime/selfhost-init/raw-20261208T155032Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧代码无身份检查，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 临时目录原子替换且失败保留现有钩子
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261208T155032Z-selfhost-init-hooks
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 断言 _tmp_hooks、cp -R 到临时目录、mv 原子替换
- artifact_ref: docs/B2-docs/runtime/selfhost-init/raw-20261208T155032Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-selfhost-hook-sync.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/runtime/selfhost-init/raw-20261208T155032Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧代码直接 rm -rf，断言必失败。

## Unit
1. AT-001/002: hook 同步契约。
- acceptance_target: 破坏性操作防护
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 失败保留。
- acceptance_target: 现有钩子
- testing_layer: integration
- target_environment: test-pre-merge-20261208T155032Z-selfhost-init-hooks
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 自举 init 不再删钩子。
- acceptance_target: self-host 可用性
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T155032Z-selfhost-init-hooks
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约测试验证身份短路与原子替换。
