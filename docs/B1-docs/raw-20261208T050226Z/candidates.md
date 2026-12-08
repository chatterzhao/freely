---
candidate_id: C-20261208T050226Z-A
status: promoted
source_raw: raw-20261208T050226Z
created_at: 2026-12-08
milestone: M-20261208T050226Z-A
---
## C-20261208T050226Z-A: merge 前同步本地 develop + push 后才关 PR
- candidate_format_version: v2
- title: gate/merge 前 ff 本地 develop；push 成功后关 PR；绝对路径调 freely
- milestone: M-20261208T050226Z-A
- status: promoted
- promoted_issue_id: I-20261208T050226Z-A
- promoted_issue_path: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/issues/I-20261208T050226Z-A.md
- design_verdict: 实现不完整
- anchor_refs: pr-create-guarded:30/governance gate, pr-merge-guarded:733/946/501
- decision_reason: 基线绑定最新 origin 才不会被并发合并误判；PR 必须在 push 成功后才关。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: 门禁基线或 develop-push 流程变更。
- non_goals: 不改变 develop 受保护约束；不引入 waiver；不改 develop-push 语义。
- acceptance_criteria:
  - AC-1: pr-create gate 前本地 develop ff 到 origin（ancestor 检查 + update-ref）。
  - AC-2: pr-merge fetch 后 ff 本地 develop。
  - AC-3: PR 关闭在 push 成功后；push 失败保持 PR 打开。
  - AC-4: 脚本内 freely 子命令用绝对路径。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 三连故障根因清晰，修复最小且符合受控同步边界。
- promoted_issue_id: I-20261208T050226Z-A
- promoted_issue_path: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/issues/I-20261208T050226Z-A.md
- milestone: M-20261208T050226Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
