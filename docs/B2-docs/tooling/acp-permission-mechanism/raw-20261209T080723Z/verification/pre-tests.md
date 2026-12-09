# Pre-Tests: registry permission.mechanism 运行时接线 + bridge_socket_suffix 移除
- issue_id: I-20261209T080723Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: overlay 声明 permission.mechanism=session_set_mode 的自定义工具，session/new 后发起 session/set_mode
- acceptance_target: tool-registry-query.py 从项目 overlay 读出 qoder 的 permission.mechanism=session_set_mode；AcpBridge(acp_bin=含 qoder 的路径, permission_mechanism="session_set_mode").session_new() 记录到 session/set_mode 调用
- testing_layer: unit
- target_environment: feature worktree (fix/raw-20261209T080723Z-permission-mechanism-wiring)
- required_evidence: 测试脚本 --only at001 输出 SUMMARY: N ok, 0 failed
- artifact_ref: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/test-evidence/green.log
- evidence_level: mock
- test_command: python3 docs/system/workspace/scripts/tests/test-permission-mechanism-wiring.py --only at001
- expected_output: SUMMARY: 4 ok, 0 failed
- expected_RED_output: AcpBridge.__init__ 不接受 permission_mechanism（TypeError）/ 未发起 session/set_mode
- actual_RED_output: [FAIL] AT001/AT002/AT003 TypeError: unexpected keyword 'permission_mechanism'; AT004 registry still has bridge_socket_suffix（见 test-evidence/red.log，SUMMARY: 0 ok, 4 failed）
- actual_output: SUMMARY: 4 ok, 0 failed（见 test-evidence/green.log）
- evidence_file: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 先写断言（overlay 读取 + set_mode 调用）；未实现时 constructor 报错/无 RPC → RED

### acceptance-2
- id: AT-002
- requirement: 同机制下 session/resume 后也发起 session/set_mode
- acceptance_target: session_resume() 在 permission_mechanism=session_set_mode 时记录到 session/set_mode 调用
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: --only at002 输出 SUMMARY: 2 ok, 0 failed
- artifact_ref: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/test-evidence/green.log
- evidence_level: mock
- test_command: python3 docs/system/workspace/scripts/tests/test-permission-mechanism-wiring.py --only at002
- expected_output: SUMMARY: 2 ok, 0 failed
- expected_RED_output: 同 AT-001，constructor 不支持或 resume 未发 RPC
- actual_RED_output: [FAIL] AT-002 session_resume set_mode — no set_mode recorded（见 test-evidence/red.log）
- actual_output: SUMMARY: 2 ok, 0 failed（见 test-evidence/green.log）
- evidence_file: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 断言 resume 发 RPC；未实现 RED

### acceptance-3
- id: AT-003
- requirement: 非 session_set_mode 机制与缺省参数行为不回归
- acceptance_target: mechanism=env_var 的自定义工具不发起 set_mode；未传机制且 binary 为 claude-agent-acp 时仍发起 set_mode（回退）；未传机制且非 claude binary 不发
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: --only at003 输出 SUMMARY: 4 ok, 0 failed
- artifact_ref: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/test-evidence/green.log
- evidence_level: mock
- test_command: python3 docs/system/workspace/scripts/tests/test-permission-mechanism-wiring.py --only at003
- expected_output: SUMMARY: 4 ok, 0 failed
- expected_RED_output: 旧行为部分可通过（回归守卫）；机制=env_var 时新参数若被误判仍发 RPC 则失败
- actual_RED_output: [FAIL] AT-003 mechanism env_var must not set_mode — set_mode recorded（见 test-evidence/red.log）
- actual_output: SUMMARY: 4 ok, 0 failed（见 test-evidence/green.log）
- evidence_file: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 断言机制分派与回退；未接线时 constructor 报错 → RED

### acceptance-4
- id: AT-004
- requirement: 死字段零残留 + shell 接线存在
- acceptance_target: tool-registry.toml 与 .example 无 bridge_socket_suffix；runtime/freely 含 permission.mechanism 读取并传 --permission-mechanism；acp-bridge.py 含 should_set_mode
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: --only at004 输出 SUMMARY: 5 ok, 0 failed
- artifact_ref: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/test-evidence/green.log
- evidence_level: mock
- test_command: python3 docs/system/workspace/scripts/tests/test-permission-mechanism-wiring.py --only at004
- expected_output: SUMMARY: 5 ok, 0 failed
- expected_RED_output: bridge_socket_suffix 仍存在 / freely 未接线 / 无 should_set_mode
- actual_RED_output: [FAIL] AT-004 no bridge_socket_suffix in registry — 4 occurrences found（见 test-evidence/red.log）
- actual_output: SUMMARY: 5 ok, 0 failed（见 test-evidence/green.log）
- evidence_file: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 静态源码断言；未清理时 RED

## Unit
- acceptance_target: 机制判定 + 回退 + 死字段清理
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 4 条 AT 全绿
- artifact_ref: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/test-evidence/green.log
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 overlay 读取 + session/new set_mode
2. AT-002 session/resume set_mode
3. AT-003 非机制与回退不回归
4. AT-004 字段清理 + shell 接线

## Integration
- acceptance_target: tool-registry-query.py overlay 合并后 permission.mechanism 可被读取
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: --only at001 内嵌 overlay 读取断言通过
- artifact_ref: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/test-evidence/green.log
- blocker_taxonomy: execution_pending_or_failed
1. 项目 overlay 整块覆盖不改语义

## End-to-End
- acceptance_target: test-pre-merge 工位 merge 本分支后重跑 4 条 AT 全绿
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T080723Z-permission-mechanism-wiring
- required_evidence: pre 工位 4 条 AT 全绿
- artifact_ref: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/test-evidence/green.log
- blocker_taxonomy: execution_pending_or_failed
1. merge dev → 重跑测试脚本

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 改动为配置读取与 RPC 分派逻辑，不触碰网络/平台执行面；用 fake bridge + 临时 overlay 目录在单测中覆盖真实调用形态，无需实机 ACP 工具。
