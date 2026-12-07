---
candidate_id: C-20261201T092635Z-A
status: promoted
source_raw: raw-20261201T092635Z
created_at: 2026-12-07
milestone: M-20261201T092635Z-A
---

## C-20261201T092635Z-A: test-all 逐用例耗时统计与 Top-N

- candidate_format_version: v2
- title: bin/test-all 逐用例记录耗时 + SUMMARY 附近打印 Top-N + 可选 --timings-report 对比
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: bin/test-all:223,234（计时）；bin/test-all:238-240（成功即删）；bin/test-all:266（SUMMARY 契约）
- decision_reason: 逐用例计时已有但未持久化；落盘 + Top-N + 可选对比最小且不改断言。
- next_action: B2 物化 I-20261201T092635Z-A：改 bin/test-all 加记录/Top-N/--timings-report；新增回归测试；RED→dev→GREEN。
- revisit_trigger: 若需跨分支 CI 集中汇聚耗时，另开 issue（需服务端存储）。
- acceptance_criteria:
  - 连续两次 `bin/test-all --ci` 产出 timings 文件且含全部用例记录。
  - `[test-all] verified subset` 与 `SUMMARY:` 行契约不变。
  - 慢用例可见耗时排名（Top-N）。
- promotion_gate: 功能 + 回归测试通过，SUMMARY/verified subset 行不破坏。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核计时现有逻辑与 SUMMARY 契约，确认实现未完成、Option A 最小。
    verdict: pass
- promoted_issue_id: I-20261201T092635Z-A
- promoted_issue_path: docs/B2-docs/runtime/test-all-timings/raw-20261201T092635Z/issues/I-20261201T092635Z-A.md
- milestone: M-20261201T092635Z-A
- session_refs: []