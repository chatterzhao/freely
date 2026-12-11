# Review: I-20261211T055438Z-A (implementation decision note)

- issue_id: `I-20261211T055438Z-A`

## Implementation Decision Note

- decision: `以 PR 为真源，原名拉取 PR head 分支建 dev 工位；不新建 *-adopt 分支；接续从 pr-review 开始，不重跑 pr-create。`
- why_this: `本地分支名必须等于 PR head ref，否则 ensure_pr / pr-merge 命中新 PR；pr-create 的阶段签名与测试证据无法在新设备复现。`
- alternatives_considered: `保留 wt-create + branch -m 事后改名（留身份歧义，否）；放宽 pr-create 接受重复证据（违反铁律，否）；采纳以 PR 为真源方案。`
- boundary_non_goals: `不改门禁、不放宽 phase gate；只处理 develop/main 为 base 的 PR；不修改平台 PR 内容。`
- residual_risk: `真实跨设备端到端接手与合并本轮未执行（需活 PR），记为 debt；行为层已由 9 个用例覆盖。`
