# Candidates — raw-20261211T141947Z

## C-20261211T141947Z-A: 修正 403 回退为 state-less 单次读 + identity title 精准匹配
- candidate_format_version: v2
- title: 用单次 state-less list + identity title 匹配替代错误的 open/closed 全枚举回退
- status: promoted
- decision_reason: 上一版回退用 open+closed 各翻 20 页且 body 关键词误匹配，既慢又错；正确方式为 state-less 单次读 + identity title 精准匹配 + 提前终止。
- next_action: B2 物化 I-* → 测试 → 提交 → pr-create
- revisit_trigger: 若 Gitee token 恢复 search 权限，健康 search 优先，回退自然不触发。
- acceptance_criteria:
  - search_raw_issue 用单次 state-less 读（不分开 open/closed）
  - list 回退用 `list --state ''` 一次读全量，找到 identity 匹配即停
  - 只用 identity title `[RAW-{key}]` 匹配，body 引用不算 replica
  - 3 个契约测试全过；discover 正确解析 raw key
- promotion_gate: B1 判定继续；不放宽 fail-closed。
- open_questions: []
- design_verdict: 实现偏差
- anchor_refs:
  - docs/system/workspace/scripts/sync/platform-adapter.py (search_issues/search_raw_issue/_search_issues_via_list)
  - docs/system/workspace/scripts/runtime/gitee-issue.py:305
- promoted_issue_id: I-20261211T141947Z-A
- promoted_issue_path: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141947Z/issues/I-20261211T141947Z-A.md
- milestone: M-20261211T141947Z-A
- session_refs: []
