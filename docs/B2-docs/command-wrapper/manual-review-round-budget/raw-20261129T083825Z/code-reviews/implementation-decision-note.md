# Implementation Decision Note — I-20261129T083825Z-A

- issue_id: I-20261129T083825Z-A

## Implementation Decision Note

- decision: `_review_round` 递增与 MAX_ROUNDS 检查仅在 `_acp_available==1` 时生效；保存 review-session.env 仅在 `_acp_used!=0` 时执行。
- why_this: 轮次预算是 ACP 独立 reviewer 的概念；manual review 不应触碰会话状态。加守卫最小且保留 ACP 升级保护。
- alternatives_considered: (1) 移除 ROUND 门禁——丢失 ACP 分歧升级；(2) manual 独立计数器——第二套预算，复杂。
- boundary_non_goals: 不改 ACP 升级阈值；不引入 manual 预算。
- residual_risk: 若未来 manual 需要节流，应另立机制。
- verdict: pass
