# Implementation Decision Note: I-20261210T082831Z-A
- issue_id: I-20261210T082831Z-A
- verdict: pass

## decision
- decision: `_init_acp_tool_setup` 移出 adapter==acp 守卫，无条件执行；SDK 预检保持 ACP-only。

## why_this
- why_this: 默认 adapter=direct 导致 ACP 能力探测不可达，FREELY_ACP_*_BIN 全空。

## alternatives_considered
- alternatives_considered: 改默认 adapter 为 acp（改变选路语义，否决）；解耦探测（采纳）。

## boundary_non_goals
- boundary_non_goals: 不改 adapter policy；不改 registry；不改 SDK 预检条件。

## residual_risk
- residual_risk: 显式 direct 用户也会做二进制探测（best-effort，不下载失败即 warn），不影响功能。
