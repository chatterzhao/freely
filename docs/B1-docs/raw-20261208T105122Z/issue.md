---
schema_version: '1'
local_id: raw-20261208T105122Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T105122Z-A
platform_ids:
  gitee:
    issue_id: IL1ECE
    url: https://gitee.com/zhaoquan/freely/issues/IL1ECE
    synced_at: ''
  github:
    issue_id: '5034'
    url: https://github.com/chatterzhao/freely/issues/5034
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T105122Z/issues/I-20261208T105122Z-A.md
last_synced_comment_at:
  github: '2026-12-08T11:05:03Z'
  gitee: '2026-12-08T11:05:03Z'
hash: ''
created_at: '2026-12-08T10:51:22Z'
updated_at: '2026-12-08T11:40:01Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T105122Z-A
source_candidate: docs/B1-docs/raw-20261208T105122Z/candidates.md#C-20261208T105122Z-A
completed_at: '2026-12-08T11:05:02Z'
closeout_note: ''
---

# fix: Gitee search_raw_issue 用 state=all 触发 HTTP 400，阻断 wt-create 全副本校验

<!-- workflow_kind: fix -->

## 现象

吃狗粮时，`freely wt-create --raw-key 20261208T095516Z --source platform` 被拒：`configured raw replicas are inconsistent or unavailable`。诊断显示 Gitee 副本探测返回 `search_unreadable: empty response`。

## 根因

`docs/system/workspace/scripts/sync/platform-adapter.py` 的 `GiteeHandler.search_raw_issue` 调用 `search_issues(f'raw-{raw_key}', state='all')`。Gitee `GET /v5/search/issues` 不接受 `state=all`，实测返回 `HTTP 400: {"messages":["state does not have a valid value"]}`。`state=open` 与空值可用，`state=closed` 可用。GitHub handler 的 `state=all` 语义不能照搬到 Gitee。

## 影响

所有平台来源的 wt-create 全副本一致性前置校验被卡住；无法开工位就无法按 Freely 规范推进任何 issue。GitHub 副本探测同时报 transport_unavailable，需要一并核实。

## 期望

1. Gitee 搜索按平台契约使用合法 state（open/closed/空值），需要覆盖历史副本时显式两次查询或省略 state。
2. 补回归测试：断言 Gitee search 不再发送 state=all，且 open/closed 副本都能被发现。
3. 验证 wt-create 可正常创建工位。

> **Freely 治理**：这是 raw issue `raw-20261208T105122Z`。实现前请用 `wt-create --raw-key 20261208T105122Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T110503Z
- source: system
- event: promote_finalized
- children: ["I-20261208T105122Z-A"]

拆解为以下任务:
1. [I-20261208T105122Z-A](will-be-updated)
