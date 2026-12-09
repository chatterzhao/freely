---
issue_id: I-20261209T035424Z-A
issue_path: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/issues/I-20261209T035424Z-A.md
phase_state: in_dev
---

- issue_id: I-20261209T035424Z-A
- issue_path: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/issues/I-20261209T035424Z-A.md

## Implementation Decision Note
- decision: SKILL.md 4 处旧名引用改指 references/merged-*.md，并补引用完整性单元测试
- why_this: 删并时文件改名未同步正文链接，改指真实路径即可零风险修复断链
- alternatives_considered: 删除 workflow 段落（丢失指引，不选）；新建无前缀副本（制造双份真源，反设计）
- boundary_non_goals: 不改 SKILL.md 逻辑话术；不新建副本；不扩展到其他 skill
- residual_risk: 低——纯引用路径替换 + test -e 校验，无逻辑变更
