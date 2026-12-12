# Pre-Tests: doing TOCTOU mitigation
- issue_id: I-20261211T163827Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: 本地 doing 缓存（mark/get/stale + scan 只读合并）可缩小抢占窗口
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: test-doing-local-state.py 16 断言
- target_environment: fix/raw-20261211T163827Z-doing-toctou-cas
- required_evidence: 16 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/doing-toctou/raw-20261211T163827Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-local-state.py
- expected_output: OK
- actual_output: 16 ok/0 failed
- actual_RED_output: 修复前无稳定本地 doing 缓存，agent 只能手写字段（下次 scan 丢失），check→claim 抢占无法缓解。
- evidence_file: docs/B2-docs/tooling/doing-toctou/raw-20261211T163827Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix
## Unit
- acceptance_target: 本地 doing 缓存
- testing_layer: unit
- target_environment: fix/raw-20261211T163827Z-doing-toctou-cas
- required_evidence: 16 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-doing-local-state.py
## Integration
- acceptance_target: CLI + scan 合并
- testing_layer: integration
- target_environment: fix/raw-20261211T163827Z-doing-toctou-cas
- required_evidence: CLI 端到端
- blocker_taxonomy: execution_pending_or_failed
1. freely doing mark/get/stale/unmark
## End-to-End
- acceptance_target: marked_at 1h 抢单判断
- testing_layer: end-to-end
- target_environment: fix/raw-20261211T163827Z-doing-toctou-cas
- required_evidence: stale 判断
- blocker_taxonomy: execution_pending_or_failed
1. is_stale 2h-old case
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实文件读写 + CLI 运行
