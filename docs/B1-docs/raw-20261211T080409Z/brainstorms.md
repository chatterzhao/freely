---
b1_id: B1-20261211T080409Z
phase_state: completed
source_raw: raw-20261211T080409Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL25QW
produced_candidate: C-20261211T080409Z-A
created_at: 2026-12-11
---

# B1_IBM: github 评论 id 形状不匹配导致删除 404

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- raw `raw-20261211T080409Z` 报告：github 评论删除的 GraphQL node id（IC_kw...）走 REST 端点返回 404。
- 外部锚点：`sync/platform-adapter.py` 模块级 `delete_comment()` 明文要求 `comment_id.isdigit()`；README/LAWS 4f 要求平台写入只在 adapter 内。
- 代码交叉：`GitHubHandler.list_issue_comments` 经 `gh issue view --json comments` 返回 `id`（GraphQL node id），与 `delete_comment` 的 numeric 契约冲突。

### 二元决策（五选一）
Decision: **新问题（fix，边界清晰）**——读取通道 id 形状错误，不是删除端点设计问题；证伪对照：若改删除端点接受 node id，则模块级 `isdigit()` 契约与 Gitee 路径都要改，破坏最小边界。

### 影响面
仅 `GitHubHandler.list_issue_comments`；不改 `delete_comment`、不改 Gitee handler。

## 1. 根因与方案
- 根因：读取用 GraphQL `issue view --json comments` 返回 node id，写入用 REST `issues/comments/{id}` 要 numeric id。
- 方案（采纳）：读取改走 REST `gh api repos/.../issues/{n}/comments --paginate`，过滤 numeric id；调用方拿到的 id 直接可用于 comment-delete。
- 被否决：在 delete_comment 里翻译 node id→numeric——多一次 GraphQL 往返，且违反 numeric 契约。

## 2. 验收映射
| raw 验收 | pre-tests |
|---|---|
| list 返回 numeric id | AT-001 |
| 使用 REST comments 端点 | AT-002 |
