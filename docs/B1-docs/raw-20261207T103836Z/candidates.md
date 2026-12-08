---
candidate_id: C-20261207T103836Z-A
status: promoted
source_raw: raw-20261207T103836Z
created_at: 2026-12-08
milestone: M-20261207T103836Z-A
---
## C-20261207T103836Z-A: doing 认领检查与写入解耦
- candidate_format_version: v2
- title: 只读 doing-status + 本地归属 + 交接/放弃 + 检查点替换
- milestone: M-20261207T103836Z-A
- status: promoted
- promoted_issue_id: I-20261207T103836Z-A
- promoted_issue_path: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/issues/I-20261207T103836Z-A.md
- design_verdict: 实现不完整
- anchor_refs: platform-adapter.py:1140/1191, wt-create:426, wt-close:133, raw-20261205T084654Z, raw-20261206T003924Z
- decision_reason: 只读查询不产生占坑副作用；本地 session 身份用可靠环境变量。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: doing 语义或 session 身份机制变化。
- non_goals: 不改 doing 语义；不引入云真源；不绕过平台门禁；不改 wt-create 参数/resume 语义。
- acceptance_criteria:
  - AC-1: doing-status 只读，连续 N 次平台零变化。
  - AC-2: 本地归属读写 + 审计链。
  - AC-3: handoff 后原 session 不可认领、新 session 可；平台 doing 不变；abandon 清两端。
  - AC-4: wt-create 用 wt-claim-decision，检查语境不再调 claim-doing。
  - AC-5: 同机两 session 第二个被拒；同 session 重跑幂等放行。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 四项交付边界清晰，session 身份可靠，不引入云真源。
- promoted_issue_id: I-20261207T103836Z-A
- promoted_issue_path: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/issues/I-20261207T103836Z-A.md
- milestone: M-20261207T103836Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
