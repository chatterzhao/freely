# PRD — availability-manager ACP 模型对齐

## Goal
availability-manager 文档与 ACP 能力真源一致，移除误导性的原生 CLI 切号话术。

## 实现方案
1. 改写 SKILL.md 启动注入/限流切换/会话恢复/输入为 ACP family+slot+alias 模型。
2. 同步 references 中的 CODEX_HOME / IFLOW_* / iflow -c/-r 话术。
3. 文档契约测试断言旧话术清除。

## Dev-Loop Handoff
- owner: I-20261209T035444Z-A
- RED: 基线测试命中旧话术
- GREEN: 测试通过
