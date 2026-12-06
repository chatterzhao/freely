---
issue_id: I-20261206T080153Z-A
issue_path: docs/B2-docs/gate/progress-artifact-binding/raw-20261206T080153Z/issues/I-20261206T080153Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261206T080153Z-A
- issue_path: docs/B2-docs/gate/progress-artifact-binding/raw-20261206T080153Z/issues/I-20261206T080153Z-A.md

## Implementation Decision Note

- decision: 在 governance-merge-gate 内以单一可执行谓词识别 canonical 与 legacy progress 路径；dev-loop skill 改写 canonical 指引；测试从 skill 文本与 gate 谓词双向绑定。
- why_this: 根因是同一职责存在三套路径说法；只改 skill 会把迁移隔离区固化成规范，只改 gate 会让 skill 继续漂移。可执行谓词让判据成为唯一事实源，同时保留历史兼容。
- alternatives_considered: skill 改 legacy（否决：语义倒退）；gate 加 epic 级宽松正则（否决：仍与 skill 不一致且过宽）；不改动仅靠人工搬迁（否决：已实证返工）。
- boundary_non_goals: 不迁移 legacy progress、不改 review verdict 与 phase_state 时序、不放宽 owner 绑定、不触碰上一轮 raw 的实现范围。
- residual_risk: 历史上散落在 canonical/legacy 之外的 progress 仍不被识别；它们本就未被识别，本轮未扩大排除面。
