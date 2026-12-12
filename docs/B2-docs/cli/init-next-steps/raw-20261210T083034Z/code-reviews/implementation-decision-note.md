# Implementation Decision Note: I-20261210T083034Z-A
- issue_id: I-20261210T083034Z-A
- verdict: pass

## decision
- decision: 下一步框第 1 步由 3 行压为 2 行，移除已完成的确认提示，指向 config.toml.example 模板。

## why_this
- why_this: 提示要求用户确认已完成动作，且行数门禁已超预算。

## alternatives_considered
- alternatives_considered: 保留确认但改文案（仍冗余，否决）；删行并指向模板（采纳）。

## boundary_non_goals
- boundary_non_goals: 不改平台探测；不提高行数预算。

## residual_risk
- residual_risk: 极少数无 git remote 的项目需手动填写平台，config.toml.example 已提供模板。
