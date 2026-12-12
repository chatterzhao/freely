# Implementation Decision Note: I-20261210T082656Z-A
- issue_id: I-20261210T082656Z-A
- verdict: pass

## decision
- decision: 提示块加 show-ref 本地存在性判断，远端-only 给平台侧指引。

## why_this
- why_this: 远端 master 无法本地 rename，旧提示必然失败。

## alternatives_considered
- alternatives_considered: 加 --allow-legacy-remote-branches 开关（另一 raw 边界，否决）；修提示（采纳）。

## boundary_non_goals
- boundary_non_goals: 不放宽分支门禁。

## residual_risk
- residual_risk: 远端 master 仍需平台侧处理，提示已说明。
