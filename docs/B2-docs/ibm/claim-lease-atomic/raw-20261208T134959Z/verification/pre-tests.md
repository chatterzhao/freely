# Pre-Tests: claim 租约 TTL + 过期接管
- issue_id: I-20261208T134959Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: claim 记录含 harness/heartbeat_at/lease_expires_at
- acceptance_target: raw 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T134959Z-claim-lease-atomic
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 临时目录调 write_local_ownership，断言租约字段存在且 expires > heartbeat
- artifact_ref: docs/B2-docs/ibm/claim-lease-atomic/raw-20261208T134959Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-claim-lease-ttl.py -v
- expected_output: OK (4 tests)
- expected_RED_output: AssertionError (harness not found)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4 ok
- evidence_file: docs/B2-docs/ibm/claim-lease-atomic/raw-20261208T134959Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 原记录无租约字段，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 过期 foreign claim 可接管并留审计，未过期仍拒绝
- acceptance_target: raw 期望 2
- testing_layer: integration
- target_environment: test-pre-merge-20261208T134959Z-claim-lease-atomic
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: mock doing_status/claim_doing，构造 -120 分钟 heartbeat 与当前 heartbeat 两态
- artifact_ref: docs/B2-docs/ibm/claim-lease-atomic/raw-20261208T134959Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-claim-lease-ttl.py -v
- expected_output: OK
- expected_RED_output: AssertionError (fresh claim blocked / stale not takeover)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4 ok
- evidence_file: docs/B2-docs/ibm/claim-lease-atomic/raw-20261208T134959Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 原决策无 TTL 分支，断言必失败。

### acceptance-3
- id: AT-003
- requirement: 既有 doing/claim 测试不回归
- acceptance_target: raw 期望 3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T134959Z-claim-lease-atomic
- required_evidence: 7 ok + 4 ok
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 跑 gitee-update-preserve-doing / doing-label-consistency / doing-status-checkpoints / doing-status-readonly
- artifact_ref: docs/B2-docs/ibm/claim-lease-atomic/raw-20261208T134959Z/verification/test-evidence/at-003.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-gitee-update-preserve-doing.py &&
  python3 docs/system/workspace/scripts/tests/test-doing-label-consistency.py &&
  python3 docs/system/workspace/scripts/tests/test-doing-status-checkpoints.py &&
  python3 docs/system/workspace/scripts/tests/test-doing-status-readonly.py
- expected_output: ALL OK
- expected_RED_output: 基线通过（不要求 RED）
- actual_RED_output: 基线通过
- actual_output: GREEN — baseline ok
- evidence_file: docs/B2-docs/ibm/claim-lease-atomic/raw-20261208T134959Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线。

## Unit
1. AT-001: 租约字段。
- acceptance_target: claim 记录
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 过期接管决策。
- acceptance_target: wt-create 决策链
- testing_layer: integration
- target_environment: test-pre-merge-20261208T134959Z-claim-lease-atomic
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: doing 能力不回归。
- acceptance_target: 既有能力
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T134959Z-claim-lease-atomic
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 临时 git 目录上的真实 claim 文件读写 + 既有 doing 测试真实运行。
