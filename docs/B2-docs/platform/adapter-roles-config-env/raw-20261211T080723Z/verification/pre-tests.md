# Pre-Tests: I-20261211T080723Z-A
- issue_id: I-20261211T080723Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: config 角色（gitee primary / github intake）下，三处适配层消费点与 reconciliation gate 均按角色分级；primary 不可达仍 fail-closed
- acceptance_target: raw 期望：角色模式在 Python 调用链全程生效，不再全平台必需
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001, T-002
- blocker: none
- case_design: 用临时项目写入 config.toml 角色，清空角色 env，加载 adapter 断言 _issue_write_targets 只把 primary 列为 required、_claim_platforms 只认领 primary、pr_open_check 优先探测 primary；再直接运行 raw-reconciliation-gate 断言 receipt 含 primary_platform/intake_platforms
- target_environment: fix/raw-20261211T080723Z-roles-gate-config
- required_evidence: 三行 [ok] + gate receipt 含 primary_platform
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/adapter-roles-config-env/raw-20261211T080723Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-adapter-roles-config-env-red.py
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: required=['gitee', 'github'] / claims=['gitee', 'github']
- actual_RED_output: required=['gitee', 'github'] / claims=['gitee', 'github']
- evidence_file: docs/B2-docs/platform/adapter-roles-config-env/raw-20261211T080723Z/verification/test-evidence/acceptance-1.log
- actual_output: SUMMARY: 3 ok, 0 failed
- red-green-status: green
- status: passed
- red_how: fix — 三处 os.environ 改为 role_env_with_config()；gate 以 config 为角色基线。

## Unit
- acceptance_target: 角色解析判据结构断言
- testing_layer: unit
- target_environment: fix/raw-20261211T080723Z-roles-gate-config
- required_evidence: AT-001 三行 OK
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-adapter-roles-config-env-red.py 三行 OK。

## Integration
- acceptance_target: gate role-based receipt
- testing_layer: integration
- target_environment: test-pre-merge-20261211T080723Z-roles-gate-config
- required_evidence: raw-reconciliation-gate receipt 含 primary_platform=gitee
- blocker_taxonomy: execution_pending_or_failed
1. test 工位重跑 AT-001 并确认 gate receipt role-based。

## End-to-End
- acceptance_target: 沿 fix → develop 晋级
- testing_layer: end_to_end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 含角色真源统一逻辑。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本机 config.toml 已配 gitee-primary/github-intake，改动以真实 config 为基线验证；测试不依赖平台 token 写入，仅读取本地配置与注入 lister。
