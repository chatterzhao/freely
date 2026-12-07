# Implementation Decision Note — I-20261205T103841Z-A

- issue_id: I-20261205T103841Z-A

## Implementation Decision Note

- decision: `_fingerprint` 追加 python3 解释器真实路径、PATH 的 sha256、环境体积摘要；CACHE_VERSION 升 v2；新增换解释器 miss 的回归测试。
- why_this: 缓存按「内容+依赖+环境」承诺，但环境只覆盖 4 变量；补解释器/PATH/环境体积即让坏环境失败不再被重放到正确环境，最小且不放宽断言。
- alternatives_considered: (1) 失败结果不落缓存——改变缓存语义且不覆盖成功结果错误重放；(2) 强制 NO_CACHE——放弃缓存收益。
- boundary_non_goals: 不动消费者断言、不跳过 CI_CORE、保留 FREELY_UNIT_NO_CACHE。
- residual_risk: 其它影响子进程的环境变量（如 LD_LIBRARY_PATH）暂未纳入，后续可扩展。
- verdict: pass
