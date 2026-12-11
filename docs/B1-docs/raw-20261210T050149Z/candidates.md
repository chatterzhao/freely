# Candidates

## C-20261210T050149Z-A: 关闭路径统一释放 doing 标签

- candidate_format_version: v2
- title: 任何关闭入口、无本地 claim 时关闭后双平台都不再带 doing
- status: promoted
- decision_reason: 历史 fix 只在调用点释放，关闭核心未接入；no_local_claim 拦截 + Gitee 404 导致残留
- next_action: 在 close_issue / close_dropped / _close_from_truth / raw_lifecycle_effects 成功路径内幂等释放 doing + RED 测试
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - close_issue 成功返回后自动释放各平台 doing 标签
  - 本地无 claim 记录时关闭仍能释放（关闭动作即授权）
  - Gitee remove_label 404 / Labels not found 归一化为已释放，重复释放成功
  - close_dropped / _close_from_truth / raw_lifecycle_effects close-platforms/close-linked 同样释放
  - 回归测试：无 claim 关闭双平台清 doing；重复释放不报错
- promotion_gate: B1 判定继续，无覆盖者
- open_questions: []
- design_verdict: 实现未完成（关闭核心未接入释放，且无 claim/404 两处 fail）
- anchor_refs:
  - docs/system/workspace/scripts/sync/platform-adapter.py:1895
  - docs/system/workspace/scripts/sync/platform-adapter.py:1931
  - docs/system/workspace/scripts/sync/platform-adapter.py:1622
  - docs/system/workspace/scripts/sync/platform-adapter.py:1202
  - docs/system/workspace/scripts/lifecycle/raw_lifecycle_effects.py:91
- promoted_issue_id: I-20261210T050149Z-A
- promoted_issue_path: docs/B2-docs/platform-sync/doing-release-on-close/raw-20261210T050149Z/issues/I-20261210T050149Z-A.md
- milestone: M-20261210T050149Z-A
- session_refs: []
