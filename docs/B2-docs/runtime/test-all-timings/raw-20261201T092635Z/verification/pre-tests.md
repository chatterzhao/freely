# Pre-Tests: test-all 逐用例耗时统计
- issue_id: I-20261201T092635Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: 两次 --ci 产 timings 文件且含全部用例
- acceptance_target: 两连续运行各产 .freely/run/test-all-timings.json 且 tests 条数等于 selected 数
- testing_layer: integration
- target_environment: test-pre-merge-20261201T092635Z-test-all-timings
- required_evidence: timings 文件存在，tests 数组长度 == verified subset 数
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/test-all-timings/raw-20261201T092635Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-test-all-timings.py at-001
- expected_output: PASS at-001: timings file written with all cases
- expected_RED_output: FAIL at-001: timings file missing / wrong
- actual_RED_output: FAIL at-001: timings file missing
- actual_output: PASS at-001: timings file written with all cases (4)
- evidence_file: docs/B2-docs/runtime/test-all-timings/raw-20261201T092635Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前 bin/test-all 不写 timings JSON，脚本读文件失败

### acceptance-AT-002
- id: AT-002
- requirement: SUMMARY/verified subset 契约不变且输出 Top-N
- acceptance_target: 输出仍含 `[test-all] verified subset` 与 `SUMMARY:`；含 slow tests 段
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261201T092635Z-test-all-timings
- required_evidence: 捕获 stdout 含契约行与 `[test-all] slow tests`
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/test-all-timings/raw-20261201T092635Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-test-all-timings.py at-002
- expected_output: PASS at-002: SUMMARY contract intact and slow tests printed
- expected_RED_output: FAIL at-002: contract/slow-tests missing
- actual_RED_output: FAIL at-002: contract/slow-tests missing (slow=False)
- actual_output: PASS at-002: SUMMARY contract intact and slow tests printed
- evidence_file: docs/B2-docs/runtime/test-all-timings/raw-20261201T092635Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 修复前无 slow tests 段（SUMMARY 行本身已有，本断言主要看 slow tests + 契约共存）

## Unit
- acceptance_target: 计时记录与 Top-N 输出逻辑
- testing_layer: unit
- target_environment: test-pre-merge-20261201T092635Z-test-all-timings
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-test-all-timings.py at-001`（证据 at-001.log）。

## Integration
- acceptance_target: 契约不破坏 + 慢用例可见
- testing_layer: integration
- target_environment: test-pre-merge-20261201T092635Z-test-all-timings
- required_evidence: AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-test-all-timings.py at-002`（证据 at-002.log）。

## End-to-End
- acceptance_target: 真实慢/快 mock 用例跑出不破坏契约的排名
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261201T092635Z-test-all-timings → develop merge chain
- required_evidence: AT-002 通过 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 AT-002 覆盖（真实 subprocess 跑 bin/test-all workspace tree 下的临时慢/快脚本）。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 bash 子进程执行 bin/test-all 与真实文件系统