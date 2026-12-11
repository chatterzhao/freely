# Candidates — raw-20261211T141602Z

## C-20261211T141602Z-A: Gitee search 403 时回退到分页 list 本地过滤

- candidate_format_version: v2
- title: gitee /search/issues 403 回退到可用 list 读，解除所有 wt-create fail-closed
- status: promoted
- decision_reason: 仓库级 token 无 search 权限但 list 可用；search 能力缺失被误判为"无法确认事实"，触发全仓 fail-closed。存在等效可读路径，应补回退而非放宽门禁或退回全枚举。
- next_action: B2 物化 I-* → RED 测试 → dev 实现 → GREEN → pr-create
- revisit_trigger: 若 Gitee 恢复仓库级 token 的 search 权限，回退路径自然不触发（健康 search 优先），无需撤销。
- acceptance_criteria:
  - GiteeHandler.search_issues 在 search 返回 403/权限错误时回退到分页 list 本地过滤（title+body，大小写不敏感）
  - 健康 token 仍走 server-side search，不触发 list（性能契约）
  - 非权限的 transport 失败仍返回 None（fail-closed 不变）
  - 回退写明确 diagnostics（stderr），不静默降级
  - 真实仓库级 token 下 `freely raw-issue-pull` 可物化 raw doc（双平台副本识别）
- promotion_gate: B1 判定继续；回退仅覆盖 403，不放宽 primary_unreadable；无覆盖者。
- open_questions: []
- design_verdict: 实现缺口（能力降级误判为不可读）
- anchor_refs:
  - docs/system/workspace/scripts/sync/platform-adapter.py:1246 (search_issues)
  - docs/system/workspace/scripts/runtime/gitee-issue.py:305 (/search/issues)
  - docs/system/workspace/scripts/lifecycle/raw_reconciliation.py:283 (primary_unreadable -> block)
  - docs/system/workspace/scripts/tests/test-platform-adapter-gitee-search.py (性能契约)
- promoted_issue_id: I-20261211T141602Z-A
- promoted_issue_path: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141602Z/issues/I-20261211T141602Z-A.md
- milestone: M-20261211T141602Z-A
- session_refs: []
