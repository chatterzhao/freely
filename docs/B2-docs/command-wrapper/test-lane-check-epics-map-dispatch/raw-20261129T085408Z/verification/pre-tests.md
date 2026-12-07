# Pre-Tests: 暴露 test-lane 与 check-epics-map
- issue_id: I-20261129T085408Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: dispatch 暴露 test-lane 与 check-epics-map
- acceptance_target: runtime dispatch case 同时含两个命令
- testing_layer: unit
- target_environment: test-pre-merge-20261129T085408Z-expose-test-lane-check-epics-map
- required_evidence: 静态解析 dispatch 集合含 test-lane 与 check-epics-map
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/test-lane-check-epics-map-dispatch/raw-20261129T085408Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-test-lane-check-epics-map-dispatch.py at-001
- expected_output: PASS at-001: dispatch exposes test-lane and check-epics-map
- expected_RED_output: FAIL at-001: dispatch missing test-lane/check-epics-map
- actual_RED_output: FAIL at-001: dispatch missing test-lane/check-epics-map
- actual_output: PASS at-001: dispatch exposes test-lane and check-epics-map
- evidence_file: docs/B2-docs/command-wrapper/test-lane-check-epics-map-dispatch/raw-20261129T085408Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前 dispatch 不含两命令，静态断言失败

### acceptance-AT-002
- id: AT-002
- requirement: 从其他 cwd 端到端可调用两个命令
- acceptance_target: 在 /tmp 下 `bin/freely check-epics-map --project <root>` exit 0 输出 epics-map；`bin/freely test-lane --help` exit 0 输出 Usage，无 unknown command
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261129T085408Z-expose-test-lane-check-epics-map → develop merge chain
- required_evidence: 两子进程 rc=0 且输出符合预期、无 unknown command
- evidence_level: real_env
- artifact_ref: docs/B2-docs/command-wrapper/test-lane-check-epics-map-dispatch/raw-20261129T085408Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-test-lane-check-epics-map-dispatch.py at-002
- expected_output: PASS at-002: test-lane and check-epics-map callable from other cwd
- expected_RED_output: FAIL at-002: command returned unknown command
- actual_RED_output: FAIL at-002: command returned unknown command
- actual_output: PASS at-002: test-lane and check-epics-map callable from other cwd
- evidence_file: docs/B2-docs/command-wrapper/test-lane-check-epics-map-dispatch/raw-20261129T085408Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 修复前两命令走 unknown command 分支 exit 1，子进程断言失败

## Unit
- acceptance_target: dispatch 静态含 test-lane 与 check-epics-map
- testing_layer: unit
- target_environment: test-pre-merge-20261129T085408Z-expose-test-lane-check-epics-map
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-test-lane-check-epics-map-dispatch.py at-001`，断言 dispatch 集合含两命令（AT-001，证据 at-001.log）。

## Integration
- acceptance_target: 经 bin/freely 透传到 bin/test-lane、bin/check-epics-map
- testing_layer: integration
- target_environment: test-pre-merge-20261129T085408Z-expose-test-lane-check-epics-map
- required_evidence: AT-002 覆盖
- blocker_taxonomy: execution_pending_or_failed
1. 由 AT-002 子进程经 bin/freely 调用两个命令覆盖 dispatch→bin 透传（证据 at-002.log）。

## End-to-End
- acceptance_target: 从其他 cwd 调用两个公开命令
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261129T085408Z-expose-test-lane-check-epics-map → develop merge chain
- required_evidence: AT-002 通过 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-test-lane-check-epics-map-dispatch.py at-002`，从 /tmp 调用并断言输出（AT-002，证据 at-002.log）。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实子进程调用 bin/freely，非 mock
