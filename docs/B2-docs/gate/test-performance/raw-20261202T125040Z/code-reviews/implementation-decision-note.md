# Implementation Decision Note — I-20261202T125040Z-A

- issue_id: I-20261202T125040Z-A

## Implementation Decision Note

- decision: 用 `tests/unit/run_cached.sh` 按「语料内容 + runtime 依赖 + bin 入口 + projection.lock + 环境指纹」缓存已验证的 stdout/rc，两个 CI_CORE 消费者共享；RED probe 仍用原始 run.sh 在变异副本执行。
- why_this: tdd-evidence 的 GREEN 语料检查与 test-runtime-unit 完全重复，Windows 单次约 6 分钟零判据增益。缓存让语料只执行一次，两个消费者各自仍断言完整 rc/SUMMARY，因此不删断言、不降覆盖率、不改 CI_CORE。
- alternatives_considered: 直接删 GREEN 断言（删断言，违反硬约束）；并行执行（Windows 资源竞争，060341Z 已有嵌套双跑超时教训）；只按语料内容缓存（runtime 变化会错误命中，破坏证据）。
- boundary_non_goals: 不改门禁语义、不改 CI_CORE 成员名单、不把失败翻译成通过、不缓存 RED probe。
- residual_risk: 缓存命中依赖指纹完整；若新的 runtime 依赖目录未纳入 key，可能错误命中——通过把整个 runtime 树纳入并配套回归测试缓解。缓存目录位于 gitignored 的 .freely，可用 FREELY_UNIT_NO_CACHE=1 失效。
- verification: 缓存语义 10/10；性能对比见 verify-perf.sh；全量 69 ok / 0 failed 见 AT-002。
