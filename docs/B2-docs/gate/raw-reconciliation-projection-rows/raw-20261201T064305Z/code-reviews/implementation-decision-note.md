# Implementation Decision Note — I-20261201T064305Z-A

- issue_id: I-20261201T064305Z-A

## Implementation Decision Note

- decision: raw_reconciliation.py 增 `_PHASE_STATE_ROW`、`_CANONICAL_ROW` 正则，`_body` 与 `_UPDATED_ROW` 一并用统一占位符替换；反转 test-updated-row-reconciliation.py 旧断言；新增回归测试。
- why_this: phase_state/canonical 表行是 frontmatter 投影，本地表不随 promotion 重写，严格比较产生假漂移；真实生命周期分歧由独立 state 字段承载。
- alternatives_considered: (1) promotion 重写本地表——多处写路径，影响面大；(2) 忽略整个元数据表——过宽，弱化其它行严格比较。
- boundary_non_goals: 不改 state 字段语义；不重写本地表；不弱化 created/其它行严格比较。
- residual_risk: 若未来把 phase_state 更细粒度语义纳入 body 之外维度，需重审。
- verdict: pass