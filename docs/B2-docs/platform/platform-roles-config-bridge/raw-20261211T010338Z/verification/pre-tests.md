# Pre-Tests: platform roles config bridge
- issue_id: I-20261211T010338Z-A
- owner_issue: docs/B2-docs/platform/platform-roles-config-bridge/raw-20261211T010338Z/issues/I-20261211T010338Z-A.md

## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: 从 config.toml 读取角色键
- acceptance_target: read_config_roles 返回 gitee/github/0
- testing_layer: unit
- target_environment: fix-raw-20261211T010338Z-lifecycle-platform-roles
- required_evidence: 读取断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles-config-bridge/raw-20261211T010338Z/verification/test-evidence/at-001.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: 临时项目写 config.toml 后调用 read_config_roles。
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-roles-config-bridge.py PlatformRolesConfigBridgeTest.test_01_read_config_roles
- expected_output: ok
- expected_RED_output: 修复前无 read_config_roles
- actual_RED_output: AttributeError/无 config 回退——resolve_roles 在只有 config.toml 时仍返回 legacy（实测）。
- actual_output: ok
- evidence_file: docs/B2-docs/platform/platform-roles-config-bridge/raw-20261211T010338Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass

### acceptance-2
- id: AT-002
- requirement: resolve_roles 从 config 回退且 env 优先，无配置 legacy
- acceptance_target: role_based/primary/intake 正确；env 覆盖；无配置 legacy
- testing_layer: unit
- target_environment: fix-raw-20261211T010338Z-lifecycle-platform-roles
- required_evidence: 三组断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles-config-bridge/raw-20261211T010338Z/verification/test-evidence/at-002.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: 分别用 config、env+config、缺配置调用 resolve_roles。
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-roles-config-bridge.py PlatformRolesConfigBridgeTest.test_02_resolve_from_config_and_env_precedence
- expected_output: ok
- expected_RED_output: 修复前 config 被忽略
- actual_RED_output: 修复前 role_based=False、primary=None（config 被忽略）。
- actual_output: ok
- evidence_file: docs/B2-docs/platform/platform-roles-config-bridge/raw-20261211T010338Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass

### acceptance-3
- id: AT-003
- requirement: shell 桥接导出角色变量
- acceptance_target: freely_export_platform_roles 导出 gitee/github/0
- testing_layer: integration
- target_environment: fix-raw-20261211T010338Z-lifecycle-platform-roles
- required_evidence: bash 子shell 输出正确
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles-config-bridge/raw-20261211T010338Z/verification/test-evidence/at-003.log
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- case_design: source platform-roles.sh 后调用导出函数并打印变量。
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-roles-config-bridge.py PlatformRolesConfigBridgeTest.test_03_shell_bridge_exports_roles
- expected_output: ok
- expected_RED_output: 修复前函数不存在
- actual_RED_output: 修复前 freely_export_platform_roles: command not found。
- actual_output: ok
- evidence_file: docs/B2-docs/platform/platform-roles-config-bridge/raw-20261211T010338Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass

## Unit
- acceptance_target: 三条桥接判据
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 3/3 OK
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. python3 .../test-platform-roles-config-bridge.py → OK。

## Integration
- acceptance_target: guarded 入口调用桥接
- testing_layer: integration
- target_environment: feature-local
- required_evidence: runtime/freely 四个 cmd 函数调用 _freely_guarded_roles_env
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. grep 四个入口调用点。

## End-to-End
- acceptance_target: test-pre-merge → develop merge chain
- testing_layer: end-to-end
- target_environment: test-pre-merge
- required_evidence: test-gate run rc=0
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. freely test-gate run → rc=0。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 worktree 3/3 OK；shell 桥接实测导出。
