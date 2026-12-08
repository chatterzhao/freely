# Pre-Tests: 凭据就绪与 auth 引导
- issue_id: I-20261208T162331Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 凭据就绪聚合与 auth 引导
- acceptance_target: 用户可一条命令查看各平台凭据状态
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 隔离 python
- required_evidence: 2 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/credential-readiness/raw-20261208T162331Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-credential-readiness.py
- expected_output: SUMMARY: 2 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 2 failed
- actual_RED_output: SUMMARY: 0 ok, 2 failed（基线无聚合函数与 auth 命令）
- actual_output: SUMMARY: 2 ok, 0 failed
- evidence_file: docs/B2-docs/platform/credential-readiness/raw-20261208T162331Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 断言 credential_readiness 聚合两平台、freely auth 在 dispatch 中
- red_how: fix — 基线无能力，必 RED。

## Unit
- acceptance_target: 聚合契约
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-credential-readiness-01.sh

## Integration
- acceptance_target: 聚合与 dispatch
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 2 ok
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-credential-readiness.py

## End-to-End
- acceptance_target: auth 命令可用
- testing_layer: end-to-end
- target_environment: 静态检查
- required_evidence: dispatch 存在
- blocker_taxonomy: execution_pending_or_failed
1. grep -n 'auth) cmd_auth' docs/system/workspace/scripts/runtime/freely

## Real-Environment
- real_environment_status: pass
- real_environment_reason: test-pre-merge 工位绑定 HEAD 执行测试全绿。
