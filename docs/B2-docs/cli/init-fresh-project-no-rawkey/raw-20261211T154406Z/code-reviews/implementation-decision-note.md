# Implementation Decision Note: I-20261211T154406Z-A
- issue_id: I-20261211T154406Z-A
- verdict: pass

## decision
- decision: tooling-sync 在无 raw_key 目标时以 log_info 跳过 worker 绑定，继续执行 hook 同步与 config 加载；worker-launch 守卫不变。

## why_this
- why_this: 全新项目 init 无 worktree/raw_key，绑定没有意义却把 bootstrap 卡死。

## alternatives_considered
- alternatives_considered: 用项目路径 hash 伪造 raw_key（污染 agent_working，否决）；放宽 worker-launch 守卫（削弱委派门禁，否决）；上下文区分（采纳）。

## boundary_non_goals
- boundary_non_goals: 不改 agent_working 协议；不改 worker-launch 守卫；不改 hook 同步。

## residual_risk
- residual_risk: 无；worker-launch 仍对真正 worktree 委派保持 fail-closed。
