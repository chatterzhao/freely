---
candidate_id: C-20261207T083400Z-A
status: promoted
source_raw: raw-20261207T083400Z
created_at: 2026-12-07
milestone: M-20261207T083400Z-A
---
## C-20261207T083400Z-A: test-gate run 前置上游对齐检查
- candidate_format_version: v2
- title: 落后上游时拒绝跑测试并给出对齐/冲突引导
- milestone: M-20261207T083400Z-A
- status: promoted
- promoted_issue_id: I-20261207T083400Z-A
- promoted_issue_path: docs/B2-docs/runtime/test-gate-upstream-alignment/raw-20261207T083400Z/issues/I-20261207T083400Z-A.md
- design_verdict: 实现不完整
- anchor_refs: bin/test-gate:58, docs/LAWS.md:75, pr-merge-guarded:265
- decision_reason: 只读检测 + 明确引导；不自动改历史、不提供 waiver。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: test-gate 或上游对齐契约变化。
- non_goals: 不自动 merge/rebase；不加 waiver；不管 CI 编排。
- acceptance_criteria:
  - AC-1: 落后上游时 helper 非零退出并打印对齐命令与冲突引导。
  - AC-2: 对齐后可跑。
  - AC-3: cmd_run 在跑测试前调用 helper。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 边界清晰，复用既有引导风格。
- promoted_issue_id: I-20261207T083400Z-A
- promoted_issue_path: docs/B2-docs/runtime/test-gate-upstream-alignment/raw-20261207T083400Z/issues/I-20261207T083400Z-A.md
- milestone: M-20261207T083400Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
