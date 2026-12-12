# PRD: Gitee search 403 fallback — correct state-less read

- issue_id: I-20261211T141947Z-A

## Goal
让仓库级 Gitee token 的 403 回退走正确的 state-less 单次读 + identity title 精准匹配，避免全枚举与误匹配。

## 实现方案
1. platform-adapter.py 新增 `_identity_key_matches_title`，`_search_issues_via_list` 用 `list --state ''` 单次读全量并提前终止。
2. `search_raw_issue` 用单次 `search_issues(keywords, state='')` 替代 open+closed 双读。
3. 更新 test-platform-adapter-gitee-search.py / test-gitee-search-state-all-fix.py 的契约断言。
4. 不读令牌、不放宽 fail-closed。

## Dev-Loop Handoff
- 改动文件：platform-adapter.py + 2 个契约测试
- RED：3 ok（新契约）；GREEN：403 回退/性能/known-id/state-all 四组测试全过
- 真实环境：discover 正确解析 141535Z→IL28KH / 142443Z→IL28NB，耗时从 82s 降至 ~4s 单次
