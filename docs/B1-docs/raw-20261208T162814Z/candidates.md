---
candidate_id: C-20261208T162814Z-A
status: promoted
source_raw: raw-20261208T162814Z
created_at: 2026-12-08
milestone: M-20261208T162814Z-A
---
## C-20261208T162814Z-A: db socket 主仓锚定
- candidate_format_version: v2
- title: _anchor_project + 共享 socket 哈希
- milestone: M-20261208T162814Z-A
- status: promoted
- promoted_issue_id: I-20261208T162814Z-A
- promoted_issue_path: docs/B2-docs/runtime/db-socket-root/raw-20261208T162814Z/issues/I-20261208T162814Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IL06N5, freely_db_manager.py _short_hash
- decision_reason: 每 worktree 独立 socket 让客户端误判连接不稳。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: daemon socket 策略变更。
- non_goals: 不改 SQLite/WAL 数据层；不改 setsid 修复。
- acceptance_criteria:
  - AC-1: _anchor_project 用 git-common-dir 锚主仓；哈希共用。
  - AC-2: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 非 git 项目保留原路径，兼容回退。
- session_refs:
  - tool: codebuddy
  - session_id: current
