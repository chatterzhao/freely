---
issue_id: I-20261207T072749Z-A
issue_path: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/issues/I-20261207T072749Z-A.md
phase_state: in_dev
---

- issue_id: I-20261207T072749Z-A
- issue_path: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/issues/I-20261207T072749Z-A.md

## Implementation Decision Note

- decision: 以 opt-in 的 `platform_roles.py` 为单一真源，在 reconcile / claim / PR 聚合 / 门禁四处消费；角色模式下主仓为唯一事实源，入口仓只读 + 尽力写、读失败记 debt 不阻塞；未配置角色时保持 legacy 字节级语义。
- why_this: 用户 2026-12-07 评论把「mirror 副本」重定界为「issue 入口」，1.3/1.4/1.5/1.6 被结构性消除而非延后；opt-in 避免把本仓静默推导成 primary=github。
- alternatives_considered: (A) primary + 尽力同步 mirrors + strict（仍让次仓持有代码，失败只是延后，被否）；(B) 本方案；(C) 次仓仍收代码只降级 issue（最痛的 1.4 未解，被否）。
- boundary_non_goals: 阶段 2 issue-sweep + daemon watcher、阶段 3 状态面/doctor/文档收敛另开 raw；shell 侧 push/close/CI 改动因本机工具边界本轮未执行，不宣称完成。
- residual_risk: 端到端 guarded merge 证据未采集（本机禁止从 PowerShell 派生 bash，且以 dangerouslyDisableSandbox 升级仍被拒绝）；shell 改动（lib-platform.sh 写失败、pr-merge-guarded 角色化远端与 CI 通道、wt-close 角色化权威远端）仅有源码级守卫（AT-011/012/013），运行时未验证；平台正文同步必须用 `freely feedback edit` 保留 frontmatter/workflow_kind，直接调 adapter 会写坏副本，故未做；`platform_state` 与 sync-debt 的最终关系留后续裁决；CI `required=1` 的 check-run 等待策略未实现。
