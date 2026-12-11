# Pre-Tests: freely issue-index dispatch
- issue_id: I-20261210T122017Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: AGENTS 声明的 freely issue-index 可执行（不再 unknown command）
- acceptance_target: raw 验收「freely issue-index <子命令> 可执行」
- testing_layer: end-to-end
- surface_kind: end-to-end
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 同一测试脚本分别对未修基线树（main repo develop）与修复工位执行；静态断言 S1/S2 检查入口接线，端到端 E1/E2 执行 `freely issue-index` 断言退出码 0 且无 unknown command
- target_environment: test-pre-merge-20261210T122017Z-issue-index-dispatch
- required_evidence: 测试脚本全部用例 PASS，含 E2E 执行证据日志
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/implementation-projection/raw-20261210T122017Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-index-dispatch.py --project <tree>
- expected_output: `SUMMARY: 4 ok, 0 failed`
- expected_RED_output: `SUMMARY: 0 ok, 4 failed`，S1/S2/E1/E2 全部 `[FAIL]`
- actual_RED_output: 基线树（develop，未修）：`[FAIL] S1`、`[FAIL] S2`、`[FAIL] E1 (rc=1)`、`[FAIL] E2`；`SUMMARY: 0 ok, 4 failed`
- actual_output: 修复工位：`[PASS] S1`、`[PASS] S2`、`[PASS] E1`、`[PASS] E2`；`SUMMARY: 4 ok, 0 failed`
- evidence_file: docs/B2-docs/command-wrapper/implementation-projection/raw-20261210T122017Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 对未修 develop 树直接跑同一脚本，bin/freely 无 issue-index 分发、bin/issue-index 无 --project、freely issue-index 报 unknown command 退出 1，四个用例全 FAIL，证明 bug 存在

### acceptance-2
- id: AT-002
- requirement: 修复落在正确工位且 bin 投影检查保持通过
- acceptance_target: raw 验收「check-bin-projection 等检查保持通过；不改 lifecycle 逻辑」
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 在 test 工位同步 dev 提交后跑 `bin/check-bin-projection` 与 dispatch 测试；静态确认 lifecycle 脚本未被改动
- target_environment: test-pre-merge-20261210T122017Z-issue-index-dispatch
- required_evidence: check-bin-projection rc=0；dispatch 测试 4 ok/0 failed；lifecycle 脚本 diff 为空
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/implementation-projection/raw-20261210T122017Z/verification/test-evidence/acceptance-2.log
- test_command: bash bin/check-bin-projection && python3 docs/system/workspace/scripts/tests/test-issue-index-dispatch.py --project .
- expected_output: check-bin-projection 无 ERROR 且 rc=0；`SUMMARY: 4 ok, 0 failed`
- expected_RED_output: 基线 check-bin-projection 通过但 dispatch 测试 FAIL（bug 项）；非 bug 回归项基线即通过
- actual_RED_output: 基线 dispatch 测试 `SUMMARY: 0 ok, 4 failed`；check-bin-projection 基线 rc=0（回归保护，不因子命令接线缺失而失败）
- actual_output: 修复后 check-bin-projection rc=0；dispatch 测试 `SUMMARY: 4 ok, 0 failed`；lifecycle 脚本未改动
- evidence_file: docs/B2-docs/command-wrapper/implementation-projection/raw-20261210T122017Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 dispatch 测试 FAIL 证明缺陷；check-bin-projection 作为回归保护基线即通过

## Unit
- acceptance_target: bin/freely 与 bin/issue-index 入口接线的静态断言
- testing_layer: unit
- target_environment: fix/raw-20261210T122017Z-issue-index-dispatch
- required_evidence: S1/S2 静态断言 PASS
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-issue-index-dispatch.py --project .`（S1/S2 段）。

## Integration
- acceptance_target: check-bin-projection 与 dispatch 测试在 test 工位协同通过
- testing_layer: integration
- target_environment: test-pre-merge-20261210T122017Z-issue-index-dispatch
- required_evidence: check-bin-projection rc=0 且 dispatch 测试 4 ok/0 failed
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位同步 dev 提交，运行 `bash bin/check-bin-projection` 与同一脚本。

## End-to-End
- acceptance_target: 修复沿 fix → test-pre-merge → develop 晋级，且 CLI 行为在 develop 生效
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T122017Z-issue-index-dispatch → develop merge chain
- required_evidence: guarded merge receipts + develop 上 `freely issue-index` 可执行
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级无绕过；在 develop 复跑 E1/E2。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 入口接线为真实 CLI 行为，以实跑 `freely issue-index` 与 guarded merge 收据为证据；dogfood 自举中按 AGENTS 文档操作该命令不再报错
