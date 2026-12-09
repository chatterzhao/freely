# Freely 能力面索引

本目录是 Freely 能力的统一入口（raw-20261208T152050Z / IL02KN）。只做索引，不重复既有内容——所有细节以链接到的权威文档为准。

## 入口

- 快速开始：[QUICKSTART.md](../QUICKSTART.md)
- 项目意图：[PROJECT_INTENT.md](../PROJECT_INTENT.md)
- 宪法：[CONSTITUTION.md](../CONSTITUTION.md)
- 法律（硬约束）：[LAWS.md](../LAWS.md)
- 跨平台契约：[CROSS_PLATFORM_CONTRACT.md](../CROSS_PLATFORM_CONTRACT.md)

## 工作流能力

- 工作流守卫：[freely-workflow-guarded-execution](../system/workspace/skills/freely-workflow-guarded-execution/SKILL.md)
- B1 IBM 预研：[freely-doc-B1_IBM-execution](../system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md)
- B2 IBM 执行：[freely-doc-B2_IBM-execution](../system/workspace/skills/freely-doc-B2_IBM-execution/SKILL.md)
- RED / GREEN / review / dev loop：见 `../system/workspace/skills/` 下同名 skill 目录。

## 平台与同步能力

- issue-sync（平台副本唯一写入口）：`../../bin/issue-sync`
- platform-adapter（GitHub/Gitee 适配器）：`../system/workspace/scripts/sync/platform-adapter.py`
- 凭据引导：`freely credentials-setup`、`../../templates/credentials.env.example`

## 运行时与治理

- 运行时主库：`../system/workspace/scripts/runtime/freely`
- Epic/Story 视图：[epics-map.svg](../epics-map.svg)
- 里程碑与 issue 生命周期：[milestones.md](../milestones.md)
- B1 原始资料：[B1-docs](../B1-docs/)、B2 产出：[B2-docs](../B2-docs/)

## Agent 与技能

- Agent 角色：[agent-roles.toml](../system/workspace/agents/agent-roles.toml)
- Skills 目录：[skills](../system/workspace/skills/)
- Contracts：[contracts](../../contracts/)（若目录存在）

> 本索引不替代任何权威文档；新增能力时在此追加入口链接即可。
