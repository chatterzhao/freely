---
candidate_id: C-20261208T045902Z-A
status: promoted
source_raw: raw-20261208T045902Z
created_at: 2026-12-08
milestone: M-20261208T045902Z-A
---
## C-20261208T045902Z-A: issue-sync 裸 raw key 统一解析（raw- 前缀回退）

- candidate_format_version: v2
- title: `_issue_file_for` 支持 raw- 前缀回退，promote 家族复用
- milestone: M-20261208T045902Z-A
- status: promoted
- promoted_issue_id: I-20261208T045902Z-A
- promoted_issue_path: docs/B2-docs/platform/issue-sync-modules/raw-20261208T045902Z/issues/I-20261208T045902Z-A.md
- design_verdict: 实现偏差
- anchor_refs: bin/issue-sync.d/lib-frontmatter.sh:24, cmd-promote-finalize.sh:10, cmd-promote.sh:8, raw_reconciliation.py:210
- decision_reason: 统一解析口径到 `_issue_file_for` 并加 raw- 回退，根因修复且覆盖全命令族。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: issue-sync id 语义/目录命名变化。
- non_goals: 不改各平台 adapter；不改 raw issue 状态机语义；不改门禁。
- acceptance_criteria:
  - AC-1: `_issue_file_for` 对裸 key 与 `raw-<key>` 两种入参均解析到 `docs/B1-docs/raw-<key>/issue.md`。
  - AC-2: cmd-promote 与 cmd-promote-finalize 改用 `_issue_file_for`，裸 key 不再 not found。
  - AC-3: B2 `I-*` id 仍按旧路径解析（不回归）。
  - AC-4: 新增单元测试；既有 issue-sync 相关测试不回归。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实（本会话实测），修法集中于解析器，低风险。
- promoted_issue_id: I-20261208T045902Z-A
- promoted_issue_path: docs/B2-docs/platform/issue-sync-modules/raw-20261208T045902Z/issues/I-20261208T045902Z-A.md
- milestone: M-20261208T045902Z-A
- session_refs:
  - tool: deepseek-harness
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
