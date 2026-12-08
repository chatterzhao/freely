---
candidate_id: C-20261104T080132Z-A
status: promoted
source_raw: raw-20261104T080132Z
created_at: 2026-11-04
milestone: M-20261104T080132Z-A
---
## C-20261104T080132Z-A: 主状态写点原子化与 corrupt 判定
- candidate_format_version: v2
- title: workcell 状态原子写 + 版本/写入者字段 + 读侧 corrupt 判定
- status: promoted
- design_verdict: 实现不完整（与 brainstorms §0 一致）
- anchor_refs: quality/test-evidence.py:100/109；runtime/freely:8763（裸写）、15239（mktemp+mv）
- decision_reason: 原子写能力已存在但只覆盖部分写点；崩溃半写与并发覆盖需收口。
- next_action: B2 → RED → dev → GREEN → PR → merge → wt-close。
- revisit_trigger: 若所有状态写点已统一原子化则重新审视。
- non_goals: 全量 env 文件 schema 化；SQLite 单写者改造；改既有 env 读取契约。
- acceptance_criteria:
  - AC-1: workcell-state 写走 mktemp+mv，含 schema_version/writer_pid/updated_at。
  - AC-2: 读侧检测到缺失/非法版本时进入显式 corrupt 状态，不静默回默认值。
  - AC-3: 回归测试覆盖原子写与 corrupt 判定，既有 runtime 测试不回归。
- promotion_gate: B1 §0 二元决策=继续；锚点可逐字命中。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: scope 收窄到现状未覆盖的写点，复用已验证模式。
- promoted_issue_id: I-20261104T080132Z-A
- promoted_issue_path: docs/B2-docs/runtime/state-atomic/raw-20261104T080132Z/issues/I-20261104T080132Z-A.md
- milestone: M-20261104T080132Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
