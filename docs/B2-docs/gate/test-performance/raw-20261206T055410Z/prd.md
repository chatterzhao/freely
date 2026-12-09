# PRD — I-20261206T055410Z-A

## Goal

让 `test-runtime-tdd-evidence.py` 的 RED probe 以最小成本验证「unit runner 能变红」，不再因重放整个 unit 语料库而在慢环境稳定超时，从而解除对全量绿证据与 PR 收口的阻塞。

## 非目标

- 不修 test-runtime-tdd-evidence.py 第一段 GREEN corpus 的慢（raw-20261202T125040Z 覆盖）。
- 不改 run.sh 的 filter 语义。
- 不降低任何门禁断言或 CI_CORE 覆盖。

## 实现方案

1. `test-runtime-tdd-evidence.py:runner_checks()` 的 probe subprocess 调用末尾加 `"zz-probe"` 前缀参数。
2. 同步更新头部注释，说明与 125040Z 的分工（第一轮缓存、第二轮 filter 缩到 1 个测试）。
3. 新增 `test-tdd-probe-filter.py`，以静态契约断言钉住：run.sh 有 prefix filter、probe 调用带 filter、fail-closed 断言完整。
4. `bin/test-all` 的 CORE 与 CI_CORE 都注册新测试。

## Dev-Loop Handoff

- RED：旧代码上 `test-tdd-probe-filter.py` 6 ok / 1 failed。
- GREEN：修复后 7 ok / 0 failed。
- 实测 filter 只跑 1 个测试且变红语义等价。
- 全量端到端：待本机 python 启动恢复正常后验证（环境限制，见 pre-tests.md 证据边界）。
