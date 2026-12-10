# Pre-Tests: raw-issue-pull help parity
- issue_id: I-20261210T112350Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 顶层 help 与实现 usage 参数集一致（无幽灵 --project）
- acceptance_target: raw 验收「两处帮助一致：要么移除顶层 help 的 --project，要么实现它」
- testing_layer: end-to-end
- surface_kind: end-to-end
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 真实执行 freely --help 与 freely raw-issue-pull --help，比较 raw-issue-pull 声明的参数集；顶层不得含 --project，须含 --platform；实现侧不得含 --project
- target_environment: test-pre-merge-20261210T112350Z-raw-issue-pull-help-project
- required_evidence: 测试脚本全部用例 PASS，含 E2E 执行证据
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/cli-help-contract/raw-20261210T112350Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-issue-pull-help-parity.py
- expected_output: `SUMMARY: N ok, 0 failed`（N≥10）
- expected_RED_output: `[FAIL] E2 top-level help has NO phantom --project` 且 `[FAIL] E3 top-level help declares --platform`，SUMMARY 出现 failed
- actual_RED_output: `[FAIL] E2 top-level help has NO phantom --project`、`[FAIL] E3 top-level help declares --platform`；SUMMARY: 6 ok, 4 failed
- actual_output: `SUMMARY: 10 ok, 0 failed`（E1-E8/S1/S2 全部 PASS）
- evidence_file: docs/B2-docs/command-wrapper/cli-help-contract/raw-20261210T112350Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线未修时顶层 usage 含 `--project`、缺 `--platform`，测试直接 FAIL

### acceptance-2
- id: AT-002
- requirement: 修复不引入 --project 实现，protected-branch 守卫不变
- acceptance_target: raw 验收「不与既有设计冲突」
- testing_layer: end-to-end
- surface_kind: end-to-end
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 执行 `freely raw-issue-pull --raw-key X --project /tmp`，断言仍 `Unknown: --project`（行为不变）；静态断言 runtime 源码行无 --project
- target_environment: test-pre-merge-20261210T112350Z-raw-issue-pull-help-project
- required_evidence: 回归用例 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/cli-help-contract/raw-20261210T112350Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-issue-pull-help-parity.py
- expected_output: `SUMMARY: N ok, 0 failed`；E8/S1/S2 PASS
- expected_RED_output: E8 基线即通过（回归保护），S1 基线 FAIL
- actual_RED_output: `[FAIL] S1 runtime usage source has no --project`、`[FAIL] S2 runtime usage source has --platform`，E8 基线通过（回归保护）；SUMMARY: 6 ok, 4 failed
- actual_output: `SUMMARY: 10 ok, 0 failed`（E1-E8/S1/S2 全部 PASS）
- evidence_file: docs/B2-docs/command-wrapper/cli-help-contract/raw-20261210T112350Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — S1 基线 FAIL；E8 为回归保护基线通过

## Unit
- acceptance_target: 顶层 usage 文本不包含未实现 flag
- testing_layer: unit
- target_environment: fix/raw-20261210T112350Z-raw-issue-pull-help-project
- required_evidence: S1/S2 静态断言 PASS
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-raw-issue-pull-help-parity.py`（S1/S2 段）。

## Integration
- acceptance_target: freely --help 与子命令 --help 输出一致
- testing_layer: integration
- target_environment: test-pre-merge-20261210T112350Z-raw-issue-pull-help-project
- required_evidence: E1-E7 PASS
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位运行同一脚本，确认 E1-E7 全部 PASS。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级，且 help 契约在 develop 生效
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T112350Z-raw-issue-pull-help-project → develop merge chain
- required_evidence: guarded merge receipts + develop 上 `freely --help` 无 --project
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过；在 develop 复跑 E2。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 帮助文本为静态/CLI 行为，以真实执行 freely --help 与 guarded merge 收据为证据
