# Implementation Decision Note: I-20261211T144856Z-A
- issue_id: I-20261211T144856Z-A
- verdict: pass

## decision
- decision: plan_platform_updates 接受 primary_platform/intake_platforms，仅 primary 进入 actions；intake 记 observe_only。

## why_this
- why_this: aggregate_results 已有 role mode，plan 缺位导致 gitee-primary 仓库被只读 github 阻断。

## alternatives_considered
- alternatives_considered: 改 remote 配置（违背用户策略，否决）；env 收窄平台（平台覆盖校验拒绝，否决）；角色对齐（采纳）。

## boundary_non_goals
- boundary_non_goals: 不改 platform coverage 校验；不改 remote 配置；不改 aggregate_results。

## residual_risk
- residual_risk: 无 roles 的遗留项目仍走 legacy 全平台门禁，符合预期。
