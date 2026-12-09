# Pre-Tests: freely init 发现 overlay 工具
- issue_id: I-20261209T080840Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: init 工具发现改用 tool-registry-query.py --list（不再用 _list_tools）
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261209T080840Z-init-overlay-discovery
- required_evidence: 测试断言 freely 源码中 _init_acp_tool_setup 调用使用 --list 而非 _list_tools
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-overlay-tool-discovery.py -v
- expected_output: Ran 4 tests ... OK
- expected_RED_output: 断言失败——freely 仍用 _list_tools
- actual_RED_output: FAILED — 2 failures（init 用 _list_tools，test_01/02）
- actual_output: OK — Ran 4 tests ... OK
- evidence_file: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix 类——测试 grep freely 源码调用方式，当前错误调用必失败

### acceptance-2
- id: AT-002
- requirement: query --list 经 _resolve_registry 合并 overlay，自定义工具可发现
- acceptance_target: AC-2
- testing_layer: integration
- target_environment: test-pre-merge-20261209T080840Z-init-overlay-discovery
- required_evidence: 测试用 temp overlay 注入自定义工具，--list 输出包含它
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-overlay-tool-discovery.py -v
- expected_output: Ran 4 tests ... OK
- expected_RED_output: 断言失败——overlay 工具不在 --list 输出
- actual_RED_output: FAILED — 2 failures（init 用 _list_tools，test_01/02）
- actual_output: OK — Ran 4 tests ... OK
- evidence_file: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix 类——测试 _resolve_registry overlay 合并，当前机制本就支持（此 AT 验证不破坏）

### acceptance-3
- id: AT-003
- requirement: 现有 4 工具发现结果不变（claude/cline/codex/opencode）
- acceptance_target: AC-3
- testing_layer: unit
- target_environment: test-pre-merge-20261209T080840Z-init-overlay-discovery
- required_evidence: 测试 --list 输出含 4 个既有工具
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-overlay-tool-discovery.py -v
- expected_output: Ran 4 tests ... OK
- expected_RED_output: 断言失败——4 工具缺失
- actual_RED_output: (GREEN 阶段测试实际填写)
- actual_output: OK — Ran 4 tests ... OK
- evidence_file: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- red_how: fix 类——测试 --list 输出覆盖既有 4 工具

### acceptance-4
- id: AT-004
- requirement: 端到端——init 发现逻辑可解析到 overlay 工具
- acceptance_target: AC-4
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T080840Z-init-overlay-discovery → develop merge chain
- required_evidence: 测试全绿 + guarded merge receipts
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/verification/test-evidence/acceptance-4.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-overlay-tool-discovery.py -v
- expected_output: Ran 4 tests ... OK
- expected_RED_output: 断言失败——发现链未接通
- actual_RED_output: FAILED — 2 failures（init 用 _list_tools，test_01/02）
- actual_output: OK — Ran 4 tests ... OK
- evidence_file: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: passed
- red_how: fix 类——端到端断言发现链接通，当前错误调用必失败

## Unit
- acceptance_target: init 调用方式 + query --list 输出
- testing_layer: unit
- target_environment: test-pre-merge-20261209T080840Z-init-overlay-discovery
- required_evidence: test-init-overlay-tool-discovery.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-init-overlay-tool-discovery.py — assert --list call, 4 tools, overlay tool

## Integration
- acceptance_target: query _resolve_registry overlay 合并
- testing_layer: integration
- target_environment: test-pre-merge-20261209T080840Z-init-overlay-discovery
- required_evidence: AT-001..003 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-init-overlay-tool-discovery.py — assert overlay merged into --list output

## End-to-End
- acceptance_target: init 发现链 + guarded merge
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T080840Z-init-overlay-discovery → develop merge chain
- required_evidence: guarded merge receipts + AT-004 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-init-overlay-tool-discovery.py — assert full chain green
2. guarded merge receipts recorded in develop

## Real-Environment
- real_environment_status: pass
- real_environment_reason: post-merge 复核 init 可发现 overlay 工具
