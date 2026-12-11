# Implementation Decision Note: I-20261211T101019Z-A
- issue_id: I-20261211T101019Z-A
- verdict: pass

## decision
- decision: 引入 _gate_base，dirty/ff 失败时指向 refs/remotes/origin/$base，三处 gate range 使用 _gate_base。

## why_this
- why_this: 本地 ref 过期会把他人合并误报为 foreign raw。

## alternatives_considered
- alternatives_considered: 强制 ff 覆盖 dirty develop（丢弃他人工作，否决）；切 gate 基线（采纳）。

## boundary_non_goals
- boundary_non_goals: 不放宽门禁；不 update-ref 改 checked-out 分支。

## residual_risk
- residual_risk: origin ref 在 fetch 失败时仍用本地 ref 并告警，行为不变。
