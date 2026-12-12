# Implementation Decision Note: I-20261210T083121Z-A
- issue_id: I-20261210T083121Z-A
- verdict: pass

## decision
- decision: 先算 dst=$OUTPUT/$line，直接写占位到 dst，删 cp 与 src 写入。

## why_this
- why_this: 打包不得修改自己的输入源码树；占位含机器绝对路径不应留源码。

## alternatives_considered
- alternatives_considered: 打包后清理源码 .freely（竞态、脆弱，否决）；直接写产物（采纳）。

## boundary_non_goals
- boundary_non_goals: 不改 runtime 生成真源；不放宽 allowlist。

## residual_risk
- residual_risk: 无。
