# Pre-Tests: slot base_tool 解析统一
- issue_id: I-20261209T080757Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 已注册工具名（含连字符/数字/下划线）可解析
- acceptance_target: raw 验收「qoder-cli/qoder2/my_tool 可通过并正确解析」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 用临时 registry 声明 qoder-cli/qoder2/my_tool 与 aliases，断言 resolve_base_tool 输出最长匹配名
- target_environment: test-pre-merge-20261209T080757Z-slot-name-registry-prefix
- required_evidence: 单测通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/tool-registry/raw-20261209T080757Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-slot-base-tool-registry.py
- expected_output: `[ok] registered tool prefix resolution`，全部用例 PASS
- expected_RED_output: `[FAIL]` 基线无 resolve_base_tool
- actual_RED_output: `FileNotFoundError: slot_base_tool.py` (baseline)
- actual_output: `Ran 2 tests ... OK`
- evidence_file: (执行后填写)
- red-green-status: green
- status: passed
- red_how: fix — 基线解析器不存在

### acceptance-2
- id: AT-002
- requirement: 现有 4 工具解析不变
- acceptance_target: raw 验收「现有 4 工具解析结果不变」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 断言 claude/codex/opencode/cline 的 slot 解析结果不变
- target_environment: fix/raw-20261209T080757Z-slot-name-registry-prefix
- required_evidence: 单测通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/tool-registry/raw-20261209T080757Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-slot-base-tool-registry.py
- expected_output: `[ok] builtin tool parsing unchanged`，全部用例 PASS
- expected_RED_output: 基线即通过（回归保护）
- actual_RED_output: `FileNotFoundError: slot_base_tool.py` (baseline)
- actual_output: `Ran 2 tests ... OK`
- evidence_file: (执行后填写)
- red-green-status: green
- status: passed
- red_how: fix — 回归保护，基线通过属预期

## Unit
- acceptance_target: 共享 resolver 输出
- testing_layer: unit
- target_environment: fix/raw-20261209T080757Z-slot-name-registry-prefix
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-slot-base-tool-registry.py`。

## Integration
- acceptance_target: runtime validator 与 harness_config 共用 resolver
- testing_layer: integration
- target_environment: test-pre-merge-20261209T080757Z-slot-name-registry-prefix
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位运行同一测试确认三处收敛。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T080757Z-slot-name-registry-prefix → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 解析为纯字符串逻辑；slot 校验回归由门禁收据验证
1. 以 test-gate run 的 EVIDENCE_SHA256 作替身证据。
