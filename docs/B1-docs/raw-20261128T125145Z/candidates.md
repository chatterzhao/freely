---
candidate_id: C-20261128T125145Z-A
status: promoted
source_raw: raw-20261128T125145Z
created_at: 2026-11-28
milestone: M-20261128T125145Z-A
---

## C-20261128T125145Z-A: dropped 判定文档的 PR 合法通道

- candidate_format_version: v2
- title: pr-create Step 0b 放行 docs-only 的 dropped 判定 PR
- status: promoted
- design_verdict: 实现偏差
- anchor_refs:
  - docs/system/workspace/scripts/worktree/pr-create-guarded:55-103（Step 0b 只认 absorbed）
  - docs/system/workspace/scripts/quality/governance-merge-gate:1065-1084（dropped + 代码为 0 已放行）
  - fix/raw-20260717T121710Z-cluster-drop-verdict（14 文档 / 469 行被判死在本地）
- decision_reason: 下游门禁已承认 dropped 判定文档可合并，上游创建门禁未给入口；判据应看「是否夹带代码」而非 phase 名称。
- acceptance_criteria:
  - dropped + 纯治理文档 → 放行，输出 `phase_state=dropped (docs-only closeout) ✓`。
  - dropped + 任一代码路径 → fail-closed，提示列出代码文件。
  - absorbed → 行为不变（仍做 replica 对账）；proposed → 仍拒绝。
  - 治理文档白名单与 `governance-merge-gate` 保持单源，单元测试锁死一致性。
- promotion_gate: 实证 cluster-drop 工位被 Step 0b 阻断（rc=1）且无封装替代路径。
- next_action: B2 → RED → dev。
- revisit_trigger: 若未来允许 dropped 夹带文档以外的产物（如证据日志），重新审视白名单。
- open_questions: []
- acceptance_reviews:
  - reviewer: main-agent
  - mode: B0-five-layer-audit
  - verdict: pass
- promoted_issue_id: I-20261128T125145Z-A
- promoted_issue_path: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261128T125145Z/issues/I-20261128T125145Z-A.md
- milestone: M-20261128T125145Z-A
- session_refs: []
