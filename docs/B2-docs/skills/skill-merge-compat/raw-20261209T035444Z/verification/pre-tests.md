# Pre-Tests: availability-manager ACP 模型对齐
- issue_id: I-20261209T035444Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: SKILL.md 不再出现旧 CLI 切号话术
- acceptance_target: raw 验收「不再出现 IFLOW_apiKey/iflow -c/-r/codex fork/resume --last/tool: codex/iflow/kiro」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 断言 availability-manager SKILL.md 不含旧话术 token
- target_environment: test-pre-merge-20261209T035444Z-availability-acp-alignment
- required_evidence: 文档契约测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035444Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-availability-manager-acp-alignment.py
- expected_output: `[ok] no legacy CLI switch wording`，全部用例 PASS
- expected_RED_output: `[FAIL]` 命中旧话术
- actual_RED_output: `[FAIL]` 命中 `IFLOW_apiKey` / `ACP` 缺失（2 failures）
- actual_output: `Ran 2 tests ... OK`
- evidence_file: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035444Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线测试命中 SKILL.md 旧话术

### acceptance-2
- id: AT-002
- requirement: 与 tools.md ACP 真源语义一致
- acceptance_target: raw 验收「与 tools.md Runtime Availability Note 语义一致」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 断言 SKILL.md 含 AGENT_AI_TOOL / slot-first / AI_FALLBACK_TOOLS / ACP 等真源术语
- target_environment: fix/raw-20261209T035444Z-availability-acp-alignment
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035444Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-availability-manager-acp-alignment.py
- expected_output: `[ok] ACP truth vocabulary present`，全部用例 PASS
- expected_RED_output: 基线即失败（真源术语缺失）
- actual_RED_output: `[FAIL]` 基线缺少 ACP/AGENT_AI_TOOL/slot-first/AI_FALLBACK_TOOLS
- actual_output: `Ran 2 tests ... OK`
- evidence_file: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035444Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 基线缺少 ACP 真源术语

## Unit
- acceptance_target: 文档契约断言
- testing_layer: unit
- target_environment: fix/raw-20261209T035444Z-availability-acp-alignment
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-availability-manager-acp-alignment.py`，断言旧话术清除。

## Integration
- acceptance_target: SKILL.md 与 tools.md 术语一致
- testing_layer: integration
- target_environment: test-pre-merge-20261209T035444Z-availability-acp-alignment
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位运行同一测试确认一致。

## End-to-End
- acceptance_target: 文档改动沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T035444Z-availability-acp-alignment → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯文档改动，无运行时边界；以文档契约测试与门禁收据为证据
1. 以 test-gate run 的 EVIDENCE_SHA256 作替身证据。
