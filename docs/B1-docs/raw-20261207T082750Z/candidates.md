---
candidate_id: C-20261207T082750Z-A
status: promoted
source_raw: raw-20261207T082750Z
created_at: 2026-12-07
milestone: M-20261207T082750Z-A
---
## C-20261207T082750Z-A: pr-merge 证据陈旧时 fail-closed
- candidate_format_version: v2
- title: 去掉证据携带的 || true，失败中止 merge
- milestone: M-20261207T082750Z-A
- status: promoted
- promoted_issue_id: I-20261207T082750Z-A
- promoted_issue_path: docs/B2-docs/gate/pr-merge-evidence-fail-closed/raw-20261207T082750Z/issues/I-20261207T082750Z-A.md
- design_verdict: 实现偏差
- anchor_refs: pr-merge-guarded:666, :678, wt-close:47, raw issue 证据
- decision_reason: 与同文件 push fail-closed 语义一致；PR 保持打开等待重跑测试。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: 证据携带契约变更。
- non_goals: 不加 waiver/scope-skipping；不改 CI 编排。
- acceptance_criteria:
  - AC-1: 证据携带调用不再有 || true。
  - AC-2: 证据陈旧时 pr-merge 中止且打印 aborting。
  - AC-3: wt-close usage 说明 post-merge 检查。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实且与同文件语义矛盾。
- promoted_issue_id: I-20261207T082750Z-A
- promoted_issue_path: docs/B2-docs/gate/pr-merge-evidence-fail-closed/raw-20261207T082750Z/issues/I-20261207T082750Z-A.md
- milestone: M-20261207T082750Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
