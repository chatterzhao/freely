---
issue_id: I-20261208T155539Z-A
issue_path: docs/B2-docs/gate/doctor-source-mode/raw-20261208T155539Z/issues/I-20261208T155539Z-A.md
phase_state: completed
---

- issue_id: I-20261208T155539Z-A
- issue_path: docs/B2-docs/gate/doctor-source-mode/raw-20261208T155539Z/issues/I-20261208T155539Z-A.md

# Implementation Decision Note

- decision: `check_state` 在 bin/freely 非 symlink 且 resolve 落在项目内时返回 ok + mode=source，跳过 installed-state 比较。
- why_this: IL03NV 指出源码模式无安装产物，versions/latest 悬空是误报；fail-closed 应仅用于安装模式。
- alternatives_considered: 全局放宽 MISMATCH（危险，安装漂移被掩盖）；只在 doctor 层 catch（根因未修）。均不采用。
- boundary_non_goals: 不改安装模式 fail-closed；不改打包/activate 逻辑。
- residual_risk: 源码模式判定依赖 bin/freely 路径；若用户从项目外软链调用源码 bin，会走安装模式检查（保守）。
