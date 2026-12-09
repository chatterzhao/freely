---
issue_id: I-20261209T035444Z-A
issue_path: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035444Z/issues/I-20261209T035444Z-A.md
phase_state: in_dev
---

- issue_id: I-20261209T035444Z-A

## Implementation Decision Note

- decision: SKILL.md 核心流程与输入改为 ACP family+slot+alias 模型，旧 CLI 切号话术移除或显式 legacy 标注。
- why_this: tools.md/tool-registry.toml/runtime 已是 availability 与 session 的真源；文档应消费真源而非另造模型。
- alternatives_considered: 保留旧话术补 ACP 说明（继续冲突）；改 runtime 适配旧话术（背离真源）。均否决。
- boundary_non_goals: 不改 runtime 行为；不改 registry；不改其它 skill。
- residual_risk: references 中部分历史文件可能仍残留旧术语，由文档契约测试持续钉住。
