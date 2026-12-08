---
candidate_id: C-20261208T083630Z-A
status: promoted
source_raw: raw-20261208T083630Z
created_at: 2026-12-08
milestone: M-20261208T083630Z-A
---
## C-20261208T083630Z-A: develop 脏守卫 + 原子 commit
- candidate_format_version: v2
- title: develop clean 前置守卫 + issue-sync 原子提交回滚 + 封装引导
- milestone: M-20261208T083630Z-A
- status: promoted
- promoted_issue_id: I-20261208T083630Z-A
- promoted_issue_path: docs/B2-docs/gate/develop-dirty-guard/raw-20261208T083630Z/issues/I-20261208T083630Z-A.md
- design_verdict: 实现不完整
- anchor_refs: pr-merge-guarded:669/881/950, AGENTS 速查表, raw-20261114T033013Z
- decision_reason: 孤儿 staged 阻塞所有后续合并；提交失败不留残状态。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: pr-merge 门禁或 issue-sync 流程变更。
- non_goals: 不重叠 raw-20261208T080623Z / raw-20261204T134806Z / raw-20261128T135604Z。
- acceptance_criteria:
  - AC-1: 进入 pr-merge 时 develop 脏 → 拒绝并引导封装命令。
  - AC-2: issue-sync add/commit 失败 → rollback 无孤儿 staged。
  - AC-3: develop 脏/PR 落后/PR 被抢三场景报错含 freely 封装命令。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 根因清晰，修复点对应三个期望，不重叠其它 raw。
- promoted_issue_id: I-20261208T083630Z-A
- promoted_issue_path: docs/B2-docs/gate/develop-dirty-guard/raw-20261208T083630Z/issues/I-20261208T083630Z-A.md
- milestone: M-20261208T083630Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
