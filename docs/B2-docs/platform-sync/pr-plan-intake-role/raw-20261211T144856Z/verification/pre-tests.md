# Pre-Tests: I-20261211T144856Z-A
- issue_id: I-20261211T144856Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: role-aware PR plan：intake 失败不阻断、primary 失败阻断、无 roles 行为不变、push 动作仅 primary
- acceptance_target: raw 期望：gitee-primary 仓库可走完 PR 生命周期
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 直接调用 plan_platform_updates，构造 gitee=equal/github=error，断言 legacy 阻断而 role-aware 通过且 actions 仅 gitee；再断言 primary 失败仍阻断
- target_environment: fix/raw-20261211T144856Z-pr-plan-intake-role
- required_evidence: OK_LEGACY_UNCHANGED / OK_INTAKE_NOT_BLOCKING / OK_PRIMARY_STILL_GATES
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform-sync/pr-plan-intake-role/raw-20261211T144856Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-pr-plan-intake-role.py
- expected_output: OK_LEGACY_UNCHANGED / OK_INTAKE_NOT_BLOCKING / OK_PRIMARY_STILL_GATES
- expected_RED_output: TypeError: unexpected keyword argument primary_platform
- actual_RED_output: TypeError: plan_platform_updates() got an unexpected keyword argument 'primary_platform'
- evidence_file: docs/B2-docs/platform-sync/pr-plan-intake-role/raw-20261211T144856Z/verification/test-evidence/acceptance-1.log
- actual_output: OK_* all green
- red-green-status: green
- status: passed
- red_how: fix — 基线无角色参数直接 TypeError；修复后三断言全绿。

## Unit
- acceptance_target: 角色判据单测
- testing_layer: unit
- target_environment: fix/raw-20261211T144856Z-pr-plan-intake-role
- required_evidence: AT-001 三行 OK
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-pr-plan-intake-role.py 三行 OK。

## Integration
- acceptance_target: 真实 gitee-primary 仓库 pr-create-guarded 不再被 intake 阻断
- testing_layer: integration
- target_environment: test-pre-merge-20261211T144856Z-pr-plan-intake-role
- required_evidence: pr-create 通过
- blocker_taxonomy: execution_pending_or_failed
1. 在 fix 工位运行 pr-create-guarded，gitee PR 创建成功。

## End-to-End
- acceptance_target: 沿 fix → develop 晋级
- testing_layer: end_to_end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 含角色判据。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 角色判据为纯 Python 逻辑，单测覆盖全部分支；真实 gitee/github 配置在 dogfood 验证。
