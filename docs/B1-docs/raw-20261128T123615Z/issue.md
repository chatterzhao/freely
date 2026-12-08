---
schema_version: 1
local_id: raw-20261128T123615Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261128T123615Z-A
platform_ids:
  github:
    issue_id: '4761'
    url: https://github.com/chatterzhao/freely/issues/4761
    synced_at: ''
  gitee:
    issue_id: IKYOXT
    url: https://gitee.com/zhaoquan/freely/issues/IKYOXT
    synced_at: '2026-12-08T14:58:07Z'
primary_platform: github
canonical_issue_path: null
last_synced_comment_at: {}
hash: null
created_at: '2026-11-28T12:36:15Z'
updated_at: '2026-12-08T15:06:30Z'
intake_id: null
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261128T123615Z-A
source_candidate: null
completed_at: '2026-12-08T15:00:00Z'
closeout_note: null
---


# feat: 批次③ worktree+tests+lifecycle implementation-in-bin 迁移

## feat: 批次③ worktree+tests+lifecycle implementation-in-bin 迁移

| Field | Value |
|-------|-------|
| local_id | `raw-20261128T123615Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-28T12:36:15Z |
| updated | 2026-11-28T12:36:15Z |

---

> **Freely 治理**：这是 raw issue `raw-20261128T123615Z`。实现前请用 `wt-create --raw-key 20261128T123615Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 背景
raw-20261113T110656Z 批次①已合并；剩余 implementation-in-bin 条目按原 raw 约定另立本 raw 承接。
## 范围
以 registry 实际条目为唯一清单：freely-review、git-worktree-guard → scripts/worktree/；test-pre-merge-selfhost → scripts/tests/；issue-index → scripts/lifecycle/。已迁移项不得重复处理。
## 验收
- bin 入口 ≤8 行 exec 真源；真源可执行；registry 删除条目。
- check-bin-projection 全绿；projection.lock 刷新；行为与 develop 基线一致。
## 边界
不放宽门禁；不改 dispatcher；不夹带批次②。
