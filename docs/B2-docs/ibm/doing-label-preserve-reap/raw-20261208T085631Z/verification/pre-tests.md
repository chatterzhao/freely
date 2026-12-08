# Pre-Tests: 假闭环门禁
- issue_id: I-20261208T085631Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: promote-finalize 前调用 _primary_child 验证 I-* 存在，缺失即拒绝
- acceptance_target: raw 期望 4
- testing_layer: unit
- target_environment: test-pre-merge-20261208T085631Z-doing-label-preserve-reap
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 静态断言 finalize 含 _assert_promoted_child_exists + _primary_child + 拒绝文案
- artifact_ref: docs/B2-docs/ibm/doing-label-preserve-reap/raw-20261208T085631Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-false-closure-gate.py -v
- expected_output: OK (3 tests)
- expected_RED_output: AssertionError (_primary_child not found)
- actual_RED_output: RED confirmed (assertions failed)
- actual_output: GREEN — 3 ok
- evidence_file: docs/B2-docs/ibm/doing-label-preserve-reap/raw-20261208T085631Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — finalize 无 I-* 校验，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 验证在写本地状态与平台关单之前
- acceptance_target: raw 期望 4
- testing_layer: integration
- target_environment: test-pre-merge-20261208T085631Z-doing-label-preserve-reap
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 静态断言 gate 调用位置早于 cmd_close
- artifact_ref: docs/B2-docs/ibm/doing-label-preserve-reap/raw-20261208T085631Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-false-closure-gate.py -v
- expected_output: OK
- expected_RED_output: AssertionError (verification after close)
- actual_RED_output: RED confirmed (assertions failed)
- actual_output: GREEN — 3 ok
- evidence_file: docs/B2-docs/ibm/doing-label-preserve-reap/raw-20261208T085631Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 原逻辑无校验，断言失败。

### acceptance-3
- id: AT-003
- requirement: 既有 doing-preserve 测试不回归（期望1已由他人完成）
- acceptance_target: raw 期望 1
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T085631Z-doing-label-preserve-reap
- required_evidence: 7 ok + bash -n
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 跑 test-gitee-update-preserve-doing.py + bash -n finalize
- artifact_ref: docs/B2-docs/ibm/doing-label-preserve-reap/raw-20261208T085631Z/verification/test-evidence/at-003.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-gitee-update-preserve-doing.py &&
  bash -n bin/issue-sync.d/cmd-promote-finalize.sh
- expected_output: 7 ok + syntax ok
- expected_RED_output: 基线通过（不要求 RED）
- actual_RED_output: 基线通过
- actual_output: GREEN — 7 ok + syntax ok
- evidence_file: docs/B2-docs/ibm/doing-label-preserve-reap/raw-20261208T085631Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线。

## Unit
1. AT-001/002: 静态契约。
- acceptance_target: gate 行为
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 校验时机。
- acceptance_target: 关单前判定
- testing_layer: integration
- target_environment: test-pre-merge-20261208T085631Z-doing-label-preserve-reap
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: doing-preserve 不回归。
- acceptance_target: 既有能力
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T085631Z-doing-label-preserve-reap
- required_evidence: 7 ok
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 静态契约 + 既有测试真实运行。
