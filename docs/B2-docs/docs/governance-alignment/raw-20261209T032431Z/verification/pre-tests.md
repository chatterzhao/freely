# Pre-Tests: CONSTITUTION §7 ACP 对齐
- issue_id: I-20261209T032431Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: CONSTITUTION §7 不再出现旧工具清单与 tool:model:mode
- acceptance_target: raw 验收「CONSTITUTION §7 与 tool-registry.toml / tools.md 不再词汇冲突」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 断言 CONSTITUTION §7 不含 `tool:model:mode`、`codex`/`kiro-cli`/`iflow` 固定清单
- target_environment: test-pre-merge-20261209T032431Z-constitution-acp-alignment
- required_evidence: 文档契约测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/docs/governance-alignment/raw-20261209T032431Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-constitution-acp-alignment.py
- expected_output: `[ok] CONSTITUTION §7 has no legacy AI spec wording`，全部用例 PASS
- expected_RED_output: `[FAIL]` 命中旧话术
- actual_RED_output: `[FAIL]` 命中 `tool:model:mode` 与旧工具清单（3 failures）
- actual_output: `Ran 4 tests ... OK`
- evidence_file: docs/B2-docs/docs/governance-alignment/raw-20261209T032431Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线文档契约测试命中旧话术

### acceptance-2
- id: AT-002
- requirement: 修改留有 B1 candidate 决策记录
- acceptance_target: raw 验收「留有 B1 candidate 决策记录」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 断言 candidates.md 含 promoted candidate 且 brainstorms.md 含 §0 设计意图审计
- target_environment: fix/raw-20261209T032431Z-constitution-acp-alignment
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/docs/governance-alignment/raw-20261209T032431Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-constitution-acp-alignment.py
- expected_output: `[ok] B1 decision record present`，全部用例 PASS
- expected_RED_output: 基线即通过（回归保护）
- actual_RED_output: B1 决策记录断言在基线通过
- actual_output: `Ran 4 tests ... OK`
- evidence_file: docs/B2-docs/docs/governance-alignment/raw-20261209T032431Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 回归保护，基线通过属预期

## Unit
- acceptance_target: 文档契约断言
- testing_layer: unit
- target_environment: fix/raw-20261209T032431Z-constitution-acp-alignment
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-constitution-acp-alignment.py`，断言旧话术清除。

## Integration
- acceptance_target: 宪法/LAWS/tools.md 术语一致
- testing_layer: integration
- target_environment: test-pre-merge-20261209T032431Z-constitution-acp-alignment
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位运行同一测试，确认跨文档一致。

## End-to-End
- acceptance_target: 文档改动沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T032431Z-constitution-acp-alignment → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯文档改动，无运行时边界；以文档契约测试与门禁收据为证据
1. 以 test-gate run 的 EVIDENCE_SHA256 作替身证据。
