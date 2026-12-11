---
schema_version: '1'
local_id: raw-20261211T080409Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T080409Z-A
platform_ids:
  gitee:
    issue_id: IL25QW
    url: https://gitee.com/zhaoquan/freely/issues/IL25QW
    synced_at: ''
  github:
    issue_id: '5429'
    url: https://github.com/chatterzhao/freely/issues/5429
    synced_at: '2026-12-11T08:38:24Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/github-adapter/raw-20261211T080409Z/issues/I-20261211T080409Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T08:04:09Z'
updated_at: '2026-12-11T08:52:01Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261211T080409Z-A
source_candidate: docs/B1-docs/raw-20261211T080409Z/candidates.md#C-20261211T080409Z-A
completed_at: '2026-12-11T08:40:00Z'
closeout_note: ''
severity: P1
---

# fix: GitHubHandler.delete_comment 误用 gitee-issue.py 导致 404

## 现象
GitHubHandler.delete_comment 经 _run() 调用 gitee-issue.py，对 github GraphQL node id 返回 HTTP 404，游离评论无法删除。
## 根因
GitHubHandler._run() 硬编码 gitee-issue.py；github 评论删除应走 GraphQL deleteIssueComment(input:{id:...})。
## 期望
改走 github 原生通道并补单测；issue-sync comment-delete 在 github 可用。

> **Freely 治理**：这是 raw issue `raw-20261211T080409Z`。实现前请用 `wt-create --raw-key 20261211T080409Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
