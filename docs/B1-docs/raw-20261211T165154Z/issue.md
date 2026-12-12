---
schema_version: '1'
local_id: raw-20261211T165154Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T165154Z-A
platform_ids:
  gitee:
    issue_id: IL295Q
    url: https://gitee.com/zhaoquan/freely/issues/IL295Q
    synced_at: ''
  github:
    issue_id: '5509'
    url: https://github.com/chatterzhao/freely/issues/5509
    synced_at: '2026-12-12T06:20:24Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T16:52:02Z'
updated_at: '2026-12-12T06:25:20Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T06:22:00Z'
closeout_note: ''
severity: P1
---

# fix: adapter 内大量写路径不认角色（PR/评论/关闭/讨论/标签/认领），intake 仍会被写

<!-- workflow_kind: fix -->

## 现象

`docs/system/workspace/scripts/sync/platform-adapter.py` 里只有 `_issue_write_targets`（`:1563`）与 `_claim_platforms`（`:1607`）两个函数认角色，其余写路径各自遍历 handler 或 configured 集合：

- `create_pr` `:2708-2709` 遍历 `_handlers()`；CLI `create-pr` `:3599` 同。
- `pr_create_with_claim` `:2712-2725` 用 `configured_platforms()[0]`（**配置顺序，不是 primary**）选平台建 PR，并在该平台上打 `doing`。
- `add_comment` `:2148-2164` 遍历 `_handlers()`；CLI `comment` → `_comment_via_local_issue` `:3120-3144` 三处遍历 `_handlers()`。
- `create_discussion` `:3087-3089`、`close_discussion` `:3109-3111` 遍历 `_handlers()`。
- `delete_comment` `:3144-3154` 只校验 `platform in configured_platforms()`。
- `close_dropped` `:2002-2016`、`close_issue_by_raw_key` `:2116-2127`、`close_local_id` / `_close_from_truth` `:2579-2611`、`close_local_ids` `:2651-2667` 全部 `configured_platforms()`。
- `release_doing(for_close=True)` `:1945` 扫所有 configured 平台（对 intake 写标签删除）。
- `issue-write-one` CLI `:3669-3710` 按显式平台名取 handler，完全绕过 `_issue_write_targets` 的角色过滤。
- `set_assignee` / `check_and_claim_assignee` `:2685-2699` 由调用方传平台，无角色约束。
- `find_prs_by_raw_key` `:2824-2830` 默认所有 configured；`pr_open_check` `:2854-2903` 主仓优先，但**其它平台可作为回退事实**满足 PR 门禁。

## 根因

角色过滤只做在两个函数里，没有形成「所有写路径必须经过同一个 target resolver」的约束；`issue-write-one` 这类按平台名直取的 CLI 让角色过滤可被任意绕过。

## 影响

intake 会被建 PR、被评论、被关闭、被改标签、被当作 PR 门禁事实；「intake 只收集 issue」不成立。PR 创建平台取决于配置字符串顺序，配置顺序一变 PR 就建到 intake。

## 修复方案

- 所有写路径统一走一个 role-aware target resolver：required = primary；intake 仅对**已存在副本**做 best-effort 镜像，失败记 debt。
- `issue-write-one` 增加角色校验：拒绝在 intake 上 create、拒绝任何 PR 与认领类动作。
- `pr_open_check` 只接受主仓事实。
- `pr_create_with_claim` 使用 primary 而非 `platforms[0]`。

## 关联

- `raw-20261207T072749Z` / `I-20261207T072749Z-A`

> **Freely 治理**：这是 raw issue `raw-20261211T165154Z`。实现前请用 `wt-create --raw-key 20261211T165154Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
