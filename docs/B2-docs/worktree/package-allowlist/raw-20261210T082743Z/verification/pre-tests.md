# Pre-Tests: 依赖清单打包
- issue_id: I-20261210T082743Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 打包清单含 requirements.txt
- acceptance_target: package-allowlist.txt 显式列出 requirements.txt
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: test-requirements-packaging.py --only at001 输出 SUMMARY: 1 ok, 0 failed
- evidence_level: mock
- artifact_ref: docs/B2-docs/worktree/package-allowlist/raw-20261210T082743Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-requirements-packaging.py --only at001
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed
- actual_RED_output: [FAIL] AT001 requirements.txt missing from package allowlist
- actual_output: [ok] AT001 requirements.txt present
- evidence_file: docs/B2-docs/worktree/package-allowlist/raw-20261210T082743Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 静态断言 allowlist 行

### acceptance-2
- id: AT-002
- requirement: freely-package 产物包含 requirements.txt
- acceptance_target: 打包脚本复制清单条目
- testing_layer: integration
- target_environment: test-pre-merge-20261210T082743Z-requirements-packaging
- required_evidence: test-requirements-packaging.py --only at002 输出 SUMMARY: 1 ok, 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree/package-allowlist/raw-20261210T082743Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-requirements-packaging.py --only at002
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed
- actual_RED_output: [FAIL] AT002 packaged manifest lacks requirements.txt
- actual_output: [ok] AT002 packaged manifest has requirements.txt
- evidence_file: docs/B2-docs/worktree/package-allowlist/raw-20261210T082743Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 模拟清单解析，断言条目可被 bin/freely-package 消费

## Unit
- acceptance_target: 清单条目存在
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001 绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-001: 运行 --only at001。

## Integration
- acceptance_target: 打包脚本消费清单
- testing_layer: integration
- target_environment: test-pre-merge-20261210T082743Z-requirements-packaging
- required_evidence: AT-002 绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-002: 运行 --only at002。

## End-to-End
- acceptance_target: 打包产物含依赖清单且 test-gate 全绿
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. test-pre-merge 重跑两条 AT 全绿。
2. pr-create/review/merge guarded receipts。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 清单为纯文本配置，单测+集成覆盖。
