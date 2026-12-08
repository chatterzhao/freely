# Pre-Tests: 声明 Python 运行时依赖
- issue_id: I-20261208T152209Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: requirements.txt 声明两个依赖
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T152209Z-python-deps-declaration
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言 declared 含 a2a-sdk[http-server] 与 PyYAML
- artifact_ref: docs/B2-docs/runtime/python-deps/raw-20261208T152209Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-python-deps.py -v
- expected_output: OK
- expected_RED_output: FileNotFoundError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/runtime/python-deps/raw-20261208T152209Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 requirements.txt，断言必失败。

### acceptance-2
- id: AT-002
- requirement: check-python-deps 输出 declared/missing
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261208T152209Z-python-deps-declaration
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 模块映射 a2a-sdk→a2a，check 返回 2 个 declared
- artifact_ref: docs/B2-docs/runtime/python-deps/raw-20261208T152209Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-python-deps.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/runtime/python-deps/raw-20261208T152209Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 checker，断言必失败。

## Unit
1. AT-001/002: 依赖声明契约。
- acceptance_target: 依赖真源
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 缺失检测。
- acceptance_target: 明确诊断
- testing_layer: integration
- target_environment: test-pre-merge-20261208T152209Z-python-deps-declaration
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-002: 干净机器可按清单安装。
- acceptance_target: init 可用性
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T152209Z-python-deps-declaration
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约测试验证声明与检测。
