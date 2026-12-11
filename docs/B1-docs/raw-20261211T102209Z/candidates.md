---
candidate_id: C-20261211T102209Z-A
status: promoted
source_raw: raw-20261211T102209Z
created_at: 2026-12-11
milestone: M-20261211T102209Z-A
---

## C-20261211T102209Z-A: doctor/身份诊断区分 DB RPC daemon 状态
- candidate_format_version: v2
- title: db_rpc_socket 状态诊断与可执行指引
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: agent_working._socket_path; freely agent-table fail-closed guidance; doctor
- decision_reason: 诊断修复，复用 socket 路径真源
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: N/A
- acceptance_criteria:
  - doctor 报 db_rpc_socket ready/MISSING
  - socket 缺失时指引先启动 daemon
  - 原 slot 指引在 socket 正常分支保留
- promotion_gate: RED→GREEN 单测通过
- open_questions: []
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 诊断分流
  - verdict: pass
- promoted_issue_id: I-20261211T102209Z-A
- promoted_issue_path: docs/B2-docs/cli/doctor-db-rpc-diagnosis/raw-20261211T102209Z/issues/I-20261211T102209Z-A.md
- milestone: M-20261211T102209Z-A
- session_refs: []
