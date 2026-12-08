---
candidate_id: C-20261208T162158Z-A
status: promoted
source_raw: raw-20261208T162158Z
created_at: 2026-12-08
milestone: M-20261208T162158Z-A
---
## C-20261208T162158Z-A: db daemon 会话脱离
- candidate_format_version: v2
- title: 两处 daemon 启动改 setsid
- milestone: M-20261208T162158Z-A
- status: promoted
- promoted_issue_id: I-20261208T162158Z-A
- promoted_issue_path: docs/B2-docs/runtime/db-daemon-detach/raw-20261208T162158Z/issues/I-20261208T162158Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IL06N6, runtime/freely ensure_freely_db
- decision_reason: daemon 未脱离会话导致随调用方退出而死亡。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: daemon 启动/监督策略变更。
- non_goals: 不改 socket 哈希策略；不加监督者（超出本轮 scope）。
- acceptance_criteria:
  - AC-1: 两处启动用 setsid，保留无 setsid 回退。
  - AC-2: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 最小改动修复会话脱离，保留平台兼容回退。
- session_refs:
  - tool: codebuddy
  - session_id: current
