---
candidate_id: C-20261130T153553Z-A
status: promoted
source_raw: raw-20261130T153553Z
created_at: 2026-11-30
milestone: M-20261130T153553Z-A
---
## C-20261130T153553Z-A: sync-tooling PROJECT_ROOT 绑定
- candidate_format_version: v2
- title: 入口导出 PROJECT_ROOT + worker assign 安全展开
- milestone: M-20261130T153553Z-A
- status: promoted
- promoted_issue_id: I-20261130T153553Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/sync-tooling-project-root/raw-20261130T153553Z/issues/I-20261130T153553Z-A.md
- design_verdict: bug
- anchor_refs: runtime/freely:21678/6247/6291, gitee IKZ4XQ
- decision_reason: worker 工位调用 sync-tooling 时 PROJECT_ROOT 未绑定导致 set -u 崩溃。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: sync-tooling 入口或 agent-table 分配路径变更。
- non_goals: 不改其它入口的 PROJECT_ROOT 语义；不改 agent_working。
- acceptance_criteria:
  - AC-1: cmd_sync_tooling 安全导出 PROJECT_ROOT。
  - AC-2: worker assign 使用 set -u 安全展开。
  - AC-3: bash -n 与契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 绑定与安全展开双保险，无门禁放宽。
- session_refs:
  - tool: codebuddy
  - session_id: current
