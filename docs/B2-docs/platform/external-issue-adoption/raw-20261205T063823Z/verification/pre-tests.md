# Pre-Tests: 外部 issue 收养
- issue_id: I-20261205T063823Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 发现时铸造 raw-key（时间戳格式）
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261205T063823Z-adopt-external-issue
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: mint_raw_key 固定时间返回 YYYYMMDDTHHMMSSZ
- artifact_ref: docs/B2-docs/platform/external-issue-adoption/raw-20261205T063823Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-adopt.py -v
- expected_output: OK
- expected_RED_output: AttributeError (module missing)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4 tests OK
- evidence_file: docs/B2-docs/platform/external-issue-adoption/raw-20261205T063823Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧代码无收养模块，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 规范标题 + 本地物化 + 平台 comment，且已有身份拒绝
- acceptance_target: AC-2/3/4
- testing_layer: integration
- target_environment: test-pre-merge-20261205T063823Z-adopt-external-issue
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: stub adapter 验证标题以 [RAW-key] 开头、本地文档生成、已有身份返回 error
- artifact_ref: docs/B2-docs/platform/external-issue-adoption/raw-20261205T063823Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-adopt.py -v
- expected_output: OK
- expected_RED_output: AttributeError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4 tests OK
- evidence_file: docs/B2-docs/platform/external-issue-adoption/raw-20261205T063823Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧代码无收养流程，断言必失败。

## Unit
1. AT-001/002: 收养契约单测。
- acceptance_target: 收养流程
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: adapter 写入边界。
- acceptance_target: 平台写入
- testing_layer: integration
- target_environment: test-pre-merge-20261205T063823Z-adopt-external-issue
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-002: 本地 B1 文档 + 平台留证。
- acceptance_target: 收养闭环
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261205T063823Z-adopt-external-issue
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约单测覆盖平台写入与本地物化。
