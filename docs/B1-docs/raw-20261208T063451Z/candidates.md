---
candidate_id: C-20261208T063451Z-A
status: promoted
source_raw: raw-20261208T063451Z
created_at: 2026-12-08
milestone: M-20261208T063451Z-A
---
## C-20261208T063451Z-A: B0 平台广搜与多 issue 治理
- candidate_format_version: v2
- title: 跨平台 open issue 搜索 + B0 §0 扩展示模板
- milestone: M-20261208T063451Z-A
- status: promoted
- promoted_issue_id: I-20261208T063451Z-A
- promoted_issue_path: docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/issues/I-20261208T063451Z-A.md
- design_verdict: 设计不完整
- anchor_refs: SKILL.md:71, platform-adapter.py search_raw_issue, gitee-issue.py search, IL1AFO dry-run
- decision_reason: B0 缺平台维度导致重复立项与 claim 未证伪。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 平台搜索原语或 B0 治理哲学变更。
- non_goals: 不改 raw-key 身份检索；不重做本地广搜；不做平台写操作。
- acceptance_criteria:
  - AC-1: search_all_platform_open_issue + 意图编译层，unknown 不当空结果。
  - AC-2: B1 skill §0 含平台广搜表、claim 证伪、三态治理、治理动作追问。
  - AC-3: 真实 dry-run 两平台 ok 且含至少一条命中与治理决策。
  - AC-4: 身份检索与标题规范化不回退。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 依赖的 Gitee v5 搜索原语已落地；不引入硬门禁。
- session_refs:
  - tool: codebuddy
  - session_id: current
