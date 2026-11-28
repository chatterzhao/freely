---
issue_id: I-20261128T125145Z-A
issue_path: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261128T125145Z/issues/I-20261128T125145Z-A.md
phase_state: completed
---

# Implementation Decision Note
- issue_id: I-20261128T125145Z-A
- issue_path: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261128T125145Z/issues/I-20261128T125145Z-A.md
- decision: 新增 `scripts/worktree/phase_gate.py` 承载 Step 0b 判据；`dropped` 仅在变更全部落在治理文档白名单时放行，并跳过 replica 对账。
- why_this: 下游 `governance-merge-gate` 已允许 dropped+无代码合并，上游缺少入口；判据应看「是否夹带代码」而非 phase 名称。
- alternatives_considered: 放宽到 `{absorbed, dropped}`（过宽，代码改动会走到下游才拦）；复用 `governance-merge-gate --skip-ibm-gate`（语义错位，引入第二套判据）——均排除。
- boundary_non_goals: 不改 `governance-merge-gate` 行为；不新增 bin 命令；不新增平台写通道；不放宽 proposed。
- residual_risk: 白名单若与下游漂移会出现「上游放行、下游拒绝」，用 `t-phase-gate-01.sh` 比对两处定义锁死；老工位（早于本次改动）仍走内联旧判据。
