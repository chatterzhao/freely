# Pre-Tests: merge 前 ff 本地 develop
- issue_id: I-20261208T050226Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: pr-create gate 前本地 develop ff 到 origin（ancestor 检查 + update-ref）
- acceptance_target: raw 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T050226Z-develop-ff-before-merge
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 静态断言 pr-create 含 fetch+ancestor+update-ref 且在 gate 之前
- artifact_ref: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-develop-ff-before-merge.py -v
- expected_output: OK
- expected_RED_output: AssertionError (sync not before gate)
- actual_RED_output: RED confirmed (contract assertions failed)
- actual_output: GREEN — 4 ok
- evidence_file: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前无同步，断言必失败。

### acceptance-2
- id: AT-002
- requirement: pr-merge fetch 后 ff 本地 develop
- acceptance_target: raw 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T050226Z-develop-ff-before-merge
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 静态断言 fetch 在 ff 之前、ancestor 在 update-ref 之前
- artifact_ref: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-develop-ff-before-merge.py -v
- expected_output: OK
- expected_RED_output: ValueError (merge --ff-only not found)
- actual_RED_output: RED confirmed (contract assertions failed)
- actual_output: GREEN — 4 ok
- evidence_file: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前无 ff，断言必失败。

### acceptance-3
- id: AT-003
- requirement: PR 关闭在 push 成功后；push 失败保持 PR 打开
- acceptance_target: raw 期望 2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T050226Z-develop-ff-before-merge
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 断言 close-pr 位置在 all remotes synced 之后
- artifact_ref: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-develop-ff-before-merge.py -v
- expected_output: OK
- expected_RED_output: AssertionError (PR closed before push)
- actual_RED_output: RED confirmed (contract assertions failed)
- actual_output: GREEN — 4 ok
- evidence_file: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前先关 PR，断言必失败。

### acceptance-4
- id: AT-004
- requirement: 脚本内 freely 子命令用绝对路径
- acceptance_target: raw 期望 3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T050226Z-develop-ff-before-merge
- required_evidence: unittest ok + bash -n + projections
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 断言无裸 freely develop-push attempt、有绝对路径调用
- artifact_ref: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/verification/test-evidence/at-004.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-develop-ff-before-merge.py -v &&
  bash -n docs/system/workspace/scripts/worktree/pr-create-guarded &&
  bash -n docs/system/workspace/scripts/worktree/pr-merge-guarded &&
  bin/freely projections verify
- expected_output: OK + projections ok
- expected_RED_output: AssertionError (bare freely)
- actual_RED_output: RED confirmed (contract assertions failed)
- actual_output: GREEN — 4 ok
- evidence_file: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前裸调用，断言必失败。

## Unit
1. AT-001..004: 静态契约断言。
- acceptance_target: 门禁脚本正确性
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002/AT-003: ff 与 PR 关闭顺序。
- acceptance_target: 并发合并正确性
- testing_layer: integration
- target_environment: test-pre-merge-20261208T050226Z-develop-ff-before-merge
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-004: 语法与投影。
- acceptance_target: 脚本可执行
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T050226Z-develop-ff-before-merge
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 静态契约断言 + bash -n + projections 验证。
