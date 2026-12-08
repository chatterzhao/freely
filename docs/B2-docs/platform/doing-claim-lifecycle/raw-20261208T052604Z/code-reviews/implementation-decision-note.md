# Implementation Decision Note — I-20261208T052604Z-A

- issue_id: I-20261208T052604Z-A

## Implementation Decision Note

- decision: 在 `wt_claim_decision` 三条漏退出码的 return 后补齐二元组（resume→0、acquired→0、degraded→1），使六条路径全部满足 `-> tuple[dict, int]` 声明与 docstring 契约；新增回归测试 `test-wt-claim-decision-exit-code.py` 并接入 bin/test-all。
- why_this: 契约已声明返回 `(result, exit_code)`，且 `:2594` 强制 unpack 2；三分支漏退出码导致 resume/acquired/degraded 三正常路径均抛 `ValueError: too many values to unpack`，退出码不可靠、stderr 噪声大。补齐是唯一与既有权真相一致的最小修法。
- alternatives_considered: 改 `__main__` 按 decision 映射退出码、函数只返回 dict——否决：推翻 tuple 契约与 docstring，需同步其它调用方，回归面大，收益为负。
- boundary_non_goals: 不改 doing_status/claim_doing 实现；不改 holders/local_owned/claimed 三条 exit=3 路径；不加 waiver。
- residual_risk: 回归测试仅以 stub 覆盖 resume/acquired/degraded；holders/claimed 需真实平台读写，由其既有测试（test-wt-create-claim-exit.py / test-doing-status-readonly.py）与真实 wt-create 流程兜底。degraded 语义为「债不是事实」，退出码 1 仍在 wt-create 中被记为 sync-debt 且不阻塞建工位，行为不变。