# Pre-Tests: ACP usage 字段命名兼容（共享规范化器）
- issue_id: I-20261209T080930Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: camelCase usage（qoder 类 ACP 实现）被正确解析为规范键
- acceptance_target: normalize_usage 对 inputTokens/outputTokens/totalTokens/cachedReadTokens/cachedWriteTokens/modelContextWindow 返回对应 canonical 值；totalTokens 缺失时由 input+output 推导；全 0 不崩
- testing_layer: unit
- target_environment: feature worktree (fix/raw-20261209T080930Z-usage-field-naming)
- required_evidence: python3 测试脚本 --only at001 输出 SUMMARY: 8 ok, 0 failed
- evidence_level: mock
- artifact_ref: docs/B2-docs/runtime/acp-session-usage-accounting/raw-20261209T080930Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-acp-usage-field-names.py --only at001
- expected_output: SUMMARY: 8 ok, 0 failed
- expected_RED_output: FileNotFoundError: acp_usage.py（规范化器未实现）
- actual_RED_output: [FAIL] AT-001 acp_usage.py exists — FileNotFoundError（见 test-evidence/red.log）
- actual_output: SUMMARY: 8 ok, 0 failed（见 test-evidence/green.log）
- evidence_file: docs/B2-docs/runtime/acp-session-usage-accounting/raw-20261209T080930Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 先写断言 camelCase → canonical 的用例；acp_usage.py 不存在 → RED

### acceptance-2
- id: AT-002
- requirement: camelCase usage 下 acp-bridge 的 context_ratio 标记文件被正确写入
- acceptance_target: AcpBridge._track_context_ratio 收到 camelCase usage（totalTokens=1500, modelContextWindow=10000）时写出 bridge-context-ratio.txt=0.1500
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 测试用 fake bridge 对象 + 临时 project 目录，断言 marker 存在且值 0.1500
- evidence_level: mock
- artifact_ref: docs/B2-docs/runtime/acp-session-usage-accounting/raw-20261209T080930Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-acp-usage-field-names.py --only at002
- expected_output: SUMMARY: 2 ok, 0 failed
- expected_RED_output: bridge 仍读 usage.get("total_tokens") → marker 不写入
- actual_RED_output: [FAIL] AT-002 bridge ratio write — normalizer module missing（见 test-evidence/red.log）
- actual_output: SUMMARY: 2 ok, 0 failed（见 test-evidence/green.log）
- evidence_file: docs/B2-docs/runtime/acp-session-usage-accounting/raw-20261209T080930Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 断言 marker 文件存在且 ratio=0.1500；修复前 camelCase total=0 → 提前 return → RED

### acceptance-3
- id: AT-003
- requirement: 既有 snake_case / OpenAI 风格统计不回归，空 usage 仍走兜底
- acceptance_target: snake_case（Anthropic）与 prompt_tokens/completion_tokens/prompt_cache_hit_tokens（OpenAI）映射与修复前一致；空 usage 返回全 0 且不抛错
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: --only at003 全绿，含 total 由 prompt_tokens+completion_tokens 推导
- evidence_level: mock
- artifact_ref: docs/B2-docs/runtime/acp-session-usage-accounting/raw-20261209T080930Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-acp-usage-field-names.py --only at003
- expected_output: SUMMARY: 11 ok, 0 failed
- expected_RED_output: acp_usage.py 缺失 → 无法验证既有语义
- actual_RED_output: [FAIL] AT-003 legacy regression — normalizer module missing（见 test-evidence/red.log）
- actual_output: SUMMARY: 11 ok, 0 failed（见 test-evidence/green.log）
- evidence_file: docs/B2-docs/runtime/acp-session-usage-accounting/raw-20261209T080930Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 断言旧键映射值不变；规范化器缺失 → RED

### acceptance-4
- id: AT-004
- requirement: 两个读取点（acp-bridge / run-acp-prompt）都改用共享规范化器，不再硬编码 snake_case
- acceptance_target: 两文件均 import 并调用 normalize_usage；acp-bridge 不再有 usage.get("total_tokens")；run-acp-prompt 不再有 prompt_cache_hit_tokens / cache_read_input_tokens 硬编码回退
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 静态源码断言通过
- evidence_level: mock
- artifact_ref: docs/B2-docs/runtime/acp-session-usage-accounting/raw-20261209T080930Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-acp-usage-field-names.py --only at004
- expected_output: SUMMARY: 8 ok, 0 failed
- expected_RED_output: 两处仍是硬编码 snake_case 读取 → 断言失败
- actual_RED_output: [FAIL] AT-004 bridge no longer hardcodes usage.get("total_tokens") 等 8 项（见 test-evidence/red.log）
- actual_output: SUMMARY: 8 ok, 0 failed（见 test-evidence/green.log）
- evidence_file: docs/B2-docs/runtime/acp-session-usage-accounting/raw-20261209T080930Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 断言两文件 import/call normalize_usage 且旧硬编码消失；修复前 RED

## Unit
- acceptance_target: acp_usage 纯函数 + AcpBridge._track_context_ratio 行为
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 独立 python 测试脚本全绿 + unit/ wrapper 通过
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 camelCase 映射（8 断言）
2. AT-002 ratio marker 行为（2 断言）
3. AT-003 旧命名回归 + 空 usage 兜底（11 断言）
4. AT-004 双读取点接线（8 断言）
5. `bash docs/system/workspace/scripts/tests/unit/t-acp-usage-field-names-01.sh` → SUMMARY: 1 ok, 0 failed（core-runtime unit gate）

## Integration
- acceptance_target: ACP 会话路由测试（同时加载 acp-bridge.py 与 run-acp-prompt.py）在新增 import 后不回归
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: python3 docs/system/workspace/scripts/tests/test-acp-session-routing.py all → SUMMARY: 19 ok, 0 failed
- blocker_taxonomy: execution_pending_or_failed
1. 模块加载路径与 import 副作用兼容（spec_from_file_location 加载两个 runtime 脚本）

## End-to-End
- acceptance_target: test-pre-merge 工位 merge 本分支后执行同一组 pre-tests，验证丢弃式沙箱内行为一致
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T080930Z-usage-field-naming
- required_evidence: test-pre-merge 内 AT-001..AT-004 + unit wrapper 全绿
- blocker_taxonomy: execution_pending_or_failed
1. merge dev 分支 → 4 条 AT 命令在 pre 工位重跑全绿

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 改动为纯 usage 键名解析与 marker 写入，不触碰 daemon/网络/平台执行面；真实 ACP 工具（qoder）的 usage 形状已由 issue 原文实测取证，本地用 fake bridge 对象 + 临时 project 目录完整覆盖写入行为，无需额外实机执行。
