---
schema_version: 1
local_id: raw-20261208T155539Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T155539Z-A
platform_ids:
  github:
    issue_id: '5139'
    url: https://github.com/chatterzhao/freely/issues/5139
    synced_at: ''
  gitee:
    issue_id: IL1FTW
    url: https://gitee.com/zhaoquan/freely/issues/IL1FTW
    synced_at: '2026-12-08T16:01:10Z'
primary_platform: github
canonical_issue_path: null
last_synced_comment_at: {}
hash: null
created_at: '2026-12-08T15:55:39Z'
updated_at: '2026-12-08T16:01:10Z'
intake_id: null
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T155539Z-A
source_candidate: null
completed_at: '2026-12-08T16:00:00Z'
closeout_note: null
---


# fix: doctor 在源码模式报 install_state MISMATCH 应豁免

## 现象
收养 Gitee IL03NV：dev git checkout 后 freely doctor 报 install_state MISMATCH（versions/latest 悬空），源码模式应豁免或降级提示。

## 期望
doctor 检测当前为源码模式时，不将 install_state MISMATCH 视为错误；或给出明确的降级提示而非 fail-closed。

## 边界
不改打包/安装逻辑，只改 doctor 判定。

> **Freely 治理**：这是 raw issue `raw-20261208T155539Z`。实现前请用 `wt-create --raw-key 20261208T155539Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
