# Candidates

## C-20261210T133540Z-A: wt-close 平台真相优先的收口门禁

- candidate_format_version: v2
- title: 已合并工位本地 platform_state 滞后时，用平台对账结果决定是否放行收口
- status: promoted
- decision_reason: dogfood 实测两个已 absorbed / 平台 closed 的工位因 worktree 副本 platform_state=open 被 wt-close 拦在 WTPLATFORM_MISSING；本地字段只是缓存，平台对账能力 `_local_id_open_replicas` 已存在，设计正确、 gate 判据对象错误。
- next_action: 修改 wt-close 的 platform_state gate → 新增 RED 测试 → dev 实现 → GREEN → pr-create → pr-review → pr-merge
- revisit_trigger: N/A（已 promote）
- design_verdict: 实现未完成（设计正确，gate 用本地缓存替代平台真相）
- anchor_refs:
  - docs/system/workspace/scripts/worktree/wt-close:1090
  - docs/system/workspace/scripts/worktree/wt-close:1096
  - docs/system/workspace/scripts/worktree/wt-close:1129
  - docs/system/workspace/scripts/worktree/pr-merge-guarded:770
  - docs/B1-docs/raw-20261209T060938Z/issue.md:26
  - https://github.com/chatterzhao/freely/issues/5345
  - https://gitee.com/zhaoquan/freely/issues/IL1Z9I
- acceptance_criteria:
  - 本地 platform_state=open 但平台对账 rc=0（全部 closed）时，wt-close 不进 WTPLATFORM_MISSING，继续收口并打印对账证据
  - 平台对账 rc=3（仍有 OPEN 副本）时，保持原 fail-closed 文案并拒绝收口
  - 平台对账 rc=1（平台不可读）时，保持原 fail-closed 文案并拒绝收口
  - 本地 platform_state=closed 的原路径行为不变（仍走现有对账分支）
  - `--dry-run` 与真实执行走同一判定，不出现 dry-run 通过、真实执行被拦的分叉
  - 新增测试在基线（未修）报 RED、修复后 GREEN
- promotion_gate: B1 判定继续，无覆盖者 issue；方案不触碰 fail-closed 语义
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1-audit
  - mode: single-agent
  - summary: 交叉比对 wt-close 两条 gate 分支、pr-merge 写入点与两工位实测，确认判据对象是本地缓存而非平台真相
  - verdict: pass
- promoted_issue_id: I-20261210T133540Z-A
- promoted_issue_path: docs/B2-docs/worktree/closeout-platform-truth/raw-20261210T133540Z/issues/I-20261210T133540Z-A.md
- milestone: M-20261210T133540Z-A
- session_refs: []
