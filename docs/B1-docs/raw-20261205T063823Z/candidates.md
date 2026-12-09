---
candidate_id: C-20261205T063823Z-A
status: promoted
source_raw: raw-20261205T063823Z
created_at: 2026-12-05
milestone: M-20261205T063823Z-A
---
## C-20261205T063823Z-A: 外部 issue 收养
- candidate_format_version: v2
- title: issue-adopt 入口 + 铸造 raw-key + 物化 B1
- milestone: M-20261205T063823Z-A
- status: promoted
- promoted_issue_id: I-20261205T063823Z-A
- promoted_issue_path: docs/B2-docs/platform/external-issue-adoption/raw-20261205T063823Z/issues/I-20261205T063823Z-A.md
- design_verdict: 实现未完成
- anchor_refs: task-lifecycle-scan.py, raw_title_contract.py, LAWS §2C
- decision_reason: 无 raw-key 的外部 issue 被扫描跳过，无法进入 B1。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 平台发现流程变更。
- non_goals: 不改 CONSTITUTION/PROJECT_INTENT；不破坏已有标题规范化与 I-* 保护。
- acceptance_criteria:
  - AC-1: 发现时铸造 raw-key（时间戳，不从 created_at 猜）。
  - AC-2: 规范标题 + 平台写只走 adapter。
  - AC-3: 物化本地 B1 文档 + 平台 comment 留证。
  - AC-4: 已有身份的 issue 拒绝收养（fail-closed），现有行为不回退。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 根因明确，写入失败不落本地文档。
- session_refs:
  - tool: codebuddy
  - session_id: current
