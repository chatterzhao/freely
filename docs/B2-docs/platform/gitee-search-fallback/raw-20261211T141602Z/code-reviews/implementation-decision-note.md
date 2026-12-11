# Implementation Decision Note — I-20261211T141602Z-A

- issue_id: I-20261211T141602Z-A
- issue_path: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141602Z/issues/I-20261211T141602Z-A.md

## 决策

只在 `GiteeHandler.search_issues` 检测到**显式权限错误**（403/无权/permission）时回退到分页 list 本地过滤；健康 search 与非权限 transport 失败路径完全不变。

## 理由

- raw-20261208T060346Z 的性能契约要求 server-side search、禁止全枚举；不能全面退回 list。
- raw-20261207T055200Z 要求 transport 失败 = unknown(None) 而非 no-hit；回退条件必须精确到权限错误。
- raw-20261211T141602Z 的核心是"能力缺失被误判为不可读"——补等效可读路径，不放宽 fail-closed。

## 实现细节

- `_search_issues_via_list(keywords, state)`：分页 `gitee-issue.py list`（最多 20 页 × 100），本地大小写不敏感过滤 title+body，返回与 search_issues 一致的 normalized entries。
- 任一 list 读取失败 → None（unknown，非 no-hit）。
- 回退打印 stderr diagnostics，不静默。

## 边界

- 不改 `search_raw_issue` 的 open+closed 两次读结构。
- 不改 GitHub handler、不读令牌内容。
