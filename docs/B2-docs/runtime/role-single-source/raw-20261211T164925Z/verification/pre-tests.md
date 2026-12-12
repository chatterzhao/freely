# Pre-Tests: role single-source guard
- issue_id: I-20261211T164925Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: 运行时单一真源守卫（origin 推导仅 init、Python 真源、config-aware）
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: test-role-single-source-guard.py 源码级扫描
- target_environment: fix/raw-20261211T164925Z-single-role-truth
- required_evidence: 9 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/role-single-source/raw-20261211T164925Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-role-single-source-guard.py
- expected_output: OK
- actual_output: 9 ok/0 failed
- actual_RED_output: 修复前无守卫测试，origin-URL 推导函数未标注 init-only，可能被运行时命令误用（多真源冲突风险）。
- evidence_file: docs/B2-docs/runtime/role-single-source/raw-20261211T164925Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix
## Unit
- acceptance_target: 源码级守卫
- testing_layer: unit
- target_environment: fix/raw-20261211T164925Z-single-role-truth
- required_evidence: 9 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-role-single-source-guard.py
## Integration
- acceptance_target: 角色回归
- testing_layer: integration
- target_environment: fix/raw-20261211T164925Z-single-role-truth
- required_evidence: 62 ok + init 2 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-platform-capability-roles.py / test-init-origin-platform-roles.py
## End-to-End
- acceptance_target: 运行时不误用 origin 推导
- testing_layer: end-to-end
- target_environment: fix/raw-20261211T164925Z-single-role-truth
- required_evidence: 守卫通过
- blocker_taxonomy: execution_pending_or_failed
1. 源码扫描
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实源码扫描 + 测试运行
