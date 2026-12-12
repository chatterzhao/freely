# Pre-Tests: review helper order
- issue_id: I-20261212T055405Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: helper 定义在所有调用点之前；动态调用不报 command not found 且写文档
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: test-review-nonpass-helper-order.py（静态行序 + 动态 source 调用）
- target_environment: fix/raw-20261212T055405Z-review-helper-order
- required_evidence: 7 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/review/helper-order/raw-20261212T055405Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-review-nonpass-helper-order.py
- expected_output: OK
- actual_output: 7 ok/0 failed
- actual_RED_output: 修复前调用在 846/878、定义在 887，ACP 回退路径执行时 helper 未定义 → `line 846: _write_nonpass_review_doc: command not found`。
- evidence_file: docs/B2-docs/review/helper-order/raw-20261212T055405Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix
## Unit
- acceptance_target: 函数行序 + 动态调用
- testing_layer: unit
- target_environment: fix/raw-20261212T055405Z-review-helper-order
- required_evidence: 7 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-review-nonpass-helper-order.py
## Integration
- acceptance_target: manual review round budget 回归
- testing_layer: integration
- target_environment: fix/raw-20261212T055405Z-review-helper-order
- required_evidence: PASS
- blocker_taxonomy: execution_pending_or_failed
1. test-manual-review-round-budget.py
## End-to-End
- acceptance_target: pr-review 回退路径不崩溃
- testing_layer: end-to-end
- target_environment: fix/raw-20261212T055405Z-review-helper-order
- required_evidence: 无 command not found
- blocker_taxonomy: execution_pending_or_failed
1. pr-review-guarded ACP fallback path
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 bash source + git 临时仓库调用验证
