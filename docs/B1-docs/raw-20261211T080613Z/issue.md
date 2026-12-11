---
schema_version: '1'
local_id: raw-20261211T080613Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T080613Z-A
platform_ids:
  gitee:
    issue_id: IL25V1
    url: https://gitee.com/zhaoquan/freely/issues/IL25V1
    synced_at: ''
  github:
    issue_id: '5415'
    url: https://github.com/chatterzhao/freely/issues/5415
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T08:06:14Z'
updated_at: '2026-12-11T16:12:19+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T08:15:00Z'
closeout_note: ''
---

# fix: 平台 develop 漂移修复被 rev-parse 尾部 CR 击穿

## 现象
raw-20261211T075636Z 的修复在真实环境无效：develop-push attempt 仍跳过，github develop 继续落后。

## 根因
本沙箱 git rev-parse 输出带尾部 CR（40 位 SHA 变成 41 字符），merge-base --is-ancestor 收到带 CR 的 SHA 报 Not a valid object name，导致 _dp_ff=0，纯快进漂移被误判为真分叉。

## 影响
wt-create 仍会因平台分叉死锁；上一修复形同虚设。

## 修复方案
在 cmd_develop_push 的 clean 态收敛块中，对所有 git rev-parse 结果用 tr -d '\r\n' 去除尾部控制字符后再比较/推送；补回归测试覆盖带 CR 的 rev-parse 场景（可用 mock git 或直接断言 tr 清洗）。

> **Freely 治理**：这是 raw issue `raw-20261211T080613Z`。实现前请用 `wt-create --raw-key 20261211T080613Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
