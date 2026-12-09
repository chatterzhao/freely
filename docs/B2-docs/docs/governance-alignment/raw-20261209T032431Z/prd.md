# PRD — CONSTITUTION §7 ACP 对齐

## Goal
宪法 AI 执行模式表述与 ACP 能力真源一致，且宪法只承载 What/Why。

## 实现方案
1. CONSTITUTION §7 改写为 ACP-adapter 模型，删除 tool:model:mode 与固定工具清单。
2. §9 的 AI 规格引用改为 AGENT_AI_TOOL + AI_MODE + task_mode + adapter policy。
3. LAWS §7 同步术语。
4. 文档契约测试断言旧话术不再出现。

## Dev-Loop Handoff
- owner issue: I-20261209T032431Z-A
- RED: 基线测试命中旧话术
- GREEN: 测试通过
