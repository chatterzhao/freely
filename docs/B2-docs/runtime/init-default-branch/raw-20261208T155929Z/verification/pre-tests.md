# Pre-Tests: init master 分支提示
- issue_id: I-20261208T155929Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: master 检测给出一行修复命令
- acceptance_target: AC-1/2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T155929Z-init-default-branch
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言错误块含 master 提示与 branch -m master main
- artifact_ref: docs/B2-docs/runtime/init-default-branch/raw-20261208T155929Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-init-master-branch.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 1 test OK
- evidence_file: docs/B2-docs/runtime/init-default-branch/raw-20261208T155929Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧提示无 master 一行修复，断言必失败。

## Unit
1. AT-001: 提示契约。
- acceptance_target: master 分支引导
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-001: 错误分支校验。
- acceptance_target: 分支规范
- testing_layer: integration
- target_environment: test-pre-merge-20261208T155929Z-init-default-branch
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 新项目 init 可用性。
- acceptance_target: 首跳成本
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T155929Z-init-default-branch
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约测试验证提示内容。
