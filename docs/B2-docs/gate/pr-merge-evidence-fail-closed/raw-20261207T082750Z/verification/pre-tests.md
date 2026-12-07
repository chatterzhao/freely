# Pre-Tests: pr-merge 证据门禁 fail-closed
- issue_id: I-20261207T082750Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 证据陈旧时 pr-merge 不再吞掉失败
- acceptance_target: raw 期望 1/2
- testing_layer: integration
- target_environment: test-pre-merge-20261207T082750Z-pr-merge-evidence-fail-closed
- required_evidence: 三项断言通过
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 静态断言源码无 || true、有 aborting 分支、usage 更新
- artifact_ref: docs/B2-docs/gate/pr-merge-evidence-fail-closed/raw-20261207T082750Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-merge-evidence-fail-closed.py -v
- expected_output: OK
- expected_RED_output: AssertionError (|| true still present)
- actual_RED_output: RED confirmed (3 assertions failed before fix)
- actual_output: GREEN — 3 ok
- evidence_file: docs/B2-docs/gate/pr-merge-evidence-fail-closed/raw-20261207T082750Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前吞掉失败，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 既有 evidence followthrough 测试不回归
- acceptance_target: raw 期望 3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T082750Z-pr-merge-evidence-fail-closed
- required_evidence: 12 ok 0 failed
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 运行既有 test-merge-followthrough-evidence.py
- artifact_ref: docs/B2-docs/gate/pr-merge-evidence-fail-closed/raw-20261207T082750Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-merge-followthrough-evidence.py
- expected_output: SUMMARY: 12 ok, 0 failed
- expected_RED_output: 基线通过（不要求 RED）
- actual_RED_output: 基线通过
- actual_output: SUMMARY: 12 ok, 0 failed
- evidence_file: docs/B2-docs/gate/pr-merge-evidence-fail-closed/raw-20261207T082750Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线。

## Unit
1. AT-001: 源码静态断言。
- acceptance_target: fail-closed 语义
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 通过
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-001: 门禁中止分支存在。
- acceptance_target: merge 阻塞
- testing_layer: integration
- target_environment: test-pre-merge-20261207T082750Z-pr-merge-evidence-fail-closed
- required_evidence: 通过
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-002: 既有测试回归。
- acceptance_target: 既有能力不回归
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T082750Z-pr-merge-evidence-fail-closed
- required_evidence: 12 ok
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 静态断言与既有单测，不需真实网络。
