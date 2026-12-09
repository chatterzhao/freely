# Candidates

## C-20261209T032431Z-A: CONSTITUTION §7 ACP 对齐

- candidate_format_version: v2
- title: 宪法 AI 执行模式与 ACP 能力真源对齐
- status: promoted
- decision_reason: 宪法旧话术与 tools.md/tool-registry.toml 冲突；宪法只保留 What/Why，细节下沉
- next_action: 改 CONSTITUTION §7/§9、LAWS §7，补文档契约测试
- revisit_trigger: N/A
- acceptance_criteria:
  - CONSTITUTION §7 不再出现 `tool:model:mode`、固定工具清单 codex/kiro-cli/iflow
  - §7 引用 AGENT_AI_TOOL / AI_MODE / task_mode / adapter policy 语义，且与 tools.md 一致
  - 修改留有 B1 candidate 决策记录
- promotion_gate: B1 判定继续，无覆盖者
- open_questions: []
- design_verdict: 设计不完整（宪法未随 capability 迁移）
- anchor_refs:
  - docs/CONSTITUTION.md §7
  - docs/system/workspace/tools.md §Runtime Adapter Note
  - docs/system/workspace/tools/tool-registry.toml
- promoted_issue_id: I-20261209T032431Z-A
- promoted_issue_path: docs/B2-docs/docs/governance-alignment/raw-20261209T032431Z/issues/I-20261209T032431Z-A.md
- milestone: M-20261209T032431Z-A
- session_refs: []
