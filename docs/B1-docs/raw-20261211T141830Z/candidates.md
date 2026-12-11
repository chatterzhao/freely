# Candidates — raw-20261211T141830Z
## C-20261211T141830Z-A: 补齐 Gitee PR merge/close 并修正 close-pr 传参
- candidate_format_version: v2
- title: Gitee v5 PR merge/close 能力 + close-pr 按 PR 号解析 + 失败阻断
- status: promoted
- decision_reason: 主平台 PR 合并后永远 open，根因是 Gitee adapter 返回 skipped 且 close-pr 传分支名而非 PR 号。
- next_action: B2 物化 I-* → 测试 → 提交 → pr-create
- revisit_trigger: 无
- acceptance_criteria:
  - gitee-issue.py pr merge/close 子命令用 v5 API
  - GiteeHandler.merge_pr/close_pr 真实写、失败返回 error 不 skipped
  - find-prs-by-raw match 带 platform 字段
  - _sync_prs_across_platforms 按 PR 号关闭
  - 4 个单测 + 既有回归过
- promotion_gate: B1 判定继续；不放宽门禁。
- open_questions: []
- design_verdict: 能力缺口
- anchor_refs:
  - docs/system/workspace/scripts/sync/platform-adapter.py:1547,3081,2973
  - docs/system/workspace/scripts/worktree/pr-merge-guarded:624
- promoted_issue_id: I-20261211T141830Z-A
- promoted_issue_path: docs/B2-docs/platform/gitee-pr-close/raw-20261211T141830Z/issues/I-20261211T141830Z-A.md
- milestone: M-20261211T141830Z-A
- session_refs: []

<!-- 增量修复：GiteeHandler 无 _write，PR merge/close 必须用 _api；已实测 close-pr 398 返回 200 closed。 -->
