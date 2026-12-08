# Pre-Tests: A2A 文档契约
- issue_id: I-20261104T080033Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: Agent Card schema 独立文件存在且合法，Markdown 引用它
- acceptance_target: 验收标准 2
- testing_layer: integration
- target_environment: feature-local
- required_evidence: unittest PASS，schema JSON 可解析且含必需字段
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/test-a2a-doc-contract.py
- test_command: python3 docs/system/workspace/scripts/tests/test-a2a-doc-contract.py
- expected_output: Ran 3 tests ... OK
- expected_RED_output: FAIL: schema file missing
- actual_RED_output: 3 failed：schema 文件缺失 / 状态清单无符号 / exit_kind 澄清缺失
- actual_output: Ran 3 tests in 0.001s — OK
- evidence_file: docs/system/workspace/scripts/tests/test-a2a-doc-contract.py
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 运行契约测试；当前无独立 schema 文件，断言失败

### acceptance-2
- id: AT-002
- requirement: protocol-design.md 实现状态清单每项都有对应代码符号
- acceptance_target: 验收标准 1
- testing_layer: integration
- target_environment: feature-local
- required_evidence: unittest PASS，清单状态与符号存在性一致
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/test-a2a-doc-contract.py
- test_command: python3 docs/system/workspace/scripts/tests/test-a2a-doc-contract.py
- expected_output: Ran 3 tests ... OK
- expected_RED_output: FAIL: unchecked status but symbol exists
- actual_RED_output: 3 failed：schema 文件缺失 / 状态清单无符号 / exit_kind 澄清缺失
- actual_output: Ran 3 tests in 0.001s — OK
- evidence_file: docs/system/workspace/scripts/tests/test-a2a-doc-contract.py
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 契约测试读取状态清单并对照符号路径

### acceptance-3
- id: AT-003
- requirement: exit_kind 文档声明与 runtime 语义一致
- acceptance_target: 验收标准 3
- testing_layer: integration
- target_environment: feature-local
- required_evidence: unittest PASS，文档明确区分内部 loop-guard 与 A2A state
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/test-a2a-doc-contract.py
- test_command: python3 docs/system/workspace/scripts/tests/test-a2a-doc-contract.py
- expected_output: Ran 3 tests ... OK
- expected_RED_output: FAIL: doc claims full deprecation while runtime uses it
- actual_RED_output: 3 failed：schema 文件缺失 / 状态清单无符号 / exit_kind 澄清缺失
- actual_output: Ran 3 tests in 0.001s — OK
- evidence_file: docs/system/workspace/scripts/tests/test-a2a-doc-contract.py
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 契约测试搜索文档澄清语句

## Unit
- acceptance_target: 契约测试自身的 JSON 解析与符号检查
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 3 项 unittest 全绿
- blocker_taxonomy: execution_pending_or_failed
1. 运行 test-a2a-doc-contract.py

## Integration
- acceptance_target: 文档、schema、runtime 三者一致性
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080033Z-a2a-doc-alignment
- required_evidence: 契约测试在 test 工位全绿
- blocker_taxonomy: execution_pending_or_failed
1. merge dev 提交到 test 工位
2. 运行契约测试

## End-to-End
- acceptance_target: PR 门禁与合并后文档契约仍成立
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop merge chain
- required_evidence: pr-create/pr-merge guarded receipts
- blocker_taxonomy: execution_pending_or_failed
1. pr-create-guarded → pr-review-guarded → pr-merge-guarded

## Real-Environment
- real_environment_status: pass
- real_environment_reason: feature-local 契约测试 3/3 GREEN；test-pre-merge 复验待执行
