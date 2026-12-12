# Candidates
## C-20261210T132952Z-A: bin/commands 模式 100755
- candidate_format_version: v2
- title: 修正 bin/commands git 文件模式
- status: promoted
- design_verdict: bug（文件模式错误）
- anchor_refs: [bin/freely:86, git ls-tree bin/commands]
- decision_reason: 干净 clone 必须可执行，不能依赖本地 chmod
- next_action: B2 + RED/GREEN
- revisit_trigger: N/A
- acceptance_criteria: [git ls-tree 显示 100755, freely commands 退出 0]
- promotion_gate: B1 判定继续
- open_questions: []
- promoted_issue_id: I-20261210T132952Z-A
- promoted_issue_path: docs/B2-docs/command/commands-exec-bit/raw-20261210T132952Z/issues/I-20261210T132952Z-A.md
- milestone: M-20261210T132952Z-A
- session_refs: []
