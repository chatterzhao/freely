---
issue_id: I-20261208T161439Z-A
issue_path: docs/B2-docs/runtime/doctor-install-state/raw-20261208T161439Z/issues/I-20261208T161439Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T161439Z-A
- issue_path: docs/B2-docs/runtime/doctor-install-state/raw-20261208T161439Z/issues/I-20261208T161439Z-A.md
## Implementation Decision Note
- decision: 源码 checkout 豁免 install_state，安装版保留严格校验。
- why_this: 源码模式天然无打包激活，误报误导用户。
- alternatives_considered: 去掉校验（安装版失保护）；自动激活（副作用大）。
- boundary_non_goals: 不改 install-state-check.py；安装版不放宽。
- residual_risk: git worktree 也被识别为源码模式（预期）。
