# Pre-Tests: task-scan 命令分派补齐
- issue_id: I-20261210T111642Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `freely task-scan --json --project <root>` 可执行且不报 unknown command
- acceptance_target: raw 验收「task-scan 命令可用」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 调用真实 CLI 并解析 JSON，断言 scan_version 与 summary 存在
- target_environment: fix/raw-20261210T111642Z-task-scan-dispatch
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/command-dispatch/raw-20261210T111642Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-freely-task-scan-dispatch.py
- expected_output: `[ok] task-scan dispatched`，全部用例 PASS
- expected_RED_output: `[FAIL] unknown command: task-scan`
- actual_RED_output: `[FAIL] unknown command: task-scan`（基线 dispatch 未注册）
- actual_output: `Ran 3 tests in 18.7s ... OK`（含 task-scan 真实 CLI 调用返回 scan JSON）
- evidence_file: docs/B2-docs/runtime/command-dispatch/raw-20261210T111642Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 dispatch 无 task-scan case

### acceptance-2
- id: AT-002
- requirement: task-source-scan 既有行为不变
- acceptance_target: raw 验收「task-source-scan 行为不变」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 断言 dispatch 仍注册 task-source-scan 且 cmd_task_source_scan 定义存在
- target_environment: fix/raw-20261210T111642Z-task-scan-dispatch
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/command-dispatch/raw-20261210T111642Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-freely-task-scan-dispatch.py
- expected_output: `[ok] task-source-scan preserved`，全部用例 PASS
- expected_RED_output: 基线通过（回归保护）
- actual_RED_output: 基线通过（回归保护）
- actual_output: `Ran 3 tests in 18.7s ... OK`（含 task-scan 真实 CLI 调用返回 scan JSON）
- evidence_file: docs/B2-docs/runtime/command-dispatch/raw-20261210T111642Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 回归保护，基线通过属预期

## Unit
- acceptance_target: 命令分派静态结构
- testing_layer: unit
- target_environment: fix/raw-20261210T111642Z-task-scan-dispatch
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-freely-task-scan-dispatch.py`。

## Integration
- acceptance_target: CLI 实际执行 task-scan
- testing_layer: integration
- target_environment: test-pre-merge-20261210T111642Z-task-scan-dispatch
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位运行同一测试确认命令可达。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T111642Z-task-scan-dispatch → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 命令分派为脚本行为，以 CLI 实跑与 guarded merge 收据为证据
1. 以 test-gate run 的 EVIDENCE_SHA256 作替身证据。
