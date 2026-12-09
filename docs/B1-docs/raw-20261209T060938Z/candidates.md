---
candidate_id: C-20261209T060938Z-A
status: promoted
source_raw: raw-20261209T060938Z
created_at: 2026-12-09
milestone: M-20261209T060938Z-A
---

## C-20261209T060938Z-A: doing 认领 session 归属

- candidate_format_version: v2
- title: doing 认领按 session 判归属，release-doing 补校验防抢
- status: promoted
- design_verdict: 实现已在 develop，本 candidate 经自身 I-* issue 完成治理收口
- anchor_refs: docs/B1-docs/raw-20261209T104357Z/issue.md（同诉求原始设计）；platform-adapter.py:claim_ownership_decision / release_doing（已实现）；docs/B2-docs/platform/doing-claims/raw-20261209T104357Z/issues/I-20261209T104357Z-A.md（已合并 owner）
- decision_reason: 104357Z 已实现 session 归属判定、无记录阻塞、--human-authorized takeover 与审计，本 raw 验收逐条被覆盖；新开实现会造成双源。
- next_action: 经 I-20261209T060938Z-A 完成 B2 收口 → PR 门禁合并 → wt-close
- revisit_trigger: 若出现 owner 未覆盖的新诉求（如操作日志超时回收）再新开 issue
- acceptance_criteria:
  - B1 本地留可搜索的 absorbed 记录与证据
  - 双平台 raw 副本关闭
- promotion_gate: 记录已提交并经 PR 合并；promote-finalize 幂等
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: plan-subagent
  - summary: 逐条比对 104357Z 实现与本 raw 验收，确认完全覆盖，判定 absorbed
  - verdict: pass
- promoted_issue_id: I-20261209T060938Z-A
- promoted_issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/issues/I-20261209T060938Z-A.md
- milestone: M-20261209T060938Z-A
- session_refs: []
