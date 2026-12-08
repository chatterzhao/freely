---
candidate_id: C-20261208T155539Z-A
status: promoted
source_raw: raw-20261208T155539Z
created_at: 2026-12-08
milestone: M-20261208T155539Z-A
---
## C-20261208T155539Z-A: doctor 源码模式豁免
- candidate_format_version: v2
- title: source mode skips installed-state check
- status: promoted
- design_verdict: 实现缺失
- anchor_refs: IL03NV 原文；install_state.py
- decision_reason: 源码模式无安装产物，MISMATCH 是误报。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: install_state 语义变更。
- non_goals: 不改安装模式 fail-closed；不改打包逻辑。
- acceptance_criteria: [AC-1: 源码模式 check_state ok=True mode=source, AC-2: 安装模式仍严格]
- promotion_gate: self-review pass
- open_questions: []
- acceptance_reviews: [{round: 1, reviewer: self-review, mode: inline, verdict: pass, summary: 最小改动，安装模式不变}]
- promoted_issue_id: I-20261208T155539Z-A
- promoted_issue_path: docs/B2-docs/gate/doctor-source-mode/raw-20261208T155539Z/issues/I-20261208T155539Z-A.md
- milestone: M-20261208T155539Z-A
- session_refs: [{tool: codebuddy, session_id: current, jsonl_path: unavailable://session-api, role: worker}]
