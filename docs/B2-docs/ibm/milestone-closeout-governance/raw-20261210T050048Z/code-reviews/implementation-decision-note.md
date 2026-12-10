---
issue_id: I-20261210T050048Z-A
issue_path: docs/B2-docs/ibm/milestone-closeout-governance/raw-20261210T050048Z/issues/I-20261210T050048Z-A.md
phase_state: completed
---

## Implementation Decision Note

- issue_id: I-20261210T050048Z-A
- issue_path: docs/B2-docs/ibm/milestone-closeout-governance/raw-20261210T050048Z/issues/I-20261210T050048Z-A.md

- decision: 先修 detector 判据模型（frontmatter 真源 + 有效队列成员），再新增 `milestone-close` 命令，最后把对齐检查接入 `governance-merge-gate`；顺序固定，避免接门禁后历史全量红。
- why_this: 三处缺陷互为因果——模型错导致 detector 不可用，没命令导致漂移无法消除，没门禁导致漂移无兜底。一次性闭环才能满足「新合并自动收口 + 漂移可阻断」。
- alternatives_considered: ① 回写塞进 wt-close（wt-close 不知道 I-*/平台/develop 全量场景，形成第二套源）；② 只修 detector 不提供命令（能报但不能修）；③ 配合 #5252 全量重写 milestones.md（230KB 噪声且与下游数据治理重复）。
- boundary_non_goals: 不做历史全量校准；不改 wt-close；平台读取失败 fail-closed 并记 sync-debt，不静默跳过；不改其它 governance-check 检查。
- residual_risk: 历史遗留的「仅 committed_issues 且 phase=completed」项仍会报告（属 #5252 数据治理范围）；命令依赖平台读取，凭证缺失时需显式记 sync-debt 而非假装成功。
