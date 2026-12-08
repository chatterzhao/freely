---
issue_id: I-20261208T152050Z-A
issue_path: docs/B2-docs/docs/project-docs/raw-20261208T152050Z/issues/I-20261208T152050Z-A.md
phase_state: completed
---

- issue_id: I-20261208T152050Z-A
- issue_path: docs/B2-docs/docs/project-docs/raw-20261208T152050Z/issues/I-20261208T152050Z-A.md

# Implementation Decision Note

- decision: 新增 `docs/project-docs/README.md` 作为能力面索引，链接到既有权威文档（QUICKSTART / PROJECT_INTENT / LAWS / skills / agents / epics-map）。
- why_this: IL02KN 指出 freely 缺统一能力入口；索引只链接不重复，避免第二真源。
- alternatives_considered: 复制既有内容到新目录（造成第二真源）；不改 docs 只口头说明（无入口）。均不采用。
- boundary_non_goals: doc-only，不改运行时代码；不重复既有文档内容。
- residual_risk: 链接可能因既有文档重命名而失效，需后续维护。
