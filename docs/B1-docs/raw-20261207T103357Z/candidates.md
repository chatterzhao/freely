---
candidate_id: C-20261207T103357Z-A
status: promoted
source_raw: raw-20261207T103357Z
created_at: 2026-12-07
milestone: M-20261207T103357Z-A
---
## C-20261207T103357Z-A: GitHub repo 解析支持显式 GH_REPO
- candidate_format_version: v2
- title: GitHubHandler._repo 增加 GH_REPO 回退
- milestone: M-20261207T103357Z-A
- status: promoted
- promoted_issue_id: I-20261207T103357Z-A
- promoted_issue_path: docs/B2-docs/platform/merge-guard-issue-sync-repo-env/raw-20261207T103357Z/issues/I-20261207T103357Z-A.md
- design_verdict: 实现不完整
- anchor_refs: bin/issue-sync:170, platform-adapter.py:308, pr-merge-guarded:621
- decision_reason: 与 shell 层 GH_REPO 约定对齐，避免网络探测失败导致 repo unresolved。
- next_action: RED 断言 GH_REPO 生效，dev 加回退，GREEN。
- revisit_trigger: repo 解析契约变更。
- non_goals: 不改 Gitee handler；不改 merge-guard 调用链。
- acceptance_criteria:
  - AC-1: 设置 GH_REPO 且 gh repo view 失败时，GitHubHandler._repo() 返回 GH_REPO。
  - AC-2: 无 GH_REPO 时仍走既有探测。
  - AC-3: 既有 adapter 测试不回归。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实，修复最小。
- promoted_issue_id: I-20261207T103357Z-A
- promoted_issue_path: docs/B2-docs/platform/merge-guard-issue-sync-repo-env/raw-20261207T103357Z/issues/I-20261207T103357Z-A.md
- milestone: M-20261207T103357Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
