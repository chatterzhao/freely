---
candidate_id: C-20261208T153138Z-A
status: promoted
source_raw: raw-20261208T153138Z
created_at: 2026-12-08
milestone: M-20261208T153138Z-A
---
## C-20261208T153138Z-A: doctor UX
- candidate_format_version: v2
- title: --help + 可执行错误指引
- milestone: M-20261208T153138Z-A
- status: promoted
- promoted_issue_id: I-20261208T153138Z-A
- promoted_issue_path: docs/B2-docs/runtime/doctor-ux/raw-20261208T153138Z/issues/I-20261208T153138Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IL0380, runtime/freely cmd_doctor/cmd_init
- decision_reason: 报错不明导致用户无法自助恢复。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 子命令参数或诊断输出变更。
- non_goals: 不改 fail-closed 语义；不改 agent-table 结构。
- acceptance_criteria:
  - AC-1: init/doctor --help 输出专属帮助且 rc=0。
  - AC-2: agent identity 失败给出配置步骤与复查命令。
  - AC-3: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 仅改善诊断可读性，不放宽门禁。
- session_refs:
  - tool: codebuddy
  - session_id: current
