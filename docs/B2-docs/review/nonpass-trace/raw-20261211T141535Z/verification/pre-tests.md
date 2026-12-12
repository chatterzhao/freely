# Pre-Tests: Non-pass review verdict trace
- issue_id: I-20261211T141535Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: 非 pass verdict 写机器可读文档（含 verdict/rounds/base_sha）
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: test-review-nonpass-trace.py 静态断言 helper 与两分支调用
- target_environment: fix/raw-20261211T141535Z-review-verdict-trace
- required_evidence: 5 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/review/nonpass-trace/raw-20261211T141535Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-review-nonpass-trace.py
- expected_output: `OK`
- actual_output: 5 ok/0 failed
- evidence_file: docs/B2-docs/review/nonpass-trace/raw-20261211T141535Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix — 旧实现非 pass 分支无文档写入，测试断言失败
### acceptance-2
- id: AT-002
- requirement: 既有 manual review round budget 回归不破
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: test-manual-review-round-budget.py
- target_environment: fix/raw-20261211T141535Z-review-verdict-trace
- required_evidence: 2 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/review/nonpass-trace/raw-20261211T141535Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-manual-review-round-budget.py
- expected_output: PASS
- actual_output: 2 PASS
- evidence_file: docs/B2-docs/review/nonpass-trace/raw-20261211T141535Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: fix
## Unit
- acceptance_target: helper 与分支调用静态断言
- testing_layer: unit
- target_environment: fix/raw-20261211T141535Z-review-verdict-trace
- required_evidence: 5 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-review-nonpass-trace.py
## Integration
- acceptance_target: round budget 回归
- testing_layer: integration
- target_environment: fix/raw-20261211T141535Z-review-verdict-trace
- required_evidence: 2 PASS
- blocker_taxonomy: execution_pending_or_failed
1. test-manual-review-round-budget.py
## End-to-End
- acceptance_target: 非 pass verdict 文档可被合并门禁区分
- testing_layer: end-to-end
- target_environment: review flow
- required_evidence: verdict 字段非 pass
- blocker_taxonomy: execution_pending_or_failed
1. review-verdict.sh 只字面 pass 放行
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 静态契约 + 回归测试真实运行，非模拟
