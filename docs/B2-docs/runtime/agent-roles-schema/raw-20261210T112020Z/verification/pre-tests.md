# Pre-Tests: 注册 hwdevspace ACP adapter

- issue_id: I-20261210T112020Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: tool-registry.toml 含 hwdevspace tool，ACP 二进制为 opencode/args=["acp"]，launch kinds 含 fresh/resume/fork
- acceptance_target: C-20261210T112020Z-A AC-1
- testing_layer: unit
- target_environment: feature-local
- required_evidence: registry 解析测试 3 项通过
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T2
- case_design: 直接读取 tool-registry.toml，断言 [hwdevspace] 存在且 acp.binary=opencode、args=["acp"]、launch_kinds.acp 含 fresh/resume/fork
- artifact_ref: docs/B2-docs/runtime/agent-roles-schema/raw-20261210T112020Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-hwdevspace-acp-adapter.py -v
- expected_output: OK (3 tests)
- expected_RED_output: AssertionError / FileNotFoundError（测试文件或 registry 条目缺失）
- actual_RED_output: FAILED (failures=3) — registry 无 hwdevspace 条目，_capabilities={} ，manager 缺 resume
- actual_output: OK (3 tests) — harness-status 三角色 known=true/satisfied=true/missing=[]
- evidence_file: docs/B2-docs/runtime/agent-roles-schema/raw-20261210T112020Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: feature — 功能未实现时测试文件不存在/registry 无条目，测试必 RED；设计 unit 层先定位最小契约。

### acceptance-2
- id: AT-002
- requirement: harness_config 的 _tool/_capabilities/_health 正确解析 hwdevspace slot 与角色能力
- acceptance_target: C-20261210T112020Z-A AC-2/AC-3
- testing_layer: integration
- target_environment: test-pre-merge-20261210T112020Z-hwdevspace-acp
- required_evidence: 三个函数级断言通过，session_new/resume/tools/skills 均满足
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T2
- case_design: import harness_config，用真实 registry 调用 _tool("hwdevspace-account-default")、_capabilities、_health，断言 tool=hwdevspace、能力满足、binary ok
- artifact_ref: docs/B2-docs/runtime/agent-roles-schema/raw-20261210T112020Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-hwdevspace-acp-adapter.py -v
- expected_output: OK (3 tests)
- expected_RED_output: AssertionError（_tool 返回 hwdevspace 但 registry 无 entry → capabilities 空）
- actual_RED_output: FAILED (failures=3) — registry 无 hwdevspace 条目，_capabilities={} ，manager 缺 resume
- actual_output: OK (3 tests) — harness-status 三角色 known=true/satisfied=true/missing=[]
- evidence_file: docs/B2-docs/runtime/agent-roles-schema/raw-20261210T112020Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: feature — 改动前 harness_config 解析出 tool=hwdevspace 但 capabilities={}，断言能力满足必 RED。

### acceptance-3
- id: AT-003
- requirement: 端到端 harness-status 报告 manager/worker/reviewer 三角色 known=true/satisfied=true/missing=[]
- acceptance_target: C-20261210T112020Z-A AC-2
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T112020Z-hwdevspace-acp
- required_evidence: 真实运行 freely harness-status --json，解析三角色字段全部满足
- evidence_level: real_env
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T3
- case_design: 在 hwdevspace slot 配置下运行 harness-status --json，python 解析 JSON 断言三角色 known/satisfied/missing
- artifact_ref: docs/B2-docs/runtime/agent-roles-schema/raw-20261210T112020Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-hwdevspace-acp-adapter.py -v
- expected_output: OK (3 tests) — 内含端到端 harness-status 断言
- expected_RED_output: AssertionError（三角色 satisfied=false）
- actual_RED_output: FAILED (failures=3) — registry 无 hwdevspace 条目，_capabilities={} ，manager 缺 resume
- actual_output: OK (3 tests) — harness-status 三角色 known=true/satisfied=true/missing=[]
- evidence_file: docs/B2-docs/runtime/agent-roles-schema/raw-20261210T112020Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: feature — 改动前三角色 unknown adapter，端到端断言必 RED。

## Unit
- acceptance_target: registry 条目 + harness_config 三函数契约
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 3 项断言通过
- blocker_taxonomy: execution_pending_or_failed
1. test_hwdevspace_registered_with_opencode_acp — 断言 registry 条目与 ACP 绑定
2. test_harness_resolves_hwdevspace_slot — 断言 _tool/_capabilities/_health
3. test_role_requirements_satisfied — 断言三角色能力要求满足

## Integration
- acceptance_target: harness_config 用真实 registry 与 PATH 完成解析
- testing_layer: integration
- target_environment: test-pre-merge-20261210T112020Z-hwdevspace-acp
- required_evidence: 3 项通过
- blocker_taxonomy: execution_pending_or_failed
1. 在测试工位执行 test-hwdevspace-acp-adapter.py，确认 harness_config 真实读取 config.toml/registry 且 which opencode 成功

## End-to-End
- acceptance_target: harness-status 三角色 satisfied
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T112020Z-hwdevspace-acp → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 在测试工位运行测试文件，确认端到端断言通过
2. pr-create-guarded dry-run gate 通过；pr-merge-guarded dry-run 通过（合并后补 receipt）

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本机真实存在 hwdevspace slot 与 opencode，harness-status 端到端真实运行。
