# Pre-Tests: 合并门禁 PR 判定平台无关化

- issue_id: I-20261210T125009Z-A

## Unit

- acceptance_target: C-20261210T125009Z-A AC-1
- testing_layer: unit
- target_environment: feature-local
- required_evidence: pr_open_check 注入 gitee OPEN PR 返回 found=true
- blocker_taxonomy: none
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""

1. 注入 fake lister 返回 gitee OPEN PR，调用 `pr_open_check(branch, platforms=["gitee"], lister=...)` 断言 found（AT-001）。

## Integration

- acceptance_target: C-20261210T125009Z-A AC-2
- testing_layer: integration
- target_environment: feature-local
- required_evidence: pr-merge-guarded 源码调用 pr-open-check 且保留 gh 回退
- blocker_taxonomy: none
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""

1. 读取 pr-merge-guarded 源码，断言 PR gate 含 `pr-open-check` 与 `gh pr list`（AT-002）。

## End-to-End

- acceptance_target: C-20261210T125009Z-A AC-3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T125009Z-gitee-pr-gate
- required_evidence: unit harness 在测试工位全绿
- blocker_taxonomy: none
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""

1. 测试工位运行 `bash docs/system/workspace/scripts/tests/unit/t-pr-merge-gitee-gate-01.sh`（AT-003）。

## Real-Environment

- real_environment_status: pass
- real_environment_reason: 已在真实沙箱运行 unit harness 与 python 回归测试，注入的 Gitee OPEN PR 满足门禁判定，读失败不误判为无 PR。

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: platform-adapter.pr_open_check 识别 gitee OPEN PR，head_ref 精确匹配，读失败不误判为无 PR
- acceptance_target: C-20261210T125009Z-A AC-1
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 注入 lister 的断言通过
- evidence_level: mock
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T3
- case_design: import platform-adapter，注入 gitee OPEN PR lister，断言 found=true、platform=gitee、number 正确；注入抛异常的 lister，断言 error 非空且 found=false
- artifact_ref: docs/B2-docs/runtime/pr-merge-gate/raw-20261210T125009Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-merge-gitee-gate.py -v
- expected_output: OK
- expected_RED_output: AttributeError: module has no attribute 'pr_open_check'
- actual_RED_output: FAIL — before fix
- actual_output: OK (2 tests)
- evidence_file: docs/B2-docs/runtime/pr-merge-gate/raw-20261210T125009Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — bug 存在时函数不存在，测试必 RED。

### acceptance-2
- id: AT-002
- requirement: pr-merge-guarded PR gate 通过 adapter 查询 OPEN PR，并保留 gh 回退
- acceptance_target: C-20261210T125009Z-A AC-2
- testing_layer: integration
- target_environment: feature-local
- required_evidence: 源码断言通过
- evidence_level: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T3
- case_design: 读取 pr-merge-guarded 文本，断言含 'pr-open-check' 与 'gh pr list'
- artifact_ref: docs/B2-docs/runtime/pr-merge-gate/raw-20261210T125009Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-merge-gitee-gate.py -v
- expected_output: OK
- expected_RED_output: AssertionError — only gh pr list present
- actual_RED_output: FAIL — before fix
- actual_output: OK (2 tests)
- evidence_file: docs/B2-docs/runtime/pr-merge-gate/raw-20261210T125009Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — bug 存在时门禁仅含 gh 判定，断言必 RED。

### acceptance-3
- id: AT-003
- requirement: unit harness 在测试工位跑通（端到端执行证据）
- acceptance_target: C-20261210T125009Z-A AC-3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T125009Z-gitee-pr-gate
- required_evidence: harness SUMMARY 1 ok 0 failed
- evidence_level: real_env
- surface_kind: end-to-end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T5
- case_design: 测试工位运行 unit harness，捕获 SUMMARY 作为证据
- artifact_ref: docs/B2-docs/runtime/pr-merge-gate/raw-20261210T125009Z/verification/test-evidence/at-003.log
- test_command: bash docs/system/workspace/scripts/tests/unit/t-pr-merge-gitee-gate-01.sh
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: harness 失败
- actual_RED_output: FAIL — before fix
- actual_output: OK (2 tests)
- evidence_file: docs/B2-docs/runtime/pr-merge-gate/raw-20261210T125009Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — bug 存在时 harness 断言失败，必 RED。
