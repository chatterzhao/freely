# Pre-Tests: Stable local doing labels
- issue_id: I-20261211T163835Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: mark/unmark/get + 1h stale + scan 只读合并
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: test-doing-local-state.py（16 断言）+ CLI 端到端
- target_environment: fix/raw-20261211T163835Z-doing-local-state
- required_evidence: 16 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/doing-local-state/raw-20261211T163835Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-local-state.py
- expected_output: OK
- actual_output: 16 ok/0 failed
- actual_RED_output: 修复前无 doing_local_state 模块、无 CLI mark/unmark、scan 不合并本地标记；agent 手写字段下次 scan 丢失。
- evidence_file: docs/B2-docs/tooling/doing-local-state/raw-20261211T163835Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix
## Unit
- acceptance_target: doing 状态 + scan 只读合并
- testing_layer: unit
- target_environment: fix/raw-20261211T163835Z-doing-local-state
- required_evidence: 16 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-doing-local-state.py
## Integration
- acceptance_target: CLI mark/get/stale/unmark
- testing_layer: integration
- target_environment: fix/raw-20261211T163835Z-doing-local-state
- required_evidence: CLI 端到端
- blocker_taxonomy: execution_pending_or_failed
1. bin/freely-doing mark/get/stale/unmark
## End-to-End
- acceptance_target: scan 合并本地标签不被覆盖
- testing_layer: end-to-end
- target_environment: fix/raw-20261211T163835Z-doing-local-state
- required_evidence: 幂等只读合并
- blocker_taxonomy: execution_pending_or_failed
1. merge_into_scan 幂等测试
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 临时目录真实文件读写 + CLI 真实运行
