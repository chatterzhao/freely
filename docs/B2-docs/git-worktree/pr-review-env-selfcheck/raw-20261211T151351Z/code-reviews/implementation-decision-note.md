# Implementation Decision Note: I-20261211T151351Z-A
- issue_id: I-20261211T151351Z-A
- verdict: pass

## decision
- decision: 入口加 show-ref 与 ROOT_DIR 回退守卫；diff 为空即阻断。

## why_this
- why_this: 静默回退导致空 diff 也可能出 pass。

## alternatives_considered
- alternatives_considered: 自动还原（属另一 raw 边界，否决）；fail-closed 守卫（采纳）。

## boundary_non_goals
- boundary_non_goals: 不放宽 pass 判定；不动还原原语。

## residual_risk
- residual_risk: 换设备需先手动 restore-work，错误提示已给出命令。
