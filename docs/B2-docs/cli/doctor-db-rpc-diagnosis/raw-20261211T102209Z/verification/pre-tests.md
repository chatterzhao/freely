# Pre-Tests: I-20261211T102209Z-A
- issue_id: I-20261211T102209Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: doctor 报 db_rpc_socket 状态；socket 缺失时给「先启动 daemon」指引；原 slot 指引保留
- acceptance_target: raw 期望：诊断与真实根因一致
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 源码结构断言 helper 与两类指引存在；功能运行 doctor 于无 daemon 项目断言输出 db_rpc_socket: MISSING 与 daemon start
- target_environment: fix/raw-20261211T102209Z-acp-rpc-socket-degrade
- required_evidence: OK_DB_SOCKET_HELPER / OK_DOCTOR_MISSING_SOCKET_DIAGNOSIS / OK_FAIL_CLOSED_ACTIONABLE_GUIDANCE
- evidence_level: integration
- artifact_ref: docs/B2-docs/cli/doctor-db-rpc-diagnosis/raw-20261211T102209Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-doctor-db-rpc-diagnosis.py
- expected_output: OK_DB_SOCKET_HELPER / OK_DOCTOR_MISSING_SOCKET_DIAGNOSIS / OK_FAIL_CLOSED_ACTIONABLE_GUIDANCE
- expected_RED_output: 基线无 _db_rpc_socket_for_project / db_rpc_socket: MISSING
- actual_RED_output: 基线 helper=False doctor diag=False
- evidence_file: docs/B2-docs/cli/doctor-db-rpc-diagnosis/raw-20261211T102209Z/verification/test-evidence/acceptance-1.log
- actual_output: OK_* all green
- red-green-status: green
- status: passed
- red_how: fix — 基线无 socket 诊断；修复后 doctor 与身份指引均可执行。

## Unit
- acceptance_target: 源码结构断言
- testing_layer: unit
- target_environment: fix/raw-20261211T102209Z-acp-rpc-socket-degrade
- required_evidence: AT-001 三行 OK
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-doctor-db-rpc-diagnosis.py 三行 OK。

## Integration
- acceptance_target: doctor 功能输出
- testing_layer: integration
- target_environment: test-pre-merge-20261211T102209Z-acp-rpc-socket-degrade
- required_evidence: 在 test 工位重跑 AT-001 green
- blocker_taxonomy: execution_pending_or_failed
1. test 工位重跑 AT-001。

## End-to-End
- acceptance_target: 沿 fix → develop 晋级
- testing_layer: end_to_end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 含诊断逻辑。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: dogfood-freely 无 DB daemon，doctor 实测输出 MISSING 与 daemon start 指引。
