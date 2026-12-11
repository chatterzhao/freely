---
candidate_id: C-20261211T080409Z-A
status: promoted
source_raw: raw-20261211T080409Z
created_at: 2026-12-11
milestone: M-20261211T080409Z-A
---

## C-20261211T080409Z-A: github 评论 id 读取改用 REST numeric

- status: promoted
- milestone: M-20261211T080409Z-A
- promoted_issue_id: I-20261211T080409Z-A
- promoted_issue_path: docs/B2-docs/platform/github-adapter/raw-20261211T080409Z/issues/I-20261211T080409Z-A.md
- title: list_issue_comments 走 REST 端点并返回 numeric id
- anchor_refs: `platform-adapter.py` 模块级 delete_comment 的 isdigit() 契约；`GitHubHandler.list_issue_comments` 当前 graphql 读取
- decision_reason: 读取返回 node id 而删除要求 numeric id，导致合法删除请求 404，replica 对账无法修复。
- next_action: B2 物化 I-20261211T080409Z-A；RED→dev→GREEN。
- revisit_trigger: 若 gh 提供 node→numeric 批量查询，再评估；本轮按 REST 真源。
- acceptance_criteria:
  - list_issue_comments 返回 numeric id。
  - 调用 REST issues/{n}/comments 端点。
  - 非 dict / 非 numeric 条目被安全过滤。
