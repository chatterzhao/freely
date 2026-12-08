# Pre-Tests — I-20261206T055410Z-A
- issue_id: I-20261206T055410Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- red-green-status: green
- status: pass
- requirement: RED probe 使用 prefix filter 只跑注入的单个失败测试，fail-closed 断言不弱化
- testing_layer: Unit（静态契约断言，不重放语料库）
- target_environment: local worktree（Python 3.13 + Windows/MSYS）
- test_command: python3 docs/system/workspace/scripts/tests/test-tdd-probe-filter.py
- expected_output: SUMMARY: 7 ok, 0 failed
- expected_RED_output: SUMMARY: 6 ok, 1 failed（唯一失败为 zz-probe filter 断言）
- actual_RED_output: SUMMARY: 6 ok, 1 failed（AT-001-RED.log）
- actual_output: SUMMARY: 7 ok, 0 failed（AT-001.log）
- evidence_file: docs/B2-docs/gate/test-performance/raw-20261206T055410Z/verification/test-evidence/AT-001.log
- promotion_gate: RED→GREEN 同一套回归测试证据绑定 HEAD

## 证据边界

端到端 `test-runtime-tdd-evidence.py` 的第一段 GREEN corpus（43 个测试 × python 冷启动）在本机仍 >10 分钟，属 raw-20261202T125040Z 已覆盖的独立性能问题；本 raw 仅修复第二段 RED probe（44→1）。端到端全量绿待本机 python 启动恢复正常后验证，不以此回归测试替代。
