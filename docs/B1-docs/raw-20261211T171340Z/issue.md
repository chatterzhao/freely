---
schema_version: '1'
local_id: raw-20261211T171340Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T171340Z-A
platform_ids:
  gitee:
    issue_id: IL296L
    url: https://gitee.com/zhaoquan/freely/issues/IL296L
    synced_at: ''
  github:
    issue_id: '5499'
    url: https://github.com/chatterzhao/freely/issues/5499
    synced_at: '2026-12-12T04:17:59Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T17:13:41Z'
updated_at: '2026-12-12T05:06:21Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T04:25:00Z'
closeout_note: ''
severity: P1
---

# fix: test-gate 上游对齐在并行推送下使 wt-close 无法收口

## 现象
多个沙箱并行向 gitee develop 推送时，test-gate run 的 UPSTREAM ALIGNMENT GATE 要求 test 工位 HEAD 与 origin/develop 严格一致。在 pr-merge→wt-close 期间 origin/develop 每隔几秒就有新提交，test-gate 反复失败（LAST_TESTED_COMMIT / EVIDENCE_HEAD 过期），pretests-retirement-gate 随之拦截 wt-close。

## 根因
对齐检查使用瞬时严格相等；并行 dogfood 下 origin/develop 是移动靶，证据在写入前即过期。

## 影响
工位无法收口，dev/test worktree 永久滞留；scan 持续把同一 raw 判为工位续做，阻塞其它任务认领。

## 期望
证据绑定应容忍'测试 HEAD 是 origin/develop 的祖先且被测代码与待合并代码一致'，或提供可审计的窄窗口重绑机制，而不是要求瞬时严格相等。

## 边界
不放宽测试证据真实性，不跳过 pre-tests。

> **Freely 治理**：这是 raw issue `raw-20261211T171340Z`。实现前请用 `wt-create --raw-key 20261211T171340Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
