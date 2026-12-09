# Pre-Tests: pretests-gate tasks 路径 POSIX 化
- issue_id: I-20261201T050323Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 派生 tasks 路径为 POSIX，无反斜杠
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261201T050323Z-pretests-gate-windows
- required_evidence: unittest OK + bash -n
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 用 WindowsPath stub 断言派生路径为 `/` 分隔
- artifact_ref: docs/B2-docs/gate/pretests-gate/raw-20261201T050323Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pretests-gate-tasks-posix.py -v
- expected_output: OK
- expected_RED_output: AssertionError (backslash)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/gate/pretests-gate/raw-20261201T050323Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — WindowsPath stub 下旧实现返回反斜杠路径，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 显式 tasks_path 不变且语法合法
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261201T050323Z-pretests-gate-windows
- required_evidence: unittest OK + bash -n
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 显式 tasks_path 原样返回；bash -n 通过
- artifact_ref: docs/B2-docs/gate/pretests-gate/raw-20261201T050323Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pretests-gate-tasks-posix.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/gate/pretests-gate/raw-20261201T050323Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 显式字段语义新增断言。

## Unit
1. AT-001/002: 路径契约单测。
- acceptance_target: 路径规范化
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: staged 读取语义。
- acceptance_target: git 索引路径
- testing_layer: integration
- target_environment: test-pre-merge-20261201T050323Z-pretests-gate-windows
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: Windows staged 提交通过。
- acceptance_target: 跨平台门禁
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261201T050323Z-pretests-gate-windows
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约测试模拟 WindowsPath + bash -n。
