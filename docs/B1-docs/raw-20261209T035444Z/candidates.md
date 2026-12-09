# Candidates

## C-20261209T035444Z-A: availability-manager ACP 模型对齐

- candidate_format_version: v2
- title: 回写 availability-manager 为 ACP family/slot/alias 模型
- status: promoted
- decision_reason: SKILL.md 旧 CLI 切号话术与 tools.md/tool-registry.toml/runtime 真源冲突
- next_action: 改 SKILL.md 核心流程+输入+references；补文档契约测试
- revisit_trigger: N/A
- acceptance_criteria:
  - SKILL.md 不再出现 IFLOW_apiKey / iflow -c/-r / codex fork / resume --last / tool: codex/iflow/kiro（除 legacy 标注）
  - 与 tools.md Runtime Availability Note / Runtime Adapter Note 语义一致
- promotion_gate: B1 判定继续，无覆盖者
- open_questions: []
- design_verdict: 设计不完整（文档未随 capability 迁移）
- anchor_refs:
  - docs/system/workspace/skills/freely-ai-cli-availability-manager/SKILL.md
  - docs/system/workspace/tools.md
  - docs/system/workspace/tools/tool-registry.toml
- promoted_issue_id: I-20261209T035444Z-A
- promoted_issue_path: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035444Z/issues/I-20261209T035444Z-A.md
- milestone: M-20261209T035444Z-A
- session_refs: []
