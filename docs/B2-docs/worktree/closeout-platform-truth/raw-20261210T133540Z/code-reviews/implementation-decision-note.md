---
issue_id: I-20261210T133540Z-A
issue_path: docs/B2-docs/worktree/closeout-platform-truth/raw-20261210T133540Z/issues/I-20261210T133540Z-A.md
phase_state: in_dev
---

- issue_id: I-20261210T133540Z-A
- issue_path: docs/B2-docs/worktree/closeout-platform-truth/raw-20261210T133540Z/issues/I-20261210T133540Z-A.md

## Implementation Decision Note

- decision: 抽取纯判定函数 `wt_close_platform_truth_decision`，wt-close 在本地 platform_state=open 时用平台对账结果决定放行；平台全 closed 则继续收口，仍有 OPEN 或不可读则保持 fail-closed。
- why_this: 本地 frontmatter 是缓存，平台 issue 状态才是真相；wt-close 已有 `_local_id_open_replicas` 对账能力，复用它即可，无需新增平台访问，且改动面可单测。
- alternatives_considered: （1）内联 if 不抽函数——无法脱离 wt-close 全环境单测；（2）让 pr-merge-guarded 回写所有工位并 commit——触发元数据提交重测成本且救不回历史工位；（3）引导用户 `--skip-platform`——属于绕过门禁，违反铁律。
- boundary_non_goals: 不改平台关闭逻辑、不改 pr-merge-guarded 写入、不新增绕过参数、不改 test-gate 证据语义。
- residual_risk: 平台短暂不可读时 rc=1 仍拒绝收口（符合 fail-closed，重试即可）；对账依赖平台凭证，无凭证场景保持现有 `wt-close --platform-only` 路径。
