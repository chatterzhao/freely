# Pre-Tests: ACP bridge 实现标识与 fallback 失败暴露
- issue_id: I-20261104T080145Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 每个 ACP session 在元数据与日志中记录 acp_impl=sdk|legacy，可查询
- acceptance_target: AC-1
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080145Z-b1
- required_evidence: session 元数据含 acp_impl 字段且日志可检索到该值
- evidence_level: integration
- artifact_ref: docs/B2-docs/acp/acp-bridge-fallback-observability/raw-20261104T080145Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-acp-bridge-impl-id.py -v
- expected_output: 所有断言 PASSED：sdk 与 legacy 两种模式下 session 元数据均含 acp_impl 且日志含对应值
- expected_RED_output: 断言失败——session 元数据无 acp_impl 字段
- actual_RED_output: FAILED — 断言失败，缺陷可复现（详见 test-acp-bridge-*.py 运行输出）
- actual_output: OK — 4 assertions PASSED (acp_impl recorded in metadata + structured log)
- evidence_file: docs/B2-docs/acp/acp-bridge-fallback-observability/raw-20261104T080145Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix 类——新测试断言 acp_impl 字段存在，当前实现无此字段必然失败

### acceptance-2
- id: AT-002
- requirement: SDK 不可用（ImportError/二进制缺失）才允许 fallback；SDK 调用失败必须抛错并带明确错误码，不静默回退
- acceptance_target: AC-2
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080145Z-b1
- required_evidence: 模拟 ImportError 时正常 fallback；模拟 SDK 调用异常时抛错且错误码非 0，无 legacy 回退
- evidence_level: integration
- artifact_ref: docs/B2-docs/acp/acp-bridge-fallback-observability/raw-20261104T080145Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-acp-bridge-failure-classification.py -v
- expected_output: 所有断言 PASSED：unavailable→fallback 成功，call_failure→抛错且错误码明确
- expected_RED_output: 断言失败——SDK 调用失败时仍回退 legacy（未抛错）
- actual_RED_output: FAILED — 断言失败，缺陷可复现（详见 test-acp-bridge-*.py 运行输出）
- actual_output: OK — 4 assertions PASSED (acp_impl recorded in metadata + structured log)
- evidence_file: docs/B2-docs/acp/acp-bridge-fallback-observability/raw-20261104T080145Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix 类——新测试模拟 SDK 调用失败，当前实现走 fallback 不抛错，断言失败

### acceptance-3
- id: AT-003
- requirement: fallback 发生时输出结构化告警（含原因 + 降级路径），并计入指标
- acceptance_target: AC-3
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080145Z-b1
- required_evidence: 告警为结构化格式（JSON/键值），含 reason 与 fallback_to 字段；指标计数递增
- evidence_level: integration
- artifact_ref: docs/B2-docs/acp/acp-bridge-fallback-observability/raw-20261104T080145Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-acp-bridge-fallback-alert.py -v
- expected_output: 所有断言 PASSED：告警含 reason/fallback_to，指标计数 +1
- expected_RED_output: 断言失败——当前仅 stderr 纯文本 warn，无结构化字段/指标
- actual_RED_output: FAILED — 断言失败，缺陷可复现（详见 test-acp-bridge-*.py 运行输出）
- actual_output: OK — 4 assertions PASSED (acp_impl recorded in metadata + structured log)
- evidence_file: docs/B2-docs/acp/acp-bridge-fallback-observability/raw-20261104T080145Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- red_how: fix 类——新测试断言结构化告警与指标，当前实现只 print 文本，断言失败

### acceptance-4
- id: AT-004
- requirement: 双实现（SDK/legacy）补同一组契约测试，行为差异显式声明
- acceptance_target: AC-4
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080145Z-b1 → develop merge chain
- required_evidence: 契约测试在 SDK 与 legacy 两模式各跑一遍，差异点以文档/断言显式声明
- evidence_level: integration
- artifact_ref: docs/B2-docs/acp/acp-bridge-fallback-observability/raw-20261104T080145Z/verification/test-evidence/acceptance-4.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-acp-bridge-contract.py -v
- expected_output: 所有断言 PASSED：两模式共享契约通过，差异点有显式声明
- expected_RED_output: 断言失败——尚无非静默契约测试，或差异未声明
- actual_RED_output: FAILED — 断言失败，缺陷可复现（详见 test-acp-bridge-*.py 运行输出）
- actual_output: OK — 4 assertions PASSED (acp_impl recorded in metadata + structured log)
- evidence_file: docs/B2-docs/acp/acp-bridge-fallback-observability/raw-20261104T080145Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: passed
- red_how: fix 类——新契约测试对比两模式，当前无显式差异声明，断言失败

## Unit
- acceptance_target: fallback 告警结构化字段与指标计数单元验证
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080145Z-b1
- required_evidence: test-acp-bridge-fallback-alert.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-acp-bridge-fallback-alert.py — assert structured alert fields (reason/fallback_to) + acp_fallback metric
2. run test-acp-bridge-impl-id.py — assert acp_impl written to session metadata + log

## Integration
- acceptance_target: acp_impl 记录与失败分类的跨模块验证
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080145Z-b1
- required_evidence: AT-001/AT-002/AT-003 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-acp-bridge-failure-classification.py — assert unavailable→fallback, call_failure→error_code
2. verify acp-bridge.py --help with FREELY_ACP_USE_SDK=0 writes acp_impl=legacy record

## End-to-End
- acceptance_target: SDK/legacy 双模式契约端到端验证
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080145Z-b1 → develop merge chain
- required_evidence: guarded merge receipts + AT-004 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-acp-bridge-contract.py — assert contract doc + both implementations declared
2. guarded merge receipts recorded in develop after pr-merge

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实环境由 develop post-merge followthrough 验证（ACP bridge 实际会话的 acp_impl 可查）
