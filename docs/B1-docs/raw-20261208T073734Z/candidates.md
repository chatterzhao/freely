---
candidate_id: C-20261208T073734Z-A
status: promoted
source_raw: raw-20261208T073734Z
created_at: 2026-12-08
milestone: M-20261208T073734Z-A
---
## C-20261208T073734Z-A: PR 生命周期认领协调（pr_create_with_claim + 适配层参数）

- candidate_format_version: v2
- title: pr_create_with_claim 三态认领 + 适配层暴露 PR 生命周期参数
- milestone: M-20261208T073734Z-A
- status: promoted
- promoted_issue_id: I-20261208T073734Z-A
- promoted_issue_path: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/issues/I-20261208T073734Z-A.md
- design_verdict: 实现缺失 + 实现偏差
- anchor_refs: platform-adapter.py:1272(claim_doing), :965(Gitee create_pr), #4835, #5007
- decision_reason: PR 认领是 #4835 的 PR 延伸；Gitee 原子 labels + GitHub 两步 + 二次确认统一三态，适配层能力对齐平台。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: 平台 PR API 能力变化；doing 语义变化。
- non_goals: 不重做 issue doing 租约；不改 Gitee API 通道重构；不改合并串行语义。
- acceptance_criteria:
  - AC-1: Gitee create_pr 支持 labels 参数，创建即原子打 doing。
  - AC-2: GitHub create→add_label 两步可走通，并二次查询确认持有。
  - AC-3: pr_create_with_claim 返回三态 acquired/claimed/degraded 正确。
  - AC-4: 既有 pr-create-guarded / 平台 PR 流程回归不破。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实（多设备抢合并 + 适配层能力滞后），修法集中且可单测。
- promoted_issue_id: I-20261208T073734Z-A
- promoted_issue_path: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/issues/I-20261208T073734Z-A.md
- milestone: M-20261208T073734Z-A
- session_refs:
  - tool: deepseek-harness
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker