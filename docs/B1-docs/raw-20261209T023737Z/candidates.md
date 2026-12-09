---
candidate_id: C-20261209T023737Z-A
status: promoted
source_raw: raw-20261209T023737Z
created_at: 2026-12-09
milestone: M-20261209T023737Z-A
---

## C-20261209T023737Z-A: pr-create 按 raw key 检测已存在 PR 并阻塞引导

- candidate_format_version: v2
- title: pr-create 按 raw key 检测已存在 PR 并阻塞引导
- status: promoted
- design_verdict: 实现不完整
- anchor_refs: docs/B1-docs/raw-20261209T023737Z/issue.md；docs/system/workspace/scripts/sync/pr_lifecycle.py（recovery_for_plan 同源注释）；docs/system/workspace/scripts/worktree/wt-adopt-pr（raw-key 判重先例）
- decision_reason: 现有实现只按完整分支名/merged 判重，缺 raw key 全局可见性与归属判定；在 pr-create 封装内 push 前新增检查层可最小侵入地补齐，并复用既有 handler 与 classify 语义。
- next_action: B2 物化 I-20261209T023737Z-A（prd/pre-tests/tasks/IDN）→ dev 实现检查 A/检查 B + 纯函数 + 单测
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - 检查A：从分支提取 raw key，按 key 查双平台 state=all 的 PR（head ref 含 `raw-<key>`），有他人匹配 PR 时阻塞并打印引导、不静默 push/建 PR
  - 检查B：同名分支 diverged 且检查 A 已发现同 key 他人 PR 时，输出同一套引导而非通用「同步后重试」
  - 归属判据：`git merge-base --is-ancestor <pr_head_sha> <local_head>` 为真→我的（继续）；为假→别人的（走两条处置分支）
  - 平台读取失败 fail-closed 为 unknown/debt，不伪造「无 PR」
- promotion_gate: 上述四条验收在设计层明确、可被纯函数单测覆盖，且不放宽任何既有门禁
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: plan-subagent
  - summary: 根因（按完整分支名判重）与缺口（raw-key 级全局可见性）已确认，方案 B 复用既有 handler、纯函数可测
  - verdict: pass
- promoted_issue_id: I-20261209T023737Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/issues/I-20261209T023737Z-A.md
- milestone: M-20261209T023737Z-A
- session_refs: []
