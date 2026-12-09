---
candidate_id: C-20261209T083444Z-A
status: promoted
source_raw: raw-20261209T083444Z
created_at: 2026-12-09
milestone: M-20261209T083444Z-A
---

## C-20261209T083444Z-A: replica 副本跨状态发现 + 未登记副本诊断

- candidate_format_version: v2
- title: replica 副本跨状态发现 + 未登记副本诊断
- status: promoted
- design_verdict: 实现偏差
- anchor_refs: docs/system/workspace/scripts/lifecycle/raw_reconciliation.py:163（fingerprint_no_labels 注释）；bin/issue-sync.d/cmd-close.sh:84（raw-key 搜索先例）；bin/issue-sync.d/lib-platform.sh `_gitee_resolve_issue_number`
- decision_reason: 死锁根因是 `_gitee_find_by_local_id` 只搜 open 状态，已关闭/陈旧副本不可发现不可刷新；修正发现范围即可让 `issue-sync update` 真正修复 reconcile，令 suggested_command 诚实。门禁补 `unregistered_replica` 诊断替代沉默 skipped。
- next_action: B2 物化 I-20261209T083444Z-A（prd/pre-tests/tasks/IDN）→ dev 实现跨状态发现 + 未登记诊断 + 单测 → test → pr → merge
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - `_gitee_find_by_local_id` 跨状态（open+closed，分页）发现 raw-key 副本，`issue-sync update` 不再对已关闭/陈旧 gitee 副本 `skipped`，能刷新并登记
  - 门禁对「配置平台存在平台副本但本地 platform_ids 未登记」输出 `unregistered_replica` 诊断（含 suggested_command）
  - 单测覆盖跨状态发现逻辑与未登记诊断
  - 不改动 reconcile labels 比较语义（labels 双源已由 fingerprint_no_labels 缓解，记为设计债）
- promotion_gate: 上述四条可由离线单测与纯函数覆盖，不依赖真实平台写
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: plan-subagent
  - summary: 死锁根因（open-only 搜索）已由实测 raw-20261209T023737Z gitee 已 closed 佐证；方案只扩大发现范围，风险低
  - verdict: pass
- promoted_issue_id: I-20261209T083444Z-A
- promoted_issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/issues/I-20261209T083444Z-A.md
- milestone: M-20261209T083444Z-A
- session_refs: []
