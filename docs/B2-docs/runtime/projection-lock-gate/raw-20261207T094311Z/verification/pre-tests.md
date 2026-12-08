# Pre-Tests: projection 一致性与门禁
- issue_id: I-20261207T094311Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: record --sync 后副本与真源一致
- acceptance_target: raw 期望 1
- testing_layer: integration
- target_environment: test-pre-merge-20261207T094311Z-projection-lock-gate
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 临时 lock 含漂移 copy，sync_projections 后 verify 通过
- artifact_ref: docs/B2-docs/runtime/projection-lock-gate/raw-20261207T094311Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-projection-verify-gate.py -v
- expected_output: OK
- expected_RED_output: FAIL (sync_projections not found / returns 0)
- actual_RED_output: RED confirmed (sync missing / hooks no verify)
- actual_output: GREEN — 2 ok
- evidence_file: docs/B2-docs/runtime/projection-lock-gate/raw-20261207T094311Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前无 sync，断言必失败。

### acceptance-2
- id: AT-002
- requirement: pre-commit 与 pr-merge 均有阻塞 verify
- acceptance_target: raw 期望 2/3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T094311Z-projection-lock-gate
- required_evidence: 静态断言 ok + 本仓 verify 通过
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 断言两个门禁脚本含 projection_verify.py；跑真实 verify
- artifact_ref: docs/B2-docs/runtime/projection-lock-gate/raw-20261207T094311Z/verification/test-evidence/at-002.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-projection-verify-gate.py -v &&
  bin/freely projections verify
- expected_output: OK + projections ok
- expected_RED_output: AssertionError (hook 无 verify)
- actual_RED_output: RED confirmed (sync missing / hooks no verify)
- actual_output: GREEN — 2 ok
- evidence_file: docs/B2-docs/runtime/projection-lock-gate/raw-20261207T094311Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前门禁无 verify，断言必失败。

## Unit
1. AT-001: 同步函数契约。
- acceptance_target: sync
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-001: lock 漂移修复。
- acceptance_target: verify
- testing_layer: integration
- target_environment: test-pre-merge-20261207T094311Z-projection-lock-gate
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-002: 门禁接线 + 真实 verify。
- acceptance_target: 阻塞门禁
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T094311Z-projection-lock-gate
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本地 lock fixture 与真实 verify。
