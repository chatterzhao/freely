# Pre-Tests: --project 参与 ACP overlay 解析

- issue_id: I-20261210T120250Z-A

## Unit

- acceptance_target: C-20261210T120250Z-A AC-1
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 不同 cwd 下 `_find_project_root(project=...)` 返回显式 project
- blocker_taxonomy: none
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""

1. 构造临时 project，从不同 cwd 调用 `_find_project_root(REGISTRY, project=tmp)` 并断言返回 tmp（AT-001）。

## Integration

- acceptance_target: C-20261210T120250Z-A AC-1
- testing_layer: integration
- target_environment: feature-local
- required_evidence: `_resolve_registry(REGISTRY, project=tmp)` 合并项目级 overlay tool
- blocker_taxonomy: none
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""

1. 临时 project 写入 `.freely/acp-tool-config.toml` 声明 `[testoverlay]`，调用 `_resolve_registry` 并断言 tool 存在（AT-002）。

## End-to-End

- acceptance_target: C-20261210T120250Z-A AC-2
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T120250Z-harness-status-project-overlay
- required_evidence: CLI JSON 三角色 known/satisfied=true、missing=[]
- blocker_taxonomy: none
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""

1. 从 /tmp 运行 `harness_status.py --project <tmp> --json`，解析 JSON 断言三角色满足（AT-003）。

## Real-Environment

- real_environment_status: pass
- real_environment_reason: 已在真实沙箱从 /tmp 对主仓执行 `harness-status --project <root> --json`，hwdevspace overlay 生效、manager/worker/reviewer 三角色 known=true/satisfied=true。

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `_find_project_root` 接受显式 project，在不同 cwd 下返回该 project
- acceptance_target: C-20261210T120250Z-A AC-1
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 不同 cwd 下断言通过
- evidence_level: mock
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T3
- case_design: 构造临时 project 目录，从不同 cwd 调用 `_find_project_root(REGISTRY, project=tmp)`，断言返回 tmp
- artifact_ref: docs/B2-docs/runtime/harness-project-overlay/raw-20261210T120250Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-harness-project-overlay.py -v
- expected_output: OK
- expected_RED_output: TypeError: unexpected keyword argument 'project'
- actual_RED_output: FAILED (failures=1, errors=2) — before fix
- actual_output: OK (3 tests)
- evidence_file: docs/B2-docs/runtime/harness-project-overlay/raw-20261210T120250Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — bug 存在时显式 project 参数不被接受，测试必 RED。

### acceptance-2
- id: AT-002
- requirement: `_resolve_registry(registry, project=...)` 合并项目级 overlay tool
- acceptance_target: C-20261210T120250Z-A AC-1
- testing_layer: integration
- target_environment: feature-local
- required_evidence: project overlay tool 出现在 resolved registry
- evidence_level: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T3
- case_design: 临时 project 写入 `.freely/acp-tool-config.toml` 声明 `[testoverlay]`，调用 `_resolve_registry(REGISTRY, project=tmp)`，断言 testoverlay 存在且 acp.binary=hwcloud
- artifact_ref: docs/B2-docs/runtime/harness-project-overlay/raw-20261210T120250Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-harness-project-overlay.py -v
- expected_output: OK
- expected_RED_output: TypeError: unexpected keyword argument 'project'
- actual_RED_output: FAILED — TypeError before fix
- actual_output: OK (3 tests)
- evidence_file: docs/B2-docs/runtime/harness-project-overlay/raw-20261210T120250Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 未传 project 时 overlay 路径错误，断言 tool 存在必 RED。

### acceptance-3
- id: AT-003
- requirement: 端到端 `harness-status --project <tmp> --json` 从项目外 cwd 调用三角色 known/satisfied=true
- acceptance_target: C-20261210T120250Z-A AC-2
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T120250Z-harness-status-project-overlay
- required_evidence: CLI JSON 三角色字段满足
- evidence_level: real_env
- surface_kind: end-to-end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T5
- case_design: subprocess 从 /tmp 运行 harness_status.py --project <tmp>，解析 JSON 断言 manager/worker/reviewer known=true、satisfied=true、missing=[]
- artifact_ref: docs/B2-docs/runtime/harness-project-overlay/raw-20261210T120250Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-harness-project-overlay.py -v
- expected_output: OK
- expected_RED_output: 三角色 known=false、warnings 含 unknown adapter
- actual_RED_output: FAILED — unknown adapter before fix
- actual_output: OK (3 tests)
- evidence_file: docs/B2-docs/runtime/harness-project-overlay/raw-20261210T120250Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 从项目外调用时 project overlay 未加载，角色校验必 RED。
