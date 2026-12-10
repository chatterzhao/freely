# Pre-Tests: platform-adapter search-all 健壮性
- issue_id: I-20261210T112340Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 平台读取异常记 unknown，不崩溃
- acceptance_target: `search_all_platform_open_issue` 收到 error dict 时返回 platforms[platform]='unknown'
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: test-platform-adapter-search-all.py --only at001 输出 SUMMARY: 1 ok, 0 failed
- artifact_ref: docs/B2-docs/platform-sync/b0-broad-search/raw-20261210T112340Z/verification/test-evidence/red.log
- evidence_level: mock
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-search-all.py --only at001
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed（AttributeError: 'str' object has no attribute 'get'）
- actual_RED_output: RED: AT-001 AttributeError / AT-003 shutil 缺失（red.log）
- actual_output: SUMMARY: 3 ok, 0 failed（green.log）
- evidence_file: docs/B2-docs/platform-sync/b0-broad-search/raw-20261210T112340Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 注入返回 error dict 的 stub handler，断言不抛异常且记 unknown

### acceptance-2
- id: AT-002
- requirement: 正常结果归一化无回归
- acceptance_target: 正常 dict 列表仍生成 results 条目
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: --only at002 输出 SUMMARY: 1 ok, 0 failed
- artifact_ref: docs/B2-docs/platform-sync/b0-broad-search/raw-20261210T112340Z/verification/test-evidence/red.log
- evidence_level: mock
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-search-all.py --only at002
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 1 ok, 0 failed（既有行为，回归保护）
- actual_RED_output: RED: AT-001 AttributeError / AT-003 shutil 缺失（red.log）
- actual_output: SUMMARY: 3 ok, 0 failed（green.log）
- evidence_file: docs/B2-docs/platform-sync/b0-broad-search/raw-20261210T112340Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 回归断言；既有实现通过，RED 阶段预期 PASS

### acceptance-3
- id: AT-003
- requirement: shutil 可用
- acceptance_target: platform-adapter 模块含 shutil 属性
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: --only at003 输出 SUMMARY: 1 ok, 0 failed
- artifact_ref: docs/B2-docs/platform-sync/b0-broad-search/raw-20261210T112340Z/verification/test-evidence/red.log
- evidence_level: mock
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-search-all.py --only at003
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed（NameError: shutil）
- actual_RED_output: RED: AT-001 AttributeError / AT-003 shutil 缺失（red.log）
- actual_output: SUMMARY: 3 ok, 0 failed（green.log）
- evidence_file: docs/B2-docs/platform-sync/b0-broad-search/raw-20261210T112340Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 断言模块可见 shutil；未 import 时 RED

## Unit
- acceptance_target: 类型守卫与 import
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001, AT-003 绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 error dict 守卫
2. AT-003 shutil import

## Integration
- acceptance_target: 正常结果归一化无回归
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: AT-002 绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-002 正常 dict 结果

## End-to-End
- acceptance_target: test-pre-merge merge 后全量重跑绿
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T112340Z-platform-adapter-search-all
- required_evidence: 三条 AT 全绿
- blocker_taxonomy: execution_pending_or_failed
1. merge dev → 重跑

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯 Python 边界守卫，用 stub handler 覆盖异常路径，无需实机平台凭证。
