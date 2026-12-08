---
issue_id: I-20261201T050323Z-A
issue_path: docs/B2-docs/gate/pretests-gate/raw-20261201T050323Z/issues/I-20261201T050323Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261201T050323Z-A
- issue_path: docs/B2-docs/gate/pretests-gate/raw-20261201T050323Z/issues/I-20261201T050323Z-A.md
## Implementation Decision Note
- decision: 派生 tasks 路径统一 POSIX 形式（as_posix）。
- why_this: git 索引路径恒用 `/`；WindowsPath str() 的反斜杠让 git show :path 读不到已存在的 tasks.md。
- alternatives_considered: 要求 issue 显式写 tasks_path（偶然依赖 schema）；staged 读取时替换反斜杠（散落多处）。
- boundary_non_goals: 不改显式 tasks_path；不改其它路径判定；不放宽门禁。
- residual_risk: 无。
