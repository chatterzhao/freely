# PRD: Gitee PR merge/close via v5 API
- issue_id: I-20261211T141830Z-A
## Goal
主平台 PR 合并后可被命令关闭；放弃路径可关闭 PR；失败 fail-closed。
## 实现方案
1. gitee-issue.py cmd_pr：merge→PUT /repos/{o}/{r}/pulls/{n}/merge；close→PATCH /repos/{o}/{r}/pulls/{n}。
2. GiteeHandler.merge_pr/close_pr 用 _write，失败返回 status=error（不 skipped）。
3. find_prs_by_raw_key 的 match 加 platform 字段。
4. pr-merge-guarded _sync_prs_across_platforms 从分支提取 raw key → find-prs-by-raw 拿 PR 号 → close-pr 传号。
## Dev-Loop Handoff
- 改动：gitee-issue.py / platform-adapter.py / pr-merge-guarded / 新测试
- RED→GREEN：test-gitee-pr-merge-close.py 4 ok；test-gitee-primary-merge-gates.py 3 ok
- 实测：pr 子命令路径 404(非403)证明权限；find-prs-by-raw ok

<!-- 增量修复：GiteeHandler 无 _write，PR merge/close 必须用 _api；已实测 close-pr 398 返回 200 closed。 -->
