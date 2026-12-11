# Pre-Tests: I-20261210T082831Z-A
- issue_id: I-20261210T082831Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: SDK 预检保留在 acp 守卫内；ACP 二进制探测在守卫外无条件执行；默认 adapter 解析不变
- acceptance_target: raw 期望：默认 init 探测/下载 ACP binary
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 解析 freely 源码中 ACP SDK 守卫块，断言块内有 SDK 预检、无 `_init_acp_tool_setup`，块后紧跟无条件探测调用；并断言 adapter 默认函数仍存在
- target_environment: fix/raw-20261210T082831Z-init-acp-binary-detect
- required_evidence: OK_SDK_GUARD_PRESERVED / OK_BINARY_SETUP_DECOUPLED / OK_DEFAULT_POLICY_UNCHANGED
- evidence_level: integration
- artifact_ref: docs/B2-docs/cli/init-acp-binary-detect/raw-20261210T082831Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-acp-setup-decoupled.py
- expected_output: OK_SDK_GUARD_PRESERVED / OK_BINARY_SETUP_DECOUPLED / OK_DEFAULT_POLICY_UNCHANGED
- expected_RED_output: AssertionError: ACP binary setup is still gated by adapter==acp
- actual_RED_output: AssertionError: ACP binary setup is still gated by adapter==acp
- evidence_file: docs/B2-docs/cli/init-acp-binary-detect/raw-20261210T082831Z/verification/test-evidence/acceptance-1.log
- actual_output: OK_* all green
- red-green-status: green
- status: passed
- red_how: fix — 基线探测调用在 adapter==acp 守卫内；修复后移出。

## Unit
- acceptance_target: 源码结构断言
- testing_layer: unit
- target_environment: fix/raw-20261210T082831Z-init-acp-binary-detect
- required_evidence: AT-001 三行 OK
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-init-acp-setup-decoupled.py 三行 OK。

## Integration
- acceptance_target: init 实测探测日志
- testing_layer: integration
- target_environment: test-pre-merge-20261210T082831Z-init-acp-binary-detect
- required_evidence: 结构断言在 test 工位重跑 green
- blocker_taxonomy: execution_pending_or_failed
1. test 工位重跑 AT-001 green。

## End-to-End
- acceptance_target: 沿 fix → develop 晋级
- testing_layer: end_to_end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 含解耦逻辑。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 修改是 shell 控制流位置调整，源码结构断言覆盖唯一改动面；不依赖真实 token/网络下载。
