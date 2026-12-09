# Pre-Tests: 生成 AGENTS 合并链与 LAWS 对齐
- issue_id: I-20261104T080152Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: runtime 内联生成模板合并链为 guarded 链，且不出现 `test-pre-merge-* → develop` 错链
- acceptance_target: raw AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080152Z-agents-md-merge-chain
- required_evidence: 测试脚本 inline 检查通过
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T2
- case_design: 提取 ensure_project_agents_md 函数体文本，断言无 test-pre-merge→develop 且含 guarded 链
- artifact_ref: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-agents-md-merge-chain.py --check inline -v
- expected_output: SUMMARY: all checks passed
- expected_RED_output: FAIL: inline merge-chain contains 'test-pre-merge-* → develop'
- actual_RED_output: "[inline] FAIL — wrong merge source claim: 'test-pre-merge-* → develop'；missing guarded token(s)"
- actual_output: "SUMMARY: all checks passed (2 ok)"
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 未修 runtime 时内联模板含错链，断言必失败（见 actual_RED_output）。

### acceptance-2
- id: AT-002
- requirement: AGENTS.md.example 合并链正确，且模板引用的 skill 名均存在于 skills/
- acceptance_target: raw AC-2/AC-3
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080152Z-agents-md-merge-chain
- required_evidence: 测试脚本 example+skills 检查通过
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T2
- case_design: 读取 AGENTS.md.example 断言无错链含 guarded 链；抽取内联模板 skill 名核对目录存在
- artifact_ref: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-agents-md-merge-chain.py --check example --check skills -v
- expected_output: SUMMARY: all checks passed
- expected_RED_output: 基线通过（example 已正确、8 个 skill 均存在）
- actual_RED_output: 基线通过（example 正确、8 skill 均存在）
- actual_output: "SUMMARY: all checks passed (3 ok)"
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 基线项，RED 阶段即通过；作为回归守卫持续验证。

### acceptance-3
- id: AT-003
- requirement: 端到端生成守卫：全量检查通过，且回归测试已接入 bin/test-all
- acceptance_target: raw AC-4 (端到端)
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080152Z-agents-md-merge-chain
- required_evidence: 全量检查 SUMMARY all checks passed 且 bin/test-all 含登记
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T3
- case_design: 运行全量检查（inline+example+skills+testall），验证生成引导文本与 CI 接线整体正确
- artifact_ref: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-agents-md-merge-chain.py -v
- expected_output: SUMMARY: all checks passed
- expected_RED_output: FAIL: inline 错链 + testall not wired
- actual_RED_output: "SUMMARY: 2 failed, 4 ok（inline 错链 + testall 0 entry）"
- actual_output: "SUMMARY: all checks passed (6 ok)"
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 未修时 inline 错链且 testall 未登记，断言必失败。

### acceptance-4
- id: AT-004
- requirement: 既有引导一致性测试不回归（guidance-text-single-source / example-runtime-parity）
- acceptance_target: raw AC-3 回归
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080152Z-agents-md-merge-chain
- required_evidence: 两个既有测试均通过
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T4
- case_design: FREELY_AT_NESTED=1 运行既有离线一致性测试，确认未引入回归
- artifact_ref: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/verification/test-evidence/at-004.log
- test_command: FREELY_AT_NESTED=1 python3 docs/system/workspace/scripts/tests/test-guidance-text-single-source.py && FREELY_AT_NESTED=1 python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py --check agents
- expected_output: SUMMARY: 0 failed
- expected_RED_output: 基线通过
- actual_RED_output: 基线通过
- actual_output: "guidance SUMMARY: 18 ok, 0 failed, 4 skipped；example SUMMARY: 1 ok, 0 failed"
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 回归基线，RED 阶段即通过。

## Unit
1. AT-001: 内联合并链断言。
- acceptance_target: 内联模板合并链
- testing_layer: unit
- target_environment: feature-local
- required_evidence: SUMMARY all checks passed
- blocker_taxonomy: execution_pending_or_failed

## Integration
1. AT-002: example + skill 名存在。
- acceptance_target: example 与 skill 集合
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080152Z-agents-md-merge-chain
- required_evidence: SUMMARY all checks passed
- blocker_taxonomy: execution_pending_or_failed

## End-to-End
1. AT-003: 全量生成守卫 + testall 接线。
- acceptance_target: 生成引导文本与 CI 接线整体
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080152Z-agents-md-merge-chain
- required_evidence: SUMMARY all checks passed
- blocker_taxonomy: execution_pending_or_failed

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯静态一致性测试，读取仓库内模板真源与 skills 目录，无需真实网络/daemon。
