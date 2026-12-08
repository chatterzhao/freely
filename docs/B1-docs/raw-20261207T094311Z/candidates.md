---
candidate_id: C-20261207T094311Z-A
status: promoted
source_raw: raw-20261207T094311Z
created_at: 2026-12-07
milestone: M-20261207T094311Z-A
---
## C-20261207T094311Z-A: 投影 record 自愈与 verify 门禁
- candidate_format_version: v2
- title: record --sync 同步副本；pre-commit/pr-merge fail-closed verify
- milestone: M-20261207T094311Z-A
- status: promoted
- promoted_issue_id: I-20261207T094311Z-A
- promoted_issue_path: docs/B2-docs/runtime/projection-lock-gate/raw-20261207T094311Z/issues/I-20261207T094311Z-A.md
- design_verdict: 实现不完整
- anchor_refs: projection_verify.py:251, pre-commit.sh, pr-merge-guarded, raw issue 证据
- decision_reason: 自愈 + 阻塞门禁配套，缺一仍会漂移进 develop。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: 投影契约变更。
- non_goals: 无 waiver；不照搬外部 fork-sync。
- acceptance_criteria:
  - AC-1: record --sync 后副本与真源一致。
  - AC-2: pre-commit 含阻塞 verify。
  - AC-3: pr-merge 含阻塞 verify。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实，配套修复。
- promoted_issue_id: I-20261207T094311Z-A
- promoted_issue_path: docs/B2-docs/runtime/projection-lock-gate/raw-20261207T094311Z/issues/I-20261207T094311Z-A.md
- milestone: M-20261207T094311Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
