---
issue_id: I-20261208T112238Z-A
issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/issues/I-20261208T112238Z-A.md
phase_state: completed
---

- issue_id: I-20261208T112238Z-A
- issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/issues/I-20261208T112238Z-A.md
- verdict: pass

## Implementation Decision Note

- decision: 复用 dropped docs-only lane 模式，新增 absorbed-pending-close lane（只跳过 LOCAL 维度）。
- why_this: 最小改动、四命令继承同一判据、平台事实保持 fail-closed。
- alternatives_considered: ① 全局放宽副本对账——否决：掩盖真实漂移；② 手改 platform_state 假装关闭——否决：伪造证据。
- boundary_non_goals: 不放宽 dropped/proposed；不放宽平台事实；不删平台副本；平台关闭仍由 pr-merge 承担。
- residual_risk: lane 判据读 absorbed + promoted_children，若有人误设 promoted_children 会误放行——但平台事实仍 block，风险可控。
