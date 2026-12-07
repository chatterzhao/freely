---
candidate_id: C-20261207T070858Z-A
status: promoted
source_raw: raw-20261207T070858Z
created_at: 2026-12-07
milestone: M-20261207T070858Z-A
---
## C-20261207T070858Z-A: doing 标签生命周期与写路径统一
- candidate_format_version: v2
- title: 认领标签不进投影比较、Gitee update 写 labels、关闭即释放 doing
- milestone: M-20261207T070858Z-A
- status: promoted
- promoted_issue_id: I-20261207T070858Z-A
- promoted_issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261207T070858Z/issues/I-20261207T070858Z-A.md
- design_verdict: 实现不完整
- anchor_refs: raw issue 根因, lib-platform.sh:103, cmd-update.sh:43, raw_reconciliation.py:137, cmd-close.sh:27
- decision_reason: 三处配套；只改其一无法消除分叉。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: 认领机制或平台标签契约变化。
- non_goals: 不改一主多从设计；不提前到 pr-create/pr-review 释放。
- acceptance_criteria:
  - AC-1: canonical_projection 排除 doing，其它标签仍比较。
  - AC-2: _gitee_update 在非空 labels 时传 --labels。
  - AC-3: issue-sync close 成功后释放 doing。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 三处修复配套且边界清晰。
- promoted_issue_id: I-20261207T070858Z-A
- promoted_issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261207T070858Z/issues/I-20261207T070858Z-A.md
- milestone: M-20261207T070858Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
