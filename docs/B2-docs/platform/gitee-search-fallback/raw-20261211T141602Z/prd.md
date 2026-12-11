# PRD: Gitee search 403 fallback to available list read

- issue_id: I-20261211T141602Z-A

## Goal

让仓库级 Gitee token（无 /search/issues 权限）仍能完成 wt-create / raw-issue-pull，
同时保持健康 token 的 server-side search 性能与失败读的 fail-closed 语义。

## 实现方案

1. `GiteeHandler.search_issues`（docs/system/workspace/scripts/sync/platform-adapter.py）：
   - search 返回成功 → 原逻辑不变（server-side，单次读）。
   - search 返回 `returncode != 0` 且 stdout/stderr 含 `403`/`无权`/`permission` → 调 `_search_issues_via_list`，并打印 stderr diagnostics。
   - 其他失败（transport/timeout）→ 仍返回 None。
2. 新增 `GiteeHandler._search_issues_via_list(keywords, state)`：
   - 分页 `gitee-issue.py list --state open|closed --per-page 100 --page N`，最多 20 页。
   - 本地大小写不敏感过滤 `keywords` 命中 title 或 body。
   - 返回与 search_issues 一致的 normalized entries `{number,title,url,state,repo}`。
   - 任一读失败返回 None（unknown，非 no-hit）。

## Dev-Loop Handoff

- 唯一改动文件：`docs/system/workspace/scripts/sync/platform-adapter.py`
- 新增 AT：`docs/system/workspace/scripts/tests/test-gitee-search-403-list-fallback.py`
- RED：`python3 ... test-gitee-search-403-list-fallback.py`（修复前 1 failed）
- GREEN：同测试 4 ok/0 failed + 两个既有 gitee search 回归全过
- 真实环境：`freely raw-issue-pull --raw-key 20261211T141602Z --platform gitee` 物化出双副本 issue.md
