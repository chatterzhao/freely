---
candidate_id: C-20261204T131307Z-A
status: promoted
source_raw: raw-20261204T131307Z
created_at: 2026-12-04
milestone: M-20261204T131307Z-A
---
## C-20261204T131307Z-A: GitHub REST 读回退
- candidate_format_version: v2
- title: 无 gh 时用 HTTPS+token REST 完成 GitHub 读
- milestone: M-20261204T131307Z-A
- status: promoted
- promoted_issue_id: I-20261204T131307Z-A
- promoted_issue_path: docs/B2-docs/platform/github-adapter/raw-20261204T131307Z/issues/I-20261204T131307Z-A.md
- design_verdict: 实现未完成
- anchor_refs: platform-adapter.py detect_reason/_search_raw_issue_via_rest, github_credential.py
- decision_reason: 有 token 无 gh 时 GitHub 读失败导致双平台流程阻塞。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: GitHub API 或 gh 通道策略变更。
- non_goals: 不改凭据发现顺序；不绕过 unknown/debt；不改写入口。
- acceptance_criteria:
  - AC-1: 无 gh 有 token 时 REST 读 search/issues。
  - AC-2: 读失败返回 None（unknown）。
  - AC-3: 有 gh 时仍走 gh，不回归。
  - AC-4: token 只走 Bearer header，不进 URL/日志。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 读通道回退不影响写路径与门禁。
- session_refs:
  - tool: codebuddy
  - session_id: current
