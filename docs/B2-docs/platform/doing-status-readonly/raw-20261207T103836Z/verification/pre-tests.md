# Pre-Tests: doing 认领检查与写入解耦
- issue_id: I-20261207T103836Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: doing-status 只读，连续调用平台零变化
- acceptance_target: raw 期望 1 / 验收 1
- testing_layer: unit
- target_environment: test-pre-merge-20261207T103836Z-doing-status-readonly
- required_evidence: unittest ok + stub 写列表为空
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: stub handler，连调 doing-status 两次，断言 writes 空
- artifact_ref: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-status-readonly.py -v
- expected_output: OK
- expected_RED_output: AttributeError: doing_status
- actual_RED_output: RED confirmed (function/checkpoint missing)
- actual_output: GREEN — unittest ok
- evidence_file: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 函数不存在，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 本地归属读写 + 审计链
- acceptance_target: raw 期望 2 / 验收 2
- testing_layer: unit
- target_environment: test-pre-merge-20261207T103836Z-doing-status-readonly
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: write→read→handoff→abandon 回合 + 审计 jsonl
- artifact_ref: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-status-readonly.py -v
- expected_output: OK
- expected_RED_output: AttributeError: write_local_ownership
- actual_RED_output: RED confirmed (function/checkpoint missing)
- actual_output: GREEN — unittest ok
- evidence_file: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 函数不存在，断言必失败。

### acceptance-3
- id: AT-003
- requirement: handoff/abandon 语义 + 同机 session 归属
- acceptance_target: raw 期望 3 / 验收 3/4
- testing_layer: unit
- target_environment: test-pre-merge-20261207T103836Z-doing-status-readonly
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: handoff 改 session 且留 previous_session；abandon 清空；wt_claim_decision 区分 session
- artifact_ref: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-status-readonly.py -v
- expected_output: OK
- expected_RED_output: 基线失败（函数不存在）
- actual_RED_output: RED confirmed (function/checkpoint missing)
- actual_output: GREEN — unittest ok
- evidence_file: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 同上 RED。

### acceptance-4
- id: AT-004
- requirement: 所有检查点替换，CI 断言禁止检查语境调 claim-doing
- acceptance_target: raw 期望 4 / 验收 4
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T103836Z-doing-status-readonly
- required_evidence: 静态断言全过
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 断言 wt-create 用 wt-claim-decision、wt-close 清本地、runtime 暴露命令、claim 复用 status
- artifact_ref: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/verification/test-evidence/at-004.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-status-checkpoints.py -v
- expected_output: OK
- expected_RED_output: AssertionError (wt-create still uses claim-doing)
- actual_RED_output: RED confirmed (wt-create uses claim-doing)
- actual_output: GREEN — 4 ok
- evidence_file: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前检查点用 claim-doing，断言失败。

## Unit
1. AT-001..003: doing-status 核心单测。
- acceptance_target: 只读与归属
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-003/AT-004: 决策链与检查点。
- acceptance_target: 检查与写入解耦
- testing_layer: integration
- target_environment: test-pre-merge-20261207T103836Z-doing-status-readonly
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-004: CI 防回归断言。
- acceptance_target: 全检查点替换
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T103836Z-doing-status-readonly
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: stub 单测与静态断言，不需真实网络。
