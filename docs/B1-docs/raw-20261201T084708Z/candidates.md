---
candidate_id: C-20261201T084708Z-A
status: promoted
source_raw: raw-20261201T084708Z
created_at: 2026-12-01
milestone: M-20261201T084708Z-A
---
## C-20261201T084708Z-A: sync-tooling 变量安全
- candidate_format_version: v2
- title: PROJECT_ROOT set -u 安全展开
- milestone: M-20261201T084708Z-A
- status: promoted
- promoted_issue_id: I-20261201T084708Z-A
- promoted_issue_path: docs/B2-docs/runtime/sync-tooling-windows/raw-20261201T084708Z/issues/I-20261201T084708Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IKZEEH, runtime/freely sync_project_tooling_from_source
- decision_reason: 未绑定变量导致 worker 工位无法物化 tooling。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: RPC 传输层支持 Windows 后再推进 AF_UNIX 部分。
- non_goals: 本轮不改 agent_working RPC 传输（AF_UNIX 需 daemon 端配套 TCP，独立 issue）。
- acceptance_criteria:
  - AC-1: sync 函数内无未绑定 PROJECT_ROOT 插值。
  - AC-2: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 先修变量安全，RPC 传输另案；不绕过门禁。
- session_refs:
  - tool: codebuddy
  - session_id: current
