# PRD — I-20261202T125040Z-A

## Goal
消除 CI_CORE 内 unit 语料的重复执行，在不降低证据强度的前提下缩短全量门禁耗时。

## Scope
- 新增 `tests/unit/run_cached.sh`：内容 + 依赖 + 环境键控的 stdout/rc 缓存。
- `test-runtime-unit` 与 `test-runtime-tdd-evidence.py` 的 GREEN 语料检查改走缓存入口；各自仍做完整 rc/SUMMARY 断言。
- RED probe 仍用原始 `run.sh`，不缓存。
- 新增 `test-unit-cache.py`（缓存语义回归）与性能对比验证。

## Non-goals
- 不改 CI_CORE 成员名单与断言；不改门禁语义；不引入并行执行（Windows 资源竞争）。

## Acceptance
见 `verification/pre-tests.md` AT-001/AT-002/AT-003。
