---
candidate_id: C-20261208T113006Z-A
status: promoted
source_raw: raw-20261208T113006Z
created_at: 2026-12-08
milestone: M-20261208T113006Z-A
---
## C-20261208T113006Z-A: 解除 closeout/pr-create 互锁
- candidate_format_version: v2
- title: closeout gate 接受已关副本终态 + batch 跳过 + raw 副本核实
- milestone: M-20261208T113006Z-A
- status: promoted
- promoted_issue_id: I-20261208T113006Z-A
- promoted_issue_path: docs/B2-docs/gate/closeout-deadlock/raw-20261208T113006Z/issues/I-20261208T113006Z-A.md
- design_verdict: 门禁互锁（false absence + 过严 durability）
- anchor_refs: raw_closeout_gate.py:192, cmd-batch.sh:103, lib-state.sh:88, raw-20261125T071429Z, raw-20261208T110554Z
- decision_reason: 关平台与提 PR 互为前置；合法终态应被接受，unknown 仍按 debt。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: closeout gate durability 或 replica 核实契约变更。
- non_goals: 不碰 raw-20261208T112238Z（带 doing 他人认领）、不碰 raw-20261208T095542Z（用户要求不实现）。
- acceptance_criteria:
  - AC-1: committed + platform_state=closed + platform_ids 非空 → gate 通过。
  - AC-2: platform_state=open / 无 platform_ids → gate 仍拒绝（fail-closed）。
  - AC-3: batch 对已关副本 absorbed raw 跳过 close，且用真实平台核实（非缓存）。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 死锁根因清晰，判据分层合理，unknown 语义保持。
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
