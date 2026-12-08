---
candidate_id: C-20261208T105122Z-A
status: promoted
source_raw: raw-20261208T105122Z
created_at: 2026-12-08
milestone: M-20261208T105122Z-A
---

## C-20261208T105122Z-A: 平台副本探测归一化（Gitee state + GitHub 机器可读输出）

- candidate_format_version: v2
- title: 修复平台副本探测把合法读取误判为不可读
- status: promoted
- design_verdict: bug（实现偏差）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/gitee-issue.py:286-290「repo and state are SEPARATE query params」
  - docs/system/workspace/scripts/tests/test-platform-adapter-gitee-search.py:59-62「list full enumeration must be gone from search_raw_issue」
  - docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py:76「platform-to-platform fact stays fail-closed」
  - docs/system/workspace/scripts/sync/platform-adapter.py:543-548「A transport failure is NOT an observation of absence」
- decision_reason: Gitee 把 GitHub 的 state=all 语义照搬导致 HTTP 400；gh --json 在 FORCE_COLOR 环境下输出 ANSI 导致 JSON 解析失败。两处都让「读取失败」被降级为 unknown，阻断 wt-create。按平台契约归一化 state（单次读）并让 gh 子进程输出机器可读 JSON。
- next_action: 进入 B2_IBM 物化 I-20261208T105122Z-A；RED 测试钉住 state 映射与 ANSI 场景；dev 修改 platform-adapter；test-pre-merge 全绿后走 PR 门禁。
- revisit_trigger: 若 Gitee v5 空 state 不再覆盖 closed，改为 open+closed 两次查询并同步修订既有「一次读」测试断言。
- acceptance_criteria:
  - Gitee search_raw_issue 不再向 /search/issues 发送 state=all，且单次查询仍可发现 open 与 closed 副本
  - GitHub search_raw_issue 在 FORCE_COLOR/CLICOLOR_FORCE 环境下仍能解析 gh --json 输出
  - 读取失败仍返回 unknown/debt，绝不伪造 missing
  - wt-create 能从平台来源正常创建工位
- promotion_gate: B1 §0 广搜/锚点/二元决策完成；scope 与 raw issue 及平台评论一致；不绕过任何门禁
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1-audit
  - mode: plan-review
  - summary: 复核广搜表、三类分层、矛盾清单与四个锚点原文；判定为 bug 而非设计变更；A+D 方案不破坏「一次服务端读」既有断言。
  - verdict: pass
- promoted_issue_id: I-20261208T105122Z-A
- promoted_issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T105122Z/issues/I-20261208T105122Z-A.md
- milestone: M-20261208T105122Z-A
- session_refs:
  - tool: codebuddy
  - session_id: unavailable://current-session
  - jsonl_path: unavailable://current-session
  - role: worker
