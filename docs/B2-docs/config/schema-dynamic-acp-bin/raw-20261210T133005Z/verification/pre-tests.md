# Pre-Tests: config schema dynamic ACP bin key
- issue_id: I-20261210T133005Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 动态 FREELY_ACP_<TOOL>_BIN 键被 schema 校验接受
- acceptance_target: raw 验收「config.toml 放 FREELY_ACP_HWCLOUD_BIN 时 config_schema.py 返回 ok」
- testing_layer: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 构造临时 config 含 FREELY_ACP_HWCLOUD_BIN=str，运行 config_schema.py，断言 rc=0 且无 unknown key；用真实脚本执行验证
- target_environment: test-pre-merge-20261210T133005Z-config-schema-dynamic-acp-bin
- required_evidence: T1 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/schema-dynamic-acp-bin/raw-20261210T133005Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-config-schema-dynamic-acp-bin.py
- expected_output: 6/6 passed
- expected_RED_output: T1 FAIL — unknown key 'FREELY_ACP_HWCLOUD_BIN'
- actual_RED_output: T1 FAIL（unknown key 'FREELY_ACP_HWCLOUD_BIN'），4/6 passed
- actual_output: 6/6 passed
- evidence_file: docs/B2-docs/config/schema-dynamic-acp-bin/raw-20261210T133005Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — 基线校验器静态白名单拒绝动态键；修复后按模式接受

### acceptance-2
- id: AT-002
- requirement: fail-closed 边界不变——未知键与类型错误仍被拒
- acceptance_target: raw 验收「非匹配未知键仍报 unknown key；内置与动态键类型错误仍检出」
- testing_layer: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 三个子用例：FREELY_ACP_HWCLOUD_FOO 未知键→FAIL；FREELY_ACP_CLAUDE_BIN=123→FAIL；FREELY_ACP_HWCLOUD_BIN=456→FAIL；真实脚本执行
- target_environment: test-pre-merge-20261210T133005Z-config-schema-dynamic-acp-bin
- required_evidence: T2/T3/T4 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/schema-dynamic-acp-bin/raw-20261210T133005Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-config-schema-dynamic-acp-bin.py
- expected_output: T2/T3/T4 PASS
- expected_RED_output: T2/T3 基线 PASS（回归保护），T4 基线 FAIL
- actual_RED_output: T2/T3 PASS，T4 FAIL（被当 unknown key）
- actual_output: T2/T3/T4 全部 PASS
- evidence_file: docs/B2-docs/config/schema-dynamic-acp-bin/raw-20261210T133005Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — T4 基线被 unknown-key 规则吞掉，修复后按类型错误正确检出

## Unit
- acceptance_target: 校验器未知键判定与模式匹配正确
- testing_layer: unit
- target_environment: fix/raw-20261210T133005Z-config-schema-dynamic-acp-bin
- required_evidence: T1-T4 全部 PASS
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-config-schema-dynamic-acp-bin.py`。

## Integration
- acceptance_target: doctor 在自定义 ACP 工具项目通过 schema 校验
- testing_layer: integration
- target_environment: test-pre-merge-20261210T133005Z-config-schema-dynamic-acp-bin
- required_evidence: test 工位重跑 6/6 PASS
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位运行同一脚本，确认 6/6 PASS。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级，develop 项目 doctor 无 config_schema: INVALID
- testing_layer: end_to_end
- target_environment: test-pre-merge → develop 合并链
- required_evidence: guarded merge 收据
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 校验器为确定性脚本，以真实运行 config_schema.py 的输入输出为证据
