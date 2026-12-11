---
schema_version: '1'
local_id: raw-20261210T135832Z
kind: raw
phase_state: proposed
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IL1ZCO
    url: https://gitee.com/zhaoquan/freely/issues/IL1ZCO
    synced_at: ''
  github:
    issue_id: '5356'
    url: https://github.com/chatterzhao/freely/issues/5356
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T13:58:32Z'
updated_at: '2026-12-11T14:39:09+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: ''
closeout_note: ''
severity: P2
---

# fix: freely harness-status --json 输出含非 JSON banner，机器解析失败

## 现象
执行 `freely harness-status --project <root> --json`，stdout 第一行是 `  ▸ freely [dev]`，随后才是 JSON；json.load(stdout) 抛 JSONDecodeError: Expecting value: line 1 column 3。

## 复现
freely harness-status --project /root/workspace/codespace/freely --json | python3 -c 'import json,sys; json.load(sys.stdin)'

## 根因
CLI 包装层把 banner 打到 stdout，未按 --json 模式分流到 stderr 或抑制。

## 影响
dogfood 中校验 manager/worker/reviewer 三角色 harness 状态时无法用标准 JSON 解析；其他 --json 命令可能有同样问题。

## 期望
--json 模式下 stdout 只有 JSON。

> **Freely 治理**：这是 raw issue `raw-20261210T135832Z`。实现前请用 `wt-create --raw-key 20261210T135832Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
