---
schema_version: '1'
local_id: raw-20261211T141947Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T141947Z-A
platform_ids:
  gitee:
    issue_id: IL28MH
    url: https://gitee.com/zhaoquan/freely/issues/IL28MH
    synced_at: ''
  github:
    issue_id: '5474'
    url: https://github.com/chatterzhao/freely/issues/5474
    synced_at: '2026-12-11T16:56:00Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T14:19:48Z'
updated_at: '2026-12-11T17:03:54Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T17:05:00Z'
closeout_note: ''
severity: P2
---

# fix: pr-merge-guarded 快进 develop 失败留下 staged 重试循环

## 现象
gitee origin/develop HEAD=7a7c40500 (Merge gitee/develop into develop: reconcile dual-platform develop)，但 commit message 没有 Freely-Merge-Path: pr-merge-guarded(-complete) trailer。reference-transaction hook 拒绝任何把本地 develop 推进到该 commit 的 ref 更新（reset --hard / update-ref / merge --ff-only 均被拦截）。

## 根因
远端 develop 由不受 guarded 流程约束的写入方推进，产生了不带 canonical receipt 的 merge commit；本地 tooling 假设远端 develop advance 一定是 receipt-bearing。pr-merge-guarded 对 check-out 的 develop 执行 git merge --ff-only origin/develop，ref 更新被 hook 拒绝后，index/worktree 留下 70 个已 staged 文件，worktree 变脏。后续每次 pr-create-guarded Step 1b 报 'develop checked out in primary worktree but dirty; keeping local ref'，治理门禁用过期 develop ref，把别的 raw issue 文档误判为本工位混入，IBM gate 失败。

## 影响
所有 fix/feature 工位无法走完 pr-create → pr-merge → wt-close；develop-push attempt 的 clean 分支同样 merge --ff-only (|| true 静默失败) 无法修复。高峰并发下这是合并死锁。

## 修复方案
1. pr-merge-guarded / pr-create-guarded 在 ff-only 失败时回滚 index/worktree，不留下脏 staged 状态，并给出可操作诊断。
2. 对远端 develop tip 缺 receipt 的情况给出明确错误与修复路径（例如由 pr-merge-guarded 生成一个 canonical merge commit 覆盖），而不是反复重试。
3. develop-push attempt 对 behind>0 且 winner 缺 receipt 的情况不应静默吞失败。

> **Freely 治理**：这是 raw issue `raw-20261211T141947Z`。实现前请用 `wt-create --raw-key 20261211T141947Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
