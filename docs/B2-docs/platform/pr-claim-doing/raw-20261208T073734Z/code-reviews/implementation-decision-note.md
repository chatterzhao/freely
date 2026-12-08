---
issue_id: I-20261208T073734Z-A
issue_path: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/issues/I-20261208T073734Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T073734Z-A
- issue_path: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/issues/I-20261208T073734Z-A.md
## Implementation Decision Note
- decision: 新增 pr_create_with_claim 三态认领；Gitee create_pr 原子 labels，GitHub 两步 + 二次确认；适配层透传 PR 生命周期参数。
- why_this: PR 无认领是 #4835 的缺口；Gitee 原子/ GitHub 两步 + 二次确认覆盖最弱平台；参数透传消除能力滞后。
- alternatives_considered: 只修 claim 二次确认（不覆盖 PR，否决）；依赖平台 merge queue（跨平台不统一，否决）。
- boundary_non_goals: 不重做 issue doing；不改 API 通道；不改 merge-lock。
- residual_risk: GitHub PR label 端点兼容性需实测；二次查询语义按最弱平台。