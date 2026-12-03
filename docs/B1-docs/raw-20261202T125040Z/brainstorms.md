# Brainstorms — raw-20261202T125040Z

## 0. 设计意图审计（先于方案）

- 外部锚点（原文）: `docs/CONSTITUTION.md` / `docs/LAWS.md` 门禁强度不得削弱；`docs/system/workspace/scripts/tests/test-runtime-tdd-evidence.py:1-21` 明确 RED→GREEN 判据不能删；060341Z/130058Z 收口实证全量 `bin/test-all --ci` 在 Windows 单次约 12-15 分钟，`pr-merge`/`wt-close` 各约 10 分钟。
- 判定：性能问题——同一 unit 语料（43 个 t-*.sh）在 CI_CORE 内被 `test-runtime-unit` 与 `test-runtime-tdd-evidence.py` 各跑一次，第二次无新增判据。
- 冲突：无。不删断言、不改 CI_CORE 成员名单、不放宽门禁、不把失败翻译成通过。
- 影响面：新增内容键控缓存入口；两个消费者改走该入口；各自仍做完整 rc/SUMMARY 断言。

## 根因

GOAL §1.3 第 5 点点名的重复套件：tdd-evidence 的 "unit runner discovers and passes every test" 与 test-runtime-unit 跑同一套语料。Windows 上每轮约 6 分钟，重复执行零判据增益。

## 方案

- A（采用）：新增 `tests/unit/run_cached.sh`，按语料内容 + runtime 依赖 + 环境指纹缓存已验证的 stdout/rc；两个消费者共享，首个真实执行，后续重放；每个消费者仍断言完整 rc/SUMMARY。缓存可审计、可失效（`FREELY_UNIT_NO_CACHE=1`）。
- B（否决）：直接删掉 tdd-evidence 的 GREEN 断言——删除断言，违反硬约束。
- C（否决）：并行跑两个消费者——Windows 资源竞争，060341Z 已有嵌套双跑超时教训。
- D（否决）：缓存跨 HEAD 复用而不含 runtime 指纹——runtime 变化会错误命中，破坏证据强度。

## 决策

采用 A；缓存 key 必须同时包含语料、runtime 树、bin 入口、projection.lock 与环境指纹；RED probe 仍用原始 run.sh 在变异副本上执行，绝不缓存（它是判据）。
