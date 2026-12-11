# Implementation Decision Note: I-20261211T055438Z-A

- issue_id: I-20261211T055438Z-A
- decision: 以 PR 为真源，原名拉取 PR head 分支建立 dev 工位；不新建 `*-adopt` 分支；接续从 pr-review 开始，不重跑 pr-create。
- why_this: 本地分支名必须等于 PR head ref，否则 ensure_pr / pr-merge 会命中新 PR；pr-create 的阶段签名与测试证据无法在新设备复现，重跑必然失败。
- alternatives_considered: ① 保留 wt-create + `git branch -m` 事后改名（仍留身份歧义与门禁歧义，否）；② 放宽 pr-create 接受重复证据（违反铁律，否）；③ 选 A（采纳）。
- boundary_non_goals: 不改 pr-create / pr-merge / ensure_pr 门禁；不放宽 phase gate；只处理 develop/main 为 base 的 PR；不修改平台 PR 内容。
- residual_risk: 真实跨设备端到端接手 + 合并本轮未执行（需活 PR 与平台凭证），记为 debt，由后续真实 PR 验证；行为层已由临时 git 仓库 + 桩 adapter 的 9 个用例覆盖。
