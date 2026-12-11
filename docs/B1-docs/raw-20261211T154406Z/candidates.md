---
candidate_id: C-20261211T154406Z-A
status: promoted
source_raw: raw-20261211T154406Z
created_at: 2026-12-11
milestone: M-20261211T154406Z-A
---

## C-20261211T154406Z-A: init 非 worktree 目标跳过 agent-table 绑定
- candidate_format_version: v2
- title: tooling-sync 在无 raw_key 时跳过 worker 绑定
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: tooling-sync.sh agent-table block; freely worker launch guard; raw reproduction
- decision_reason: 上下文区分，最小改动
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: N/A
- acceptance_criteria:
  - 无 raw_key 目标跳过绑定且 log_info
  - hook 同步与 config 加载仍执行
  - worker-launch fail-closed 不变
- promotion_gate: RED→GREEN 单测通过
- open_questions: []
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 区分 init 与 worker-launch 上下文
  - verdict: pass
- promoted_issue_id: I-20261211T154406Z-A
- promoted_issue_path: docs/B2-docs/cli/init-fresh-project-no-rawkey/raw-20261211T154406Z/issues/I-20261211T154406Z-A.md
- milestone: M-20261211T154406Z-A
- session_refs: []
