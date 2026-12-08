# Pre-Tests: checkpoint-guard 回归测试修复

- issue_id: I-20261130T135652Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: checkpoint-guard 回归测试在当前 fail-closed 默认下完整执行并以 PASS 退出，输出不含 bad substitution
- acceptance_target: raw-20261130T135652Z「修复后同一套测试一定是 GREEN」；commit 不再因空数组崩溃
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261130T135652Z-daemon-stop-unbound
- required_evidence: 退出码 0，stdout 含 `[PASS] checkpoint-guard detects clean trees and blocks mixed staged scope commits`，stderr/stdout 均不含 `bad substitution`
- evidence_level: real_env
- artifact_ref: docs/B2-docs/gate/checkpoint-commit-and-multi-worktree-supervision-governance/raw-20261130T135652Z/verification/test-evidence/AT-001-GREEN.log
- test_command: bash docs/system/workspace/scripts/tests/test-checkpoint-guard
- expected_output: rc=0；`[PASS] checkpoint-guard detects clean trees and blocks mixed staged scope commits`
- expected_RED_output: rc=2；在 mixed 场景的 command substitution 处提前退出，不打印 `[PASS]`（`set -e` 被 checkpoint-guard 的 rc=2 终止）
- actual_RED_output: rc=2；脚本在 `mixed_output="$(bash ...)"` 处退出，未打印 `[PASS]`
- actual_output: rc=0；输出 `[PASS] checkpoint-guard detects clean trees and blocks mixed staged scope commits`
- evidence_file: docs/B2-docs/gate/checkpoint-commit-and-multi-worktree-supervision-governance/raw-20261130T135652Z/verification/test-evidence/AT-001-GREEN.log
- red-green-status: green
- status: passed
- red_how: 直接运行未修改的 test-checkpoint-guard；mixed 场景因 `FAIL_ON_REQUIRED=1` 返回 2，赋值语句触发 `set -e`，测试在断言前退出。

### acceptance-2
- id: AT-002
- requirement: checkpoint-guard 回归测试进入 bin/test-all CORE，常规验证会调度该测试
- acceptance_target: 回归不再孤立，`bin/test-all` 可见该测试
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: `grep` 命中 CORE 列表中的 `test-checkpoint-guard`
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/checkpoint-commit-and-multi-worktree-supervision-governance/raw-20261130T135652Z/verification/test-evidence/AT-002-GREEN.log
- test_command: grep -n '^  test-checkpoint-guard$' bin/test-all
- expected_output: 输出包含 `test-checkpoint-guard` 的行，rc=0
- expected_RED_output: 无输出，rc=1（CORE 未包含）
- actual_RED_output: 无输出，rc=1
- actual_output: 命中 `33:  test-checkpoint-guard` 与 `115:  test-checkpoint-guard`（CORE + CI_CORE），rc=0
- evidence_file: docs/B2-docs/gate/checkpoint-commit-and-multi-worktree-supervision-governance/raw-20261130T135652Z/verification/test-evidence/AT-002-GREEN.log
- red-green-status: green
- status: passed
- red_how: `grep` 未修改的 `bin/test-all` CORE，确认没有该测试。

### acceptance-3
- id: AT-003
- requirement: 测试显式捕获 mixed 场景 rc=2 并断言 bad substitution 不出现，避免再次静默跳过断言
- acceptance_target: raw-20261130T135652Z「修复后同一套测试一定是 GREEN」；断言链可执行
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 测试源码含 `bad substitution` 负断言与 mixed rc 捕获；运行时不因 rc=2 提前退出
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/checkpoint-commit-and-multi-worktree-supervision-governance/raw-20261130T135652Z/verification/test-evidence/AT-003-GREEN.log
- test_command: bash -c 'grep -q "bad substitution" docs/system/workspace/scripts/tests/test-checkpoint-guard && grep -q "mixed_rc=[$]?" docs/system/workspace/scripts/tests/test-checkpoint-guard && grep -q "\[\[ \"[$]mixed_rc\" -eq 2 \]\]" docs/system/workspace/scripts/tests/test-checkpoint-guard'
- expected_output: rc=0
- expected_RED_output: rc=1（修前无 `bad substitution` 断言，且 mixed 没有 rc 捕获）
- actual_RED_output: rc=1；修前测试源码没有 `bad substitution` 负断言，也没有 `mixed_rc` 捕获
- actual_output: rc=0；源码含 `bad substitution` 负断言、`mixed_rc` 捕获与 `[[ "$mixed_rc" -eq 2 ]]` 断言
- evidence_file: docs/B2-docs/gate/checkpoint-commit-and-multi-worktree-supervision-governance/raw-20261130T135652Z/verification/test-evidence/AT-003-GREEN.log
- red-green-status: green
- status: passed
- red_how: 检查测试源码的断言结构；修前缺少负断言且没有 rc 捕获。

## Unit
- acceptance_target: AT-003 源码断言结构
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 源码含 `bad substitution` 负断言与 mixed rc 捕获
- blocker_taxonomy: execution_pending_or_failed

## Integration
- acceptance_target: AT-002 test-all CORE 接入
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: CORE 列表包含 test-checkpoint-guard
- blocker_taxonomy: execution_pending_or_failed

## End-to-End
- acceptance_target: AT-001 在真实 git 临时仓库中运行 checkpoint-guard 的 clean/mixed/staged-only 三场景
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261130T135652Z-daemon-stop-unbound
- required_evidence: 测试以 PASS 退出，且 clean/mixed 输出均不含 bad substitution
- blocker_taxonomy: execution_pending_or_failed

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 测试在 test-pre-merge 工位用真实 git 仓库执行；不依赖 mock 的平台或网络。