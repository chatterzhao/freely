# Pre-Tests: 清理废弃脚本
- issue_id: I-20261104T080040Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 仓库无版本化 .bak/.old 文件且 .githooks 无 .sh 副本
- acceptance_target: AC-1/2
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080040Z-cleanup-legacy-scripts
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: git ls-files 无 .bak/.old；.githooks/*.sh 为空
- artifact_ref: docs/B2-docs/tooling/stale-artifact-cleanup/raw-20261104T080040Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-stale-artifacts.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/tooling/stale-artifact-cleanup/raw-20261104T080040Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库有 .bak.py，断言必失败。

### acceptance-2
- id: AT-002
- requirement: freely check-stale-artifacts 可用
- acceptance_target: AC-3
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080040Z-cleanup-legacy-scripts
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: CLI rc=0 且输出 OK
- artifact_ref: docs/B2-docs/tooling/stale-artifact-cleanup/raw-20261104T080040Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-stale-artifacts.py -v
- expected_output: OK
- expected_RED_output: FileNotFoundError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/tooling/stale-artifact-cleanup/raw-20261104T080040Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 lint 命令，断言必失败。

## Unit
1. AT-001/002: 清理契约。
- acceptance_target: 文件存在性
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: CLI lint。
- acceptance_target: 防新增
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080040Z-cleanup-legacy-scripts
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 审计噪音下降。
- acceptance_target: 活代码可定位
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080040Z-cleanup-legacy-scripts
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 git ls-files 与 CLI 验证。
