# Pre-Tests: command manifest 覆盖率
- issue_id: I-20261210T133518Z-A
- owner_issue: docs/B2-docs/tooling/command-manifest/raw-20261210T133518Z/issues/I-20261210T133518Z-A.md

## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: coverage() 100% 且 missing 为空
- acceptance_target: 验收标准
- testing_layer: unit
- target_environment: fix-raw-20261210T133518Z-docs-command-manifest
- required_evidence: coverage() 100% + 测试 3/3 OK
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/command-manifest/raw-20261210T133518Z/verification/test-evidence/at-001.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: 直接调用 coverage() 与既有契约测试。
- expected_output: 112/112, missing=[]
- expected_RED_output: 104/112
- actual_output: 112/112, missing=[]
- evidence_file: docs/B2-docs/tooling/command-manifest/raw-20261210T133518Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass

## Unit
- acceptance_target: coverage 与契约测试
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 3/3 OK
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. python3 docs/system/workspace/scripts/tests/test-command-manifest.py → OK。

## Integration
- acceptance_target: 命令枚举与 manifest 目录一致
- testing_layer: integration
- target_environment: feature-local
- required_evidence: missing=[]
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. coverage() → manifest_count==total。

## End-to-End
- acceptance_target: test-pre-merge → develop merge chain
- testing_layer: end-to-end
- target_environment: test-pre-merge
- required_evidence: test-gate run rc=0
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. freely test-gate run → rc=0。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 worktree 3/3 OK；coverage 100%。
