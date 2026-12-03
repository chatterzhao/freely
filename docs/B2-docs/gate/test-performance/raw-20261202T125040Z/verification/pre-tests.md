# Pre-Tests — I-20261202T125040Z-A
- issue_id: I-20261202T125040Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 缓存语义——语料只执行一次、第二个消费者得到逐字节一致的已验证输出；内容/依赖/环境变化即 miss；NO_CACHE 绕过；审计落盘
- testing_layer: integration
- target_environment: test-pre-merge-20261202T125040Z-test-perf
- test_command: python3 docs/system/workspace/scripts/tests/test-unit-cache.py
- expected_output: "SUMMARY: 10 ok, 0 failed"
- expected_RED_output: 实现前无缓存入口，测试找不到 run_cached.sh，rc=1
- actual_RED_output: 基线测量——CI_CORE 内 unit 语料被 test-runtime-unit 与 test-runtime-tdd-evidence.py 各跑一次，Windows 单次约 6 分钟
- actual_output: "SUMMARY: 10 ok, 0 failed；语料只执行一次、第二消费者逐字节一致；语料/环境/runtime 依赖变化即 miss；NO_CACHE 绕过"
- red-green-status: green
- status: pass
- evidence_file: docs/B2-docs/gate/test-performance/raw-20261202T125040Z/verification/test-evidence/AT-001-cache.log
- promotion_gate: develop_merge

### acceptance-2
- id: AT-002
- requirement: 证据强度不降——`bin/test-all --ci` 仍 69 ok / 0 failed，CI_CORE 69 成员不变
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261202T125040Z-test-perf
- test_command: bash bin/test-all --ci
- expected_output: "SUMMARY: 69 ok, 0 failed, known-broken=599"
- expected_RED_output: 断言被删或成员数变化
- actual_RED_output: 未采集（基线已知 69 ok）
- actual_output: "SUMMARY: 69 ok, 0 failed, known-broken=601；test-gate completed / TEST_EXIT_CODE=0；CI_CORE 仍 69 成员，断言未删（HEAD/SHA 绑定见 test-gate.env）"
- red-green-status: green
- status: pass
- evidence_file: docs/B2-docs/gate/test-performance/raw-20261202T125040Z/verification/test-evidence/AT-002-full.log
- promotion_gate: develop_merge

### acceptance-3
- id: AT-003
- requirement: 优化前后同判据对比耗时，第二个消费者显著加速且结果一致
- testing_layer: integration
- target_environment: test-pre-merge-20261202T125040Z-test-perf
- test_command: bash verify-perf.sh
- expected_output: COLD/WARM 对比，rc=0/0，WARM 显著小于 COLD
- expected_RED_output: 无缓存时两者耗时相当
- actual_RED_output: 未采集
- actual_output: "COLD=307s WARM=31s SAVED=276s；OUTPUT_IDENTICAL=yes；tdd-evidence 21 ok/0 failed；RC=0/0/0"
- red-green-status: green
- status: pass
- evidence_file: docs/B2-docs/gate/test-performance/raw-20261202T125040Z/verification/test-evidence/AT-003-speedup.log
- promotion_gate: develop_merge
