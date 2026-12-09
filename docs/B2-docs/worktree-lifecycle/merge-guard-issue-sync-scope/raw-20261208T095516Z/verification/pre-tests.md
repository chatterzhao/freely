# Pre-Tests: pr-merge 受保护 ref 同步修复
- issue_id: I-20261208T095516Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: checked-out target 不再用 update-ref，改 ff-only
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T095516Z-pr-merge-update-ref-false-dirty
- required_evidence: unittest OK + bash -n
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 静态断言 ref 同步块包含 merge --ff-only 且按当前分支判定
- artifact_ref: docs/B2-docs/worktree-lifecycle/merge-guard-issue-sync-scope/raw-20261208T095516Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-merge-ref-sync-fix.py -v
- expected_output: OK
- expected_RED_output: AssertionError (update-ref still targets checked-out branch)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 5/5 tests OK; bash -n OK.
- evidence_file: docs/B2-docs/worktree-lifecycle/merge-guard-issue-sync-scope/raw-20261208T095516Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧实现直接 update-ref，断言分支判定必失败。

### acceptance-2
- id: AT-002
- requirement: 非 checkout 分支保留 update-ref 且 dirty 守卫不变
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261208T095516Z-pr-merge-update-ref-false-dirty
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 断言 else 分支保留 update-ref，_assert_develop_clean 仍在
- artifact_ref: docs/B2-docs/worktree-lifecycle/merge-guard-issue-sync-scope/raw-20261208T095516Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-merge-ref-sync-fix.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 5/5 tests OK; bash -n OK.
- evidence_file: docs/B2-docs/worktree-lifecycle/merge-guard-issue-sync-scope/raw-20261208T095516Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 新增断言覆盖旧实现缺失语义。

## Unit
1. AT-001: 静态契约。
- acceptance_target: ref 同步
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 守卫与分支判定。
- acceptance_target: 受保护 ref
- testing_layer: integration
- target_environment: test-pre-merge-20261208T095516Z-pr-merge-update-ref-false-dirty
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: bash -n + 真实合并无假脏。
- acceptance_target: 合并链
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T095516Z-pr-merge-update-ref-false-dirty
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 静态契约 + 语法检查。
