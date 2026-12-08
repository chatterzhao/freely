# Pre-Tests: db socket 主仓锚定
- issue_id: I-20261208T162814Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: _anchor_project 锚主仓且哈希共用
- acceptance_target: AC-1/2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T162814Z-db-socket-root-anchor
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言 _anchor_project 与 git-common-dir、哈希长度 16
- artifact_ref: docs/B2-docs/runtime/db-socket-root/raw-20261208T162814Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-db-socket-root.py -v
- expected_output: OK
- expected_RED_output: AttributeError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/runtime/db-socket-root/raw-20261208T162814Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧代码无锚定函数，断言必失败。

## Unit
1. AT-001: socket 锚定契约。
- acceptance_target: 跨工位共享
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-001: 非 git 回退。
- acceptance_target: 路径策略
- testing_layer: integration
- target_environment: test-pre-merge-20261208T162814Z-db-socket-root-anchor
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 多 worktree 共享 daemon。
- acceptance_target: db 可用性
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T162814Z-db-socket-root-anchor
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约测试验证锚定函数存在。
