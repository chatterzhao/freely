# Implementation Decision Note — raw-20261204T105048Z

- issue_id: I-20261204T105048Z-A
- issue_path: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/issues/I-20261204T105048Z-A.md
- related_issues: I-20261204T105048Z-B, I-20261204T105048Z-C

## Implementation Decision Note

- decision: 采用最小扩展：共享 linked 阶段常量、增加 linked scaffold、允许 absorbed→dropped、复用 wt-close 的 prune 模式；不新增状态机或 bin 投影。
- why_this: gate 已经拥有严格 YAML/阶段判据，漂移来自第二份白名单和缺失生成入口；补生成器与共享常量能直接消除手写漂移，同时保留历史文档不动。
- alternatives_considered: 新增 `superseded` 状态语义更直白，但要同步平台标签、issue-sync、全部 gate 与历史文档；新增 `freely wt-prune` 命令职责更单一，但会引入新 bin/投影/技能面。
- boundary_non_goals: 不批量重写历史 B1/B2；不改变 dropped 禁止携带实现代码的语义；不删除已注册 worktree；不处理非本 raw key 目录。
- residual_risk: 历史 dropped linked 文档可能缺少 closeout_note，因此检查只对被触碰/显式 scoped 文档生效；orphan prune 仍是破坏性命令，依赖 --force --reason 与白名单文件校验。
