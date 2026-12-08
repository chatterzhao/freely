---
candidate_id: C-20261206T015117Z-A
status: absorbed
source_raw: raw-20261206T015117Z
created_at: 2026-12-06
milestone: M-20261207T103836Z-A
---

## C-20261206T015117Z-A: wt-create 失败清理 + 自身残留自恢复（absorbed）

- candidate_format_version: v2
- title: wt-create 部分失败重跑时正确处理 doing（原方案 absorb 到 upstream doing 生命周期）
- status: absorbed
- design_verdict: 实现未完成
- anchor_refs: wt-create:414-452（认领块）；platform-adapter.py:1140-1211（claim/release）；freely_lock.py:40 process_alive
- decision_reason: 执行中从平台拉取最新实现发现 develop 已合并 I-20261207T103836Z-A（doing-status-readonly，提交 5dc1f8f05 / merge 9b489edf6），其 wt-claim-decision + doing-status/handoff/abandon + 本地归属记录已承接本 raw 的全部诉求（只读解耦、同机归属、重跑 resume、交接/放弃）。本工位原拟的 claim_record.py + EXIT 清理与之重复，故吸收，不落地第二套实现。
- absorbed_into: I-20261207T103836Z-A
- promoted_issue_id: I-20261207T103836Z-A
- promoted_issue_path: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/issues/I-20261207T103836Z-A.md
- next_action: 无（absorbed）；可选后续：在 upstream 认领生命周期上补“失败即释放 doing”的 EXIT 兜底，另开 candidate。
- revisit_trigger: 若 upstream resume 语义无法覆盖“失败后换设备/换会话重试”的真实场景，再评估失败释放。
- acceptance_criteria: 已由 I-20261207T103836Z-A 覆盖（doing-status 只读、本地归属、resume、handoff、abandon）。
- promotion_gate: n/a（absorbed）
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 核对 develop 5dc1f8f05 的 doing 生命周期实现，确认覆盖本 raw，判定 absorbed。
    verdict: pass
- milestone: M-20261207T103836Z-A
- session_refs: []
