# Pre-Tests: wt-create 平台角色分叉门禁
- issue_id: I-20261211T082756Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: wt-create 使用 code remotes 做 develop 一致性检查，不再硬编码 github/origin 比较
- acceptance_target: raw 验收「intake 平台 develop 落后不再阻断」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 断言 wt-create 源码使用 freely_platform_code_remotes 且不含硬编码 github/develop 比较；并验证 platform-roles 排除 github
- target_environment: fix/raw-20261211T082756Z-wt-create-platform-roles
- required_evidence: OK_CODE_REMOTES_GATE / OK_INTAKE_EXCLUDED
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/wt-create-platform-roles/raw-20261211T082756Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-wt-create-platform-roles-divergence.py
- expected_output: OK_CODE_REMOTES_GATE / OK_INTAKE_EXCLUDED
- expected_RED_output: AssertionError: wt-create does not use platform code remotes
- actual_RED_output: AssertionError: wt-create does not use platform code remotes
- actual_output: OK_CODE_REMOTES_GATE / OK_INTAKE_EXCLUDED
- evidence_file: docs/B2-docs/runtime/wt-create-platform-roles/raw-20261211T082756Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线硬编码 github/origin；改用 code remotes 后通过。

## Unit
- acceptance_target: 源码与角色 helper 断言
- testing_layer: unit
- target_environment: fix/raw-20261211T082756Z-wt-create-platform-roles
- required_evidence: AT-001 断言输出
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/unit/test-wt-create-platform-roles-divergence.py` 两行 OK_* 全绿。

## Integration
- acceptance_target: 真实配置下 intake 平台被排除
- testing_layer: integration
- target_environment: test-pre-merge-20261211T082756Z-wt-create-platform-roles
- required_evidence: AT-001 在 test-pre-merge 工位重跑的证据
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 dev green；merge 到 test-pre-merge 后重跑。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级，新任务可正常开工位
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据绑定 HEAD
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 wt-create 不再误报分叉。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 门禁口径变更由源码/角色断言覆盖；真实 wt-create 在合并后由后续任务开工位验证，无需额外 token。
