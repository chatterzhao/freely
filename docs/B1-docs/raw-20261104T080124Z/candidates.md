---
candidate_id: C-20261104T080124Z-A
status: promoted
source_raw: raw-20261104T080124Z
created_at: 2026-11-04
milestone: M-20261104T080124Z-A
---
## C-20261104T080124Z-A: Probe 定位与桥接契约
- candidate_format_version: v2
- title: PROJECT_INTENT 定位 + 单一 schema + checker
- milestone: M-20261104T080124Z-A
- status: promoted
- promoted_issue_id: I-20261104T080124Z-A
- promoted_issue_path: docs/B2-docs/runtime/tauri-probe/raw-20261104T080124Z/issues/I-20261104T080124Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IKSWBO, PROJECT_INTENT, check_probe_bridge.py
- decision_reason: 定位不清导致 Rust 投入无法评估，三份契约漂移。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: GUI/Probe 产品决策变更。
- non_goals: 不删除 src-tauri/；不重写 Rust/TS 运行时实现。
- acceptance_criteria:
  - AC-1: PROJECT_INTENT 明确 Probe 定位与 Rust 范围。
  - AC-2: 单一 schema 存在，checker 三源对齐。
  - AC-3: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 保留 Probe 但明确非核心运行时，契约收敛为真源。
- session_refs:
  - tool: codebuddy
  - session_id: current
