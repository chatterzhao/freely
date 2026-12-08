# Pre-Tests: 命令用法统一
- issue_id: I-20261104T080243Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 6 处已知矛盾清零
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080243Z-command-usage-unify
- required_evidence: unittest OK + checker stale=0
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: usage_check.check() stale_count=0
- artifact_ref: docs/B2-docs/tooling/command-usage/raw-20261104T080243Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-command-usage.py -v
- expected_output: OK
- expected_RED_output: AssertionError (6 stale)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/tooling/command-usage/raw-20261104T080243Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧文档有 6 处 stale，断言必失败。

### acceptance-2
- id: AT-002
- requirement: freely docs check-usage 可用且能检测 stale
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080243Z-command-usage-unify
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: CLI 输出 stale=0；checker 能命中人为 stale 行
- artifact_ref: docs/B2-docs/tooling/command-usage/raw-20261104T080243Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-command-usage.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/tooling/command-usage/raw-20261104T080243Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 checker，断言必失败。

## Unit
1. AT-001/002: 用法一致性契约。
- acceptance_target: 文档与签名一致
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: CLI 检查。
- acceptance_target: 7 面扫描
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080243Z-command-usage-unify
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: agent 按文档执行不再失败。
- acceptance_target: 首跳成本
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080243Z-command-usage-unify
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实扫描 5 个面，stale=0。
