# Pre-Tests: freely-package 打包缓存清理的 MSYS 大环境健壮性

- issue_id: I-20261205T094556Z-A

## Acceptance Items

### acceptance-AT-101
- id: AT-101
- requirement: 修复前，大环境变量下打包卫生断言为 RED（产物残留 __pycache__）
- acceptance_target: `test-obs-ops-backlog.py` 的 `package output contains no __pycache__ or *.bak.py` 在注入超长环境变量时失败
- testing_layer: integration
- target_environment: fix-raw-20261205T094556Z-msys-exec-env-size
- required_evidence: RED 日志包含 `SUMMARY: 10 ok, 1 failed` 且失败项为该卫生断言
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/verification/test-evidence/AT-101.log
- test_command: BIG_ENV=$(python3 -c "print('x'*100000)") python3 docs/system/workspace/scripts/tests/test-obs-ops-backlog.py
- expected_output: SUMMARY: 10 ok, 1 failed（package output contains no __pycache__ or *.bak.py）
- expected_RED_output: 修复前失败（本项即 RED 证据）
- actual_RED_output: 修复前失败；修复后本项由 AT-102 记录
- actual_output: SUMMARY: 10 ok, 1 failed；package output contains no __pycache__ or *.bak.py
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/verification/test-evidence/AT-101.log
- red-green-status: red
- status: passed
- red_how: 注入超长环境变量后 MSYS `find -exec ... +` 报 environment is too large，错误被吞导致脏包
- task_refs: T2
- case_design: 同一套测试在修复前/后运行，区别仅在环境变量大小

### acceptance-AT-102
- id: AT-102
- requirement: 修复后，大环境变量下打包卫生断言为 GREEN
- acceptance_target: 同一套测试在注入超长环境变量时 11 ok / 0 failed
- testing_layer: integration
- target_environment: fix-raw-20261205T094556Z-msys-exec-env-size
- required_evidence: GREEN 日志 11 ok / 0 failed；产物无缓存
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/verification/test-evidence/AT-102.log
- test_command: BIG_ENV=$(python3 -c "print('x'*100000)") python3 docs/system/workspace/scripts/tests/test-obs-ops-backlog.py
- expected_output: SUMMARY: 11 ok, 0 failed
- expected_RED_output: AT-101 的 10 ok / 1 failed
- actual_RED_output: 见 AT-101
- actual_output: SUMMARY: 11 ok, 0 failed；package output contains no __pycache__ or *.bak.py
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/verification/test-evidence/AT-102.log
- red-green-status: green
- status: passed
- red_how: 同一命令在修复前失败
- task_refs: T3,T4
- case_design: RED→GREEN 同一判据

### acceptance-AT-103
- id: AT-103
- requirement: 清理失败不再静默吞掉
- acceptance_target: 删除命令失败时打包返回非零并打印错误
- testing_layer: unit
- target_environment: fix-raw-20261205T094556Z-msys-exec-env-size
- required_evidence: 源码不再用 `2>/dev/null || true` 吞掉清理失败；定向断言通过
- evidence_level: unit
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/verification/test-evidence/AT-103.log
- test_command: python3 docs/system/workspace/scripts/tests/test-obs-ops-backlog.py
- expected_output: SUMMARY: 11 ok, 0 failed
- expected_RED_output: 失败被吞，测试红色
- actual_RED_output: AT-101
- actual_output: SUMMARY: 11 ok, 0 failed；bin/freely-package 不再吞掉清理失败，readback 见源码 while/rm -rf 分支
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/verification/test-evidence/AT-103.log
- red-green-status: green
- status: passed
- red_how: 源码查看与卫生断言
- task_refs: T3
- case_design: 源码 readback + 卫生断言

### acceptance-AT-201
- id: AT-201
- requirement: 最小环境无退化
- acceptance_target: 不带大环境变量时卫生测试仍全绿
- testing_layer: integration
- target_environment: test-pre-merge-20261205T094556Z-msys-exec-env-size
- required_evidence: 全量 `bin/test-all --ci` 的 SUMMARY 与 105048Z 基线一致
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/verification/test-evidence/AT-201.log
- test_command: bash bin/test-all --ci
- expected_output: SUMMARY: 全绿（当前 CI_CORE 71 ok）
- expected_RED_output: 任一新增失败
- actual_RED_output: 首轮 70 ok/1 failed 为负荷下跨进程超时偶发，单测与 develop 基线复验 17 ok/0 failed；重跑后消失
- actual_output: SUMMARY: 71 ok, 0 failed, known-broken=602
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/verification/test-evidence/AT-201.log
- red-green-status: green
- status: passed
- red_how: 最小环境基线 11 ok / 0 failed
- task_refs: T5
- case_design: 测试工位全量回归

## Unit

- acceptance_target: 清理失败可见与卫生断言
- testing_layer: unit
- target_environment: fix-raw-20261205T094556Z-msys-exec-env-size
- required_evidence: AT-103
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-obs-ops-backlog.py`

## Integration

- acceptance_target: 大环境 RED→GREEN
- testing_layer: integration
- target_environment: fix-raw-20261205T094556Z-msys-exec-env-size
- required_evidence: AT-101 / AT-102
- blocker_taxonomy: execution_pending_or_failed
1. 见 AT-101/AT-102 的 test_command

## End-to-End

- acceptance_target: 打包产物卫生
- testing_layer: end-to-end
- target_environment: fix-raw-20261205T094556Z-msys-exec-env-size
- required_evidence: AT-102 的卫生断言
- blocker_taxonomy: execution_pending_or_failed
1. 见 AT-102

## Real-Environment

- real_environment_status: pending
- real_environment_reason: 待测试工位全量证据
