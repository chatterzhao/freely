# Implementation Decision Note — I-20261201T092635Z-A

- issue_id: I-20261201T092635Z-A

## Implementation Decision Note

- decision: bin/test-all 每个用例 TSTV 记录后，用 python3 汇总写 `.freely/run/test-all-timings.json`；SUMMARY 附近打印 Top-N 慢用例；新增 `--timings-report` 与上次对比。
- why_this: 逐用例计时已有但未持久化；落盘 + Top-N + 可选对比最小且不改断言。
- alternatives_considered: (1) 只打印不落盘——无法历史对比；(2) 引统计依赖——超 scope。
- boundary_non_goals: 不改 SUMMARY/verified subset 契约；不引入新依赖；不管跨分支集中汇聚。
- residual_risk: 大测试集 JSON 用 python3 汇总；若 python3 缺失则回退无产物（test-all 本身依赖 python3 跑 .py 用例）。
- verdict: pass