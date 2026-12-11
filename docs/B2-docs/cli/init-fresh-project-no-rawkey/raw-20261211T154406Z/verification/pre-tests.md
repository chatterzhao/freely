# Pre-Tests: I-20261211T154406Z-A
- issue_id: I-20261211T154406Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 无 raw_key 目标跳过 worker 绑定并记日志；hook 同步保留；worker-launch fail-closed 不变
- acceptance_target: raw 期望：全新项目 init 正常完成
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 源码结构断言 tooling-sync 不含原 fail-closed、含 skip 分支且 hook 同步仍在；断言 freely worker-launch 守卫仍在
- target_environment: fix/raw-20261211T154406Z-init-fresh-project-agent-table
- required_evidence: OK_INIT_SKIPS_RAWKEY_BINDING / OK_HOOK_SYNC_PRESERVED / OK_WORKER_LAUNCH_GUARD_INTACT
- evidence_level: integration
- artifact_ref: docs/B2-docs/cli/init-fresh-project-no-rawkey/raw-20261211T154406Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-fresh-project-no-rawkey.py
- expected_output: OK_INIT_SKIPS_RAWKEY_BINDING / OK_HOOK_SYNC_PRESERVED / OK_WORKER_LAUNCH_GUARD_INTACT
- expected_RED_output: AssertionError: init still fail-closes on a fresh project path without raw_key
- actual_RED_output: AssertionError: init still fail-closes on a fresh project path without raw_key
- evidence_file: docs/B2-docs/cli/init-fresh-project-no-rawkey/raw-20261211T154406Z/verification/test-evidence/acceptance-1.log
- actual_output: OK_* all green
- red-green-status: green
- status: passed
- red_how: fix — 基线 tooling-sync 对无 raw_key 目标 return 1；修复后 skip 绑定。

## Unit
- acceptance_target: 源码结构断言
- testing_layer: unit
- target_environment: fix/raw-20261211T154406Z-init-fresh-project-agent-table
- required_evidence: AT-001 三行 OK
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-init-fresh-project-no-rawkey.py 三行 OK。

## Integration
- acceptance_target: 既有 init tooling-sync 测试无回归
- testing_layer: integration
- target_environment: test-pre-merge-20261211T154406Z-init-fresh-project-agent-table
- required_evidence: test-init-tooling-sync.py 3 tests OK
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位重跑 AT-001 + test-init-tooling-sync.py。

## End-to-End
- acceptance_target: 沿 fix → develop 晋级
- testing_layer: end_to_end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 含跳过逻辑。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 修改是 shell 控制流分支调整，结构断言 + bash -n 覆盖；raw 已给出 dogfood 实测复现路径。
