---
issue_id: I-20261208T095542Z-A
issue_path: docs/B2-docs/gate/closeout-unknown-semantics/raw-20261208T095542Z/issues/I-20261208T095542Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T095542Z-A
- issue_path: docs/B2-docs/gate/closeout-unknown-semantics/raw-20261208T095542Z/issues/I-20261208T095542Z-A.md
## Implementation Decision Note
- decision: PR 读取三态（None=unknown→debt 告警放行）；HARD_EXCLUDED 分段匹配 + sensitive glob fnmatch。
- why_this: 读取失败不是 absence；子串匹配误伤 epic 目录名。
- alternatives_considered: 继续 fail-closed 当 False（合法关单被拒）；继续子串匹配（证据 stale 误判）。
- boundary_non_goals: 不改 LAWS §79；不改 issue-sync；不改门禁强度。
- residual_risk: unknown 放行依赖告警留痕；平台恢复后需对账。
