# Pre-Tests: create_pr role-aware
- issue_id: I-20261211T165154Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: create_pr role 模式只 primary，intake 零 PR；legacy 保持全平台
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: test-adapter-write-roles.py stub 双平台
- target_environment: fix/raw-20261211T165154Z-adapter-write-roles
- required_evidence: 4 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/adapter-write-roles/raw-20261211T165154Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-adapter-write-roles.py
- expected_output: OK
- actual_output: 4 ok/0 failed
- actual_RED_output: 修复前 create_pr 顶层遍历所有 _handlers，role 模式仍把 PR 建到 intake（测试断言 intake got PR 失败）。
- evidence_file: docs/B2-docs/platform/adapter-write-roles/raw-20261211T165154Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix
## Unit
- acceptance_target: create_pr 角色收敛
- testing_layer: unit
- target_environment: fix/raw-20261211T165154Z-adapter-write-roles
- required_evidence: 4 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-adapter-write-roles.py
## Integration
- acceptance_target: 角色契约回归
- testing_layer: integration
- target_environment: fix/raw-20261211T165154Z-adapter-write-roles
- required_evidence: 62 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-platform-capability-roles.py
## End-to-End
- acceptance_target: role 模式 intake 零 PR
- testing_layer: end-to-end
- target_environment: fix/raw-20261211T165154Z-adapter-write-roles
- required_evidence: stub 验证
- blocker_taxonomy: execution_pending_or_failed
1. 双 handler stub
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实模块加载 + stub 调用
