---
candidate_id: C-20261129T083825Z-A
status: promoted
source_raw: raw-20261129T083825Z
created_at: 2026-12-07
milestone: M-20261129T083825Z-A
---

## C-20261129T083825Z-A: ACP 轮次仅对 ACP review 计数

- candidate_format_version: v2
- title: manual review 不递增/不写 ACP 轮次，MAX_ROUNDS 仅在 ACP 运行且超限时升级
- status: promoted
- design_verdict: 实现偏差
- anchor_refs: pr-review-guarded:511-548（无条件 ROUND）；pr-review-guarded:474-480,792（manual 分支）；issue 设计「ACP round accounting ... only when ACP reviewer runs」
- decision_reason: 轮次账户错放在 manual 判定前；仅 ACP 运行才计轮次即符合设计，且保留 ACP 升级保护。
- next_action: B2 物化 I-20261129T083825Z-A：递增/MAX 检查加 `_acp_available==1` 守卫，保存会话文件加 `_acp_used!=0` 守卫；新增抽取块回归测试。
- revisit_trigger: 若未来引入独立 manual 预算，另开 issue。
- acceptance_criteria:
  - manual 模式下重复调用不递增 ROUND、不写 review-session.env、不被 MAX_ROUNDS 阻断。
  - ACP 运行且超 MAX_ROUNDS 时仍 exit 2 升级。
  - 回归测试 RED 红、修复后绿。
- promotion_gate: 轮次守卫改动 + 回归测试通过；ACP 升级路径不削弱。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核控制流，确认 manual 在 ACP 判定后仍无条件计轮次，Option A 最小。
    verdict: pass
- promoted_issue_id: I-20261129T083825Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/manual-review-round-budget/raw-20261129T083825Z/issues/I-20261129T083825Z-A.md
- milestone: M-20261129T083825Z-A
- session_refs: []
