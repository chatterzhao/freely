# Implementation Decision Note: I-20261210T102534Z-A
- issue_id: I-20261210T102534Z-A
- verdict: pass

## decision
- decision: 截断时 print WARNING 到 stderr，含丢弃行数；rc 保持 0。

## why_this
- why_this: 尾部通常是修复方向/复现/关联，静默丢弃误导操作者。

## alternatives_considered
- alternatives_considered: 取消硬上限（另一 raw 边界，否决）；加告警（采纳）。

## boundary_non_goals
- boundary_non_goals: 不改 rc、不改截断行为。

## residual_risk
- residual_risk: 告警可能被 CI 忽略，但本地操作者可见；完整正文保留在本地 issue.md。
