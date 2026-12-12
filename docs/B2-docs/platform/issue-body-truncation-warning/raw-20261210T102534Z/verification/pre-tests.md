# Pre-Tests: I-20261210T102534Z-A
- issue_id: I-20261210T102534Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 超 max_lines 时 stderr 告警且指出丢弃行数；rc 与截断行为不变
- acceptance_target: raw 期望：截断不再静默
- testing_layer: unit
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 构造 97 行正文调用 platform_body(max_lines=80)，断言 stderr 含 WARNING 与丢弃行数
- target_environment: fix/raw-20261210T102534Z-body-truncation-warning
- required_evidence: 三行 OK
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/issue-body-truncation-warning/raw-20261210T102534Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-issue-body-truncation-warning.py
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: FAIL warns on truncation
- actual_RED_output: FAIL warns on truncation
- evidence_file: docs/B2-docs/platform/issue-body-truncation-warning/raw-20261210T102534Z/verification/test-evidence/acceptance-1.log
- actual_output: SUMMARY: 3 ok, 0 failed
- red-green-status: green
- status: passed
- red_how: fix — 截断时 print WARNING 到 stderr，含丢弃行数。

## Unit
- acceptance_target: 告警行为断言
- testing_layer: unit
- target_environment: fix/raw-20261210T102534Z-body-truncation-warning
- required_evidence: AT-001 三行 OK
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-issue-body-truncation-warning.py 三行 OK。

## Integration
- acceptance_target: feedback/issue-sync 调用链
- testing_layer: integration
- target_environment: test-pre-merge-20261210T102534Z-body-truncation-warning
- required_evidence: test 工位重跑 AT-001 green
- blocker_taxonomy: execution_pending_or_failed
1. test 工位重跑 AT-001 green。

## End-to-End
- acceptance_target: 沿 fix → develop 晋级
- testing_layer: end_to_end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 含告警。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯本地 Python 单测，不依赖平台 token。
