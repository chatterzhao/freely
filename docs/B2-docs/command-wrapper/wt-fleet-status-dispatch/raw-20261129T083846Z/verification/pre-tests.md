# Pre-Tests: 暴露 freely wt-fleet-status
- issue_id: I-20261129T083846Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: dispatch 暴露 wt-fleet-status
- acceptance_target: runtime/freely main() dispatch case 含 `wt-fleet-status`
- testing_layer: unit
- target_environment: test-pre-merge-20261129T083846Z-expose-wt-fleet-status
- required_evidence: 静态解析 dispatch 集合包含 wt-fleet-status
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/wt-fleet-status-dispatch/raw-20261129T083846Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-fleet-status-dispatch.py at-001
- expected_output: PASS at-001: dispatch exposes wt-fleet-status
- expected_RED_output: FAIL at-001: dispatch missing wt-fleet-status
- actual_RED_output: FAIL at-001: dispatch missing wt-fleet-status
- actual_output: PASS at-001: dispatch exposes wt-fleet-status
- evidence_file: docs/B2-docs/command-wrapper/wt-fleet-status-dispatch/raw-20261129T083846Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前 dispatch 集合不含 wt-fleet-status，静态断言失败

### acceptance-AT-002
- id: AT-002
- requirement: 从其他 cwd 用 --project 端到端可调用
- acceptance_target: 在 /tmp 下 `bin/freely wt-fleet-status --project <root>` exit 0 且输出 WORKTREE 表
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261129T083846Z-expose-wt-fleet-status → develop merge chain
- required_evidence: 子进程 rc=0，stdout 含 WORKTREE，且无 unknown command
- evidence_level: real_env
- artifact_ref: docs/B2-docs/command-wrapper/wt-fleet-status-dispatch/raw-20261129T083846Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-fleet-status-dispatch.py at-002
- expected_output: PASS at-002: freely wt-fleet-status callable from other cwd
- expected_RED_output: FAIL at-002: freely wt-fleet-status returned unknown command
- actual_RED_output: FAIL at-002: freely wt-fleet-status returned unknown command
- actual_output: PASS at-002: freely wt-fleet-status callable from other cwd
- evidence_file: docs/B2-docs/command-wrapper/wt-fleet-status-dispatch/raw-20261129T083846Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 修复前 `freely wt-fleet-status` 走 unknown command 分支 exit 1，子进程断言失败

## Unit
- acceptance_target: dispatch 静态包含 wt-fleet-status
- testing_layer: unit
- target_environment: test-pre-merge-20261129T083846Z-expose-wt-fleet-status
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-wt-fleet-status-dispatch.py at-001`，断言 dispatch 集合含 wt-fleet-status（AT-001，证据 at-001.log）。

## Integration
- acceptance_target: 经 bin/freely 包装透传到 bin/wt-fleet-status
- testing_layer: integration
- target_environment: test-pre-merge-20261129T083846Z-expose-wt-fleet-status
- required_evidence: AT-002 覆盖
- blocker_taxonomy: execution_pending_or_failed
1. 由 AT-002 子进程调用 bin/freely 覆盖 dispatch→bin 透传链路（证据 at-002.log）。

## End-to-End
- acceptance_target: 从其他 cwd 用 --project 调用公开命令
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261129T083846Z-expose-wt-fleet-status → develop merge chain
- required_evidence: AT-002 通过 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-wt-fleet-status-dispatch.py at-002`，从 /tmp 调用并断言 WORKTREE 输出（AT-002，证据 at-002.log）。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实子进程调用 bin/freely，非 mock
