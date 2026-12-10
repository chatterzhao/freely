---
candidate_id: C-20261210T105100Z-A
status: promoted
source_raw: raw-20261210T105100Z
created_at: 2026-12-10
milestone: M-20261210T105100Z-A
---

## C-20261210T105100Z-A: scan 去除 platform-open 项双报并纠正 station 路由

- candidate_format_version: v2
- title: task-source-scan 去重 platform-open 项（1a_fresh 与 1c_platform_only）并修正 station 路由
- status: promoted
- design_verdict: bug（与 brainstorms.md §0 判定一致）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:190（_detect_station 缺少 1c_platform_only）
  - docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:1115-1138（1c 循环与主循环 1a_fresh 双报）
- decision_reason: 同一「platform OPEN 且本地无 docs」在两条路径各报一次，且 1c 被兜底误标为收口，导致 summary 翻倍、Manager 误派收口。用 all_keys 成员判定去重 + 1c 归入 B1_proposed 路由，改动最小且根除双报。
- next_action: 进入 B2 物化 I-* 与 pre-tests；然后 dev 修改 task-lifecycle-scan.py + 补 scan 测试断言。
- revisit_trigger: 若 scan 输出又出现同 key 多 station 或 total 与去重后 key 数不一致，重新审视去重逻辑。
- acceptance_criteria:
  - 对「platform OPEN 且本地无 docs」的 raw key，scan 只产出 1 条 station=B1_proposed 的 item，不再出现 station=收口 的重复项。
  - scan summary 的 total/ready 不再把同一 key 计两遍。
  - `_detect_station` 对 1c_platform_only 返回 B1_proposed。
  - 现有 `test-freely-task-source-scan*` 全绿，并新增去重/路由断言。
- promotion_gate: 实现修改完成且新增测试断言通过（RED→GREEN）。
- open_questions: []
- acceptance_reviews:
  - reviewer: reviewer_01
  - mode: plan-subagent
  - summary: 确认 1a_fresh 与 1c_platform_only 同源、all_keys 是平台 key 超集、去重不丢任何场景。
  - verdict: pass
- promoted_issue_id: I-20261210T105100Z-A
- promoted_issue_path: docs/B2-docs/runtime/scan/raw-20261210T105100Z/issues/I-20261210T105100Z-A.md
- milestone: M-20261210T105100Z-A
- session_refs: []