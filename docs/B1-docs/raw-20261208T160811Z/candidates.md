---
candidate_id: C-20261208T160811Z-A
status: promoted
source_raw: raw-20261208T160811Z
created_at: 2026-12-08
milestone: M-20261208T160811Z-A
---
## C-20261208T160811Z-A: init 同步运行时工具
- candidate_format_version: v2
- title: 同步 bin/scripts/agents 目录
- milestone: M-20261208T160811Z-A
- status: promoted
- promoted_issue_id: I-20261208T160811Z-A
- promoted_issue_path: docs/B2-docs/runtime/init-runtime-sync/raw-20261208T160811Z/issues/I-20261208T160811Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IL03NO, sync_project_tooling_from_source
- decision_reason: 缺运行时目录导致身份解析失败、doctor 不可用。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 运行时目录结构变更。
- non_goals: 不改身份解析逻辑；self-host 不重复拷贝。
- acceptance_criteria:
  - AC-1: 三目录同步进新项目。
  - AC-2: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 直接补齐运行时依赖，保留 self-host 短路。
- session_refs:
  - tool: codebuddy
  - session_id: current
