# Candidates

## C-20261211T073616Z-A: doing 标签 API + 时间可观测 + 接管刷新

- candidate_format_version: v2
- title: 统一 doing 标签读/打/摘/接管与 doing_since 生产者
- status: promoted
- decision_reason: 平台标签时间不可读且重复 add 幂等，导致「已被他人接手」不可判定、多人重复认领；merge_lane 的 doing_since 无生产者。
- next_action: B2 物化 I-* → RED → 实现 → GREEN → PR 生命周期
- revisit_trigger: 若平台不再提供标签事件时间，需重审 fail-closed 策略。
- acceptance_criteria:
  - doing_label_events 从平台事件推导 has_doing/labeled_at/removed_at，最新事件优先
  - 读失败返回 degraded 且 has_doing=None，绝不伪造 absence
  - takeover = release + claim（remove→add）并写审计
  - doing_since 返回最新 doing 时间，跳过 degraded 平台
  - freely doing-api / doing-since CLI 可用
- promotion_gate: B1 判定继续；平台事件 API 已实证；无覆盖者。
- design_verdict: bug + 缺失协调能力
- anchor_refs:
  - docs/system/workspace/scripts/sync/platform-adapter.py:1916,1955,2044
  - docs/system/workspace/scripts/runtime/merge_lane.py:43
  - https://github.com/chatterzhao/freely/issues/5394
- promoted_issue_id: I-20261211T073616Z-A
- promoted_issue_path: docs/B2-docs/platform/doing-label-api/raw-20261211T073616Z/issues/I-20261211T073616Z-A.md
- milestone: M-20261211T073616Z-A
- session_refs: []
