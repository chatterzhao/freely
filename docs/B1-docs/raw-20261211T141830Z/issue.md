---
schema_version: '1'
local_id: raw-20261211T141830Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T141830Z-A
platform_ids:
  gitee:
    issue_id: IL28KY
    url: https://gitee.com/zhaoquan/freely/issues/IL28KY
    synced_at: ''
  github:
    issue_id: '5480'
    url: https://github.com/chatterzhao/freely/issues/5480
    synced_at: '2026-12-11T17:11:38Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T14:18:40Z'
updated_at: '2026-12-11T17:21:04Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T18:00:00Z'
closeout_note: ''
severity: P1
---

# fix: 主平台 Gitee PR 无法由命令合并或关闭，合并后 PR 永远 open

<!-- workflow_kind: fix -->

## 现象
本仓角色配置为 `FREELY_PRIMARY_PLATFORM=gitee` / `FREELY_INTAKE_PLATFORMS=github`，但主平台上的 PR 无法由任何 freely 命令合并或关闭：合并完成后主平台 PR 仍然 open，「放弃 → 关闭 PR」也没有命令可用。

## 根因
1. 适配层能力缺失：`platform-adapter.py:1449-1451` 的 `GiteeHandler.merge_pr` / `close_pr` 直接返回 `{"status":"skipped","error":"gitee PR merge via API not yet implemented"}`——不是错误，是静默跳过，调用方无法区分「已关闭」与「未实现」。
2. 调用参数语义不匹配：`pr-merge-guarded:588-615` 的 `_sync_prs_across_platforms` 跳过 github，对其余 configured 平台执行 `close-pr "$platform" "$source_branch"`（:611），而适配层 `close_pr(platform, pr_number)`（:3081）期望的是 PR 号；即使 handler 实现可用也会失败。
3. 失败被降级：`pr-merge-guarded:613-615` 对非 closed/skipped 的结果只打印 WARNING，不 fail-closed，也不记录同步债务。
4. 遍历按平台名而非角色：intake 平台本不该有 PR，却仍会被访问，产生无意义失败与噪音。

## 影响
- 主平台 PR 在合并后长期保持 open，平台状态与真实状态不一致；scan 与人都无法据此判断。
- 放弃路径没有可用的关闭 PR 命令，只能人工到平台页面操作。
- 「未实现」伪装成「跳过」，问题不会在任何门禁上暴露。

## 期望
1. 适配层补齐 gitee PR merge / close 能力；确实无法实现时必须 fail-closed 并给出可执行诊断，不得返回 skipped 让调用方当作成功。
2. `close-pr` 按 PR 号解析（可用 `find-prs-by-raw` / `fetch-pr`），不接受分支名；按角色只操作 primary 平台。
3. 关闭失败必须记为同步债务或阻断，不得只 WARNING。
4. 回归：primary=gitee 时，合并后主平台 PR 被关闭；放弃路径能关闭 PR；intake 平台不产生 PR 访问。

## 边界
- pr-merge 侧把 verdict / PR 号 / close 硬编码到 github 的问题见 raw-20261211T082251Z；本 raw 只覆盖适配层能力缺失与参数语义不匹配。
- 不得用原始 gh/curl 绕过适配层补能力。

## 证据
- docs/system/workspace/scripts/sync/platform-adapter.py:1449-1451（Gitee merge_pr/close_pr 未实现，返回 skipped）
- docs/system/workspace/scripts/sync/platform-adapter.py:3081（close_pr 期望 PR 号）
- docs/system/workspace/scripts/worktree/pr-merge-guarded:588-615（按平台名遍历、传分支名、失败仅 WARNING）
- .freely/config.toml：FREELY_PRIMARY_PLATFORM=gitee、FREELY_INTAKE_PLATFORMS=github

> **Freely 治理**：这是 raw issue `raw-20261211T141830Z`。实现前请用 `wt-create --raw-key 20261211T141830Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
