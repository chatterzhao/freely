# Candidates — raw-20261202T125040Z

## C-20261202T125040Z-A

- source: docs/B1-docs/raw-20261202T125040Z/brainstorms.md
- promoted_issue_path: docs/B2-docs/gate/test-performance/raw-20261202T125040Z/issues/I-20261202T125040Z-A.md
- decision: accept
- design_verdict: 性能问题（CI_CORE 内 unit 语料重复执行，无判据增益）
- anchor_refs:
  - `docs/system/workspace/scripts/tests/test-runtime-tdd-evidence.py:1-21`
  - `docs/system/workspace/scripts/tests/test-runtime-unit`
  - `docs/system/workspace/scripts/tests/unit/run.sh`
- acceptance_criteria:
  1. 两个消费者得到逐字节一致的已验证输出，语料只执行一次（缓存命中）。
  2. 缓存 key 含语料内容、runtime 依赖、bin 入口、projection.lock 与环境指纹；任一变化即 miss。
  3. `FREELY_UNIT_NO_CACHE=1` 绕过缓存；缓存可审计（持久化 stdout+rc）。
  4. CI_CORE 仍 69 成员，`bin/test-all --ci` 仍 69 ok / 0 failed，断言不删、失败不翻译成通过。
