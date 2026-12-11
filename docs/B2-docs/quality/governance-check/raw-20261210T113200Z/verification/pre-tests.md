# Pre-Tests: governance-check rg fallback
- issue_id: I-20261210T113200Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: governance-check 含带标记的 rg compat shim，rg 不在 PATH 时存在性检查不再误报
- acceptance_target: raw 期望「缺凭证/工具时给明确错误或 grep 兜底，不再误报字段缺失」
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 静态断言标记与 `command -v rg` 守卫；提取真实 shim 块，在无 rg 的 PATH 下 source，对含/不含 `promoted_issue_path:` 的 fixture 执行 `rg -n --fixed-strings`，断言命中/未命中
- target_environment: test-pre-merge-20261210T113200Z-governance-check-rg-fallback
- required_evidence: 测试脚本全部用例 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/quality/governance-check/raw-20261210T113200Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-governance-check-rg-fallback.py
- expected_output: `SUMMARY: N ok, 0 failed`（N≥8）
- expected_RED_output: `[FAIL] S1 BEGIN marker present` 等，SUMMARY: 1 ok, 4 failed
- actual_RED_output: `[FAIL] S1/S2/S3/S4`，SUMMARY: 1 ok, 4 failed
- actual_output: `SUMMARY: 8 ok, 0 failed`（S1-S5/E1-E3 全部 PASS）
- evidence_file: docs/B2-docs/quality/governance-check/raw-20261210T113200Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线无 shim 标记，静态检查直接 FAIL

### acceptance-2
- id: AT-002
- requirement: 16 处检查字段/fail 语义不变，shim 仅在 rg 缺失时生效
- acceptance_target: raw「不改变检查语义」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 断言脚本中 `rg -n` 调用点 ≥14；断言 shim 用 `if ! command -v rg` 守卫；正则 `-n` 检查经 grep -E 通过
- target_environment: test-pre-merge-20261210T113200Z-governance-check-rg-fallback
- required_evidence: 回归用例 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/quality/governance-check/raw-20261210T113200Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-governance-check-rg-fallback.py
- expected_output: S5/E1-E3 PASS，SUMMARY: N ok, 0 failed
- expected_RED_output: S5 基线即 PASS（回归保护）
- actual_RED_output: S5 基线 PASS（回归保护），SUMMARY: 1 ok, 4 failed
- actual_output: `SUMMARY: 8 ok, 0 failed`（S1-S5/E1-E3 全部 PASS）
- evidence_file: docs/B2-docs/quality/governance-check/raw-20261210T113200Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — S5 为回归保护基线通过；S1-S4 基线 FAIL

## Unit
- acceptance_target: shim 标记与守卫存在
- testing_layer: unit
- target_environment: fix/raw-20261210T113200Z-governance-check-rg-fallback
- required_evidence: S1-S4 PASS
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-governance-check-rg-fallback.py`。

## Integration
- acceptance_target: 无 rg 环境下字段存在性检查正确
- testing_layer: integration
- target_environment: test-pre-merge-20261210T113200Z-governance-check-rg-fallback
- required_evidence: E1-E3 PASS
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位运行同一脚本。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T113200Z-governance-check-rg-fallback → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. guarded PR/merge 收据证明无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本机确实无 rg，真实执行治理检查与测试脚本即为真实环境验证
