# Implementation Decision Note: I-20261211T055438Z-A

- issue_id: I-20261211T055438Z-A
- decision: 选项 A —— 以 PR 为真源，原名拉取 head 分支；不新建 `*-adopt` 分支；不重跑 pr-create。
- reason: 分支名必须与 PR head ref 一致，否则 ensure_pr / pr-merge 命中新 PR；pr-create 的阶段签名与测试证据无法在新设备复现。
- tradeoff: 不修改任何门禁；以 fail-closed 处理未推送分叉，以 adapter 唯一化平台访问；真实跨设备 e2e 记为 debt。
- evidence: docs/B2-docs/platform/pr-adoption/raw-20261211T055438Z/verification/test-evidence/{red-all,green-all}.log
