# Implementation Decision Note — I-20261202T060341Z-A

- issue_id: I-20261202T060341Z-A

## Implementation Decision Note

- decision: 在 `bin/test-all` 的执行循环里，仅对 `test-ci-machine-independence.py` 设置 `FREELY_AT_NESTED=1`，让它走已有的递归保护分支。
- why_this: 顶层 `test-all --ci` 本身就是对该 AT 所断言的“whole verified subset green”的验证；再嵌套一次不增加判据，只在 Windows 上把 CI_CORE 跑两遍并放大超时/竞态。
- alternatives_considered: 删除或移出 CI_CORE（违反 S8）；独立慢 lane（增加维护面且无新判据）。
- boundary_non_goals: 不改测试脚本断言、不改 CI_CORE 名单、不改其他用例超时。
- residual_risk: clean-PATH 下的全量复验从 CI_CORE 顶层移到独立 lane（已显式接受）；POSIX/macOS 车道未在 Windows 真机复跑，依赖 develop 合并后的 followthrough 门禁；`_prune_logs_by_count` 改用 native Python `glob/os.remove`，依赖 `cygpath` 做路径转换，POSIX 上保持原路径语义。
- verification: test-pre-merge HEAD `f17294fb4`（独立评审 F1 修复后重跑），`bin/test-all --ci` = 69 ok / 0 failed / known-broken=599，test-gate completed rc=0（2026-12-02T11:03:21Z，EVIDENCE_SHA256=8a9b08c1...）；合并了 054157Z 的 Windows 路径/锁修复，并追加 harness /tmp 沙箱与 `_prune_logs_by_count` native-Python 实现（全量环境下 bash ls/rm 管道静默 no-op）。
- accepted_coverage_tradeoff: 顶层 CI_CORE 走 `FREELY_AT_NESTED=1`，原 B2「clean PATH 下再次跑完整 verifed subset」在 CI 路径不再执行；B1（clean PATH 下 contract 13 ok）与 B3（负向对照）仍保留，机器独立性的核心判据未失效。顶层 `test-all --ci` 在非 clean PATH 下验证全量子集；需要 clean-PATH 全量复验时，脱离 `test-all` 单独运行 `test-ci-machine-independence.py`（独立 lane，非 CI_CORE）。该覆盖损失经独立评审后明确接受。
