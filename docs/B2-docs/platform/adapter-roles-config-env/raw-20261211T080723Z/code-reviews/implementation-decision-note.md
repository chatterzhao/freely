# Implementation Decision Note: I-20261211T080723Z-A
- issue_id: I-20261211T080723Z-A
- verdict: pass

## decision
- decision: 三处 role 消费点（_issue_write_targets / _claim_platforms / pr_open_check）改用 role_env_with_config()；raw-reconciliation-gate 以 config.toml 为角色基线、env 显式覆盖。

## why_this
- why_this: 同文件已有 role_env_with_config() 且被 guarded_pr_update 使用；其余入口只读 os.environ 造成半角色状态，intake 抖动阻塞生命周期。

## alternatives_considered
- alternatives_considered: 改调用方全部 export 角色（改动面大、易遗漏，否决）；在 resolve_roles 内直接读 config（破坏纯函数语义，否决）；复用既有 helper（采纳）。

## boundary_non_goals
- boundary_non_goals: 不改 raw-20261207T072749Z 角色语义；不放宽任何门禁；primary 不可用仍 fail-closed。

## residual_risk
- residual_risk: config 与 env 同时配置时 env 显式覆盖，已由 role_env_with_config 固定优先级并测试覆盖。
