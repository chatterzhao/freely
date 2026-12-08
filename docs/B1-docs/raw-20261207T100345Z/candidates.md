---
candidate_id: C-20261207T100345Z-A
status: absorbed
source_raw: raw-20261207T100345Z
created_at: 2026-12-08
milestone: M-20261207T100345Z-A
---
## C-20261207T100345Z-A: 跨平台契约单一真源 + 门禁接线
- candidate_format_version: v2
- title: 建单一真源契约、修 CP-005、CP-007 契约断言、清理存量、门禁 fail-closed 接线
- milestone: M-20261207T100345Z-A
- status: promoted
- status: absorbed
absorbed_into: I-20261207T100345Z-A
promoted_issue_id: I-20261207T100345Z-A
- promoted_issue_path: docs/B2-docs/gate/cross-platform-contract-gate/raw-20261207T100345Z/issues/I-20261207T100345Z-A.md
- design_verdict: 实现不完整（有设计未接线）
- anchor_refs: raw-20261202T095732Z PRD, cross-platform-gate.py:27/147, bin/test-all:110, pr-create-guarded:139, AGENTS.md
- decision_reason: 约束既没进 AI 必读上下文也没接 fail-closed 门禁，导致反复踩坑；接线 + 单一真源可系统性修复。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: 门禁架构或跨平台契约变更。
- non_goals: 不实现三平台实测（需用户在 Windows/macOS/Linux 各跑）；不放宽任何既有规则；不清理 36 个 CP-007 存量 .py（单独 tracked）。
- acceptance_criteria:
  - AC-1: gate 在 CI_CORE 与 pr-create 实际执行，违规 diff 无法合并。
  - AC-2: CP-005 纠正后裸 bash+.sh 被检出、wbs.bash() 合规、bash -c/-n 不误报。
  - AC-3: 单一真源文档存在且被 AGENTS.md/workflow skill 引用。
  - AC-4: 4 个 CP-001 存量违规清零（不放宽规则）；CP-007 为契约规则待存量清理后启用。
  - AC-5: 提供 freely check-cross-platform 命令。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实，范围按可验证价值收敛，CP-007 存量以契约规则形式渐进，不放宽规则。
- promoted_issue_id: I-20261207T100345Z-A
- promoted_issue_path: docs/B2-docs/gate/cross-platform-contract-gate/raw-20261207T100345Z/issues/I-20261207T100345Z-A.md
- milestone: M-20261207T100345Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
