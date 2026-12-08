---
candidate_id: C-20261208T161439Z-A
status: promoted
source_raw: raw-20261208T161439Z
created_at: 2026-12-08
milestone: M-20261208T161439Z-A
---
## C-20261208T161439Z-A: doctor install_state 源码模式豁免
- candidate_format_version: v2
- title: dev 模式 not_applicable 输出
- milestone: M-20261208T161439Z-A
- status: promoted
- promoted_issue_id: I-20261208T161439Z-A
- promoted_issue_path: docs/B2-docs/runtime/doctor-install-state/raw-20261208T161439Z/issues/I-20261208T161439Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IL03NV, runtime/freely install-state identity
- decision_reason: 源码模式误报 out-of-sync 误导用户。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: install-state 校验策略变更。
- non_goals: 不改 install-state-check.py；安装版仍严格校验。
- acceptance_criteria:
  - AC-1: 源码 checkout 输出 not_applicable 与指引。
  - AC-2: 安装版仍报 MISMATCH。
  - AC-3: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 仅 UX 豁免，不放宽安装版校验。
- session_refs:
  - tool: codebuddy
  - session_id: current
