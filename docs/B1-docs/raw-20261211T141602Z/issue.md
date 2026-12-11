---
schema_version: '1'
local_id: raw-20261211T141602Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T141602Z-A
platform_ids:
  gitee:
    issue_id: IL28KK
    url: https://gitee.com/zhaoquan/freely/issues/IL28KK
    synced_at: ''
  github:
    issue_id: '5467'
    url: https://github.com/chatterzhao/freely/issues/5467
    synced_at: '2026-12-11T16:14:45Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T14:16:02Z'
updated_at: '2026-12-11T16:28:28Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T16:30:00Z'
closeout_note: ''
severity: P0
---

# fix: gitee /search/issues 403 makes every wt-create fail-closed

## 根因
`GiteeHandler.search_raw_issue()`（docs/system/workspace/scripts/sync/platform-adapter.py:1289）走 `gitee-issue.py search --q ...`，其 Gitee v5 `GET /search/issues` 端点对仓库级私人令牌返回 `HTTP 403: 仓库级私人令牌无权执行此操作`。`search_issues()` 因此返回 None → `_discover_one()` 返回 `unknown/search_unreadable` → `raw_reconciliation.py:283` 报 `primary_unreadable` → `wt-create` 直接拒绝。

实测：`gitee-issue.py --repo zhaoquan/freely list --state open` 正常返回 20 条（含 IL2606 = raw-20261211T082103Z），但 `search --q raw-20261211T082103Z` 必现 403。令牌无 search 权限，但 list/get/create 可用。

## 影响
- 本机任何 raw 的 `wt-create` 都被阻断（primary gitee 不可读），dogfood 循环完全停滞，`task-source-scan` 同步降级为 `platform_health=degraded`。
- 这不是"平台不可达"，而是"搜索能力缺失"被误判成"无法确认事实"，导致全仓 fail-closed。
- 角色模式（gitee primary / github intake）下更致命：主仓读不了，intake 再健康也无用。

## 期望
1. `GiteeHandler.search_issues()` 在 `search` 返回 403/无权限时，回退到已可用的 `list`（`gitee-issue.py list --state open|closed`）在本地按标题/body 过滤；回退必须写明确 diagnostics，禁止静默降级。
2. 区分"凭证/权限不足"与"网络不可达"：前者给出可执行指引（升级令牌作用域或使用 list 回退），后者才是 unknown/debt。
3. `raw-issue-pull` 的鸡生蛋问题：当本地无 raw 目录时，允许从平台按已知 id 直接拉取（`gitee-issue.py get <id>` 可用），不要强制先有工位。
4. 回归：令牌仅具仓库级权限时，`feedback → wt-create → pr-create-guarded → pr-merge-guarded → wt-close` 全链路可走完，且 receipt 标注 search 回退。

## 边界
- 不放宽 `primary_unreadable` 的 fail-closed 语义：真正不可读仍必须阻断；只补"有等效可读路径"的回退。
- 不读取/打印令牌内容。
- 不改 GitHub 侧权限假设。

## 证据
- `gitee-issue.py search` 实测：`GET /search/issues failed: HTTP 403`（仓库级私人令牌无权执行此操作）。
- `platform-adapter.py:1246-1250`（search_issues -> None）、`:1289-1310`（search_raw_issue）、`:2424-2445`（_discover_one）、`:2441`（search_unreadable）。
- `lifecycle/raw_reconciliation.py:283`（primary_unreadable -> decision=block）。

> **Freely 治理**：这是 raw issue `raw-20261211T141602Z`。实现前请用 `wt-create --raw-key 20261211T141602Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
