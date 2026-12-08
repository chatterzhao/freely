---
schema_version: '1'
local_id: raw-20261208T045902Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T045902Z-A
platform_ids:
  gitee:
    issue_id: IL19AK
    url: https://gitee.com/zhaoquan/freely/issues/IL19AK
    synced_at: ''
  github:
    issue_id: '4992'
    url: https://github.com/chatterzhao/freely/issues/4992
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/issue-sync-modules/raw-20261208T045902Z/issues/I-20261208T045902Z-A.md
last_synced_comment_at:
  github: '2026-12-08T05:11:33Z'
  gitee: '2026-12-08T05:11:33Z'
hash: ''
created_at: '2026-12-08T04:59:02Z'
updated_at: '2026-12-08T05:11:38Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T045902Z-A
source_candidate: ''
completed_at: '2026-12-08T05:12:00Z'
closeout_note: ''
severity: P2
---

# fix: promote-finalize 裸 key 提示命令失败

## 现象
按 pr-create-guarded / pr-merge-guarded 的 raw-reconciliation 修复提示执行：
  freely issue-sync promote-finalize 20261104T080152Z
报错：
  [ERROR] .../docs/B1-docs/20261104T080152Z/issue.md not found
但 B1 目录实际是 docs/B1-docs/raw-20261104T080152Z/；改用
  freely issue-sync promote-finalize raw-20261104T080152Z
才成功关闭双平台副本。

## 根因
bin/issue-sync.d/cmd-promote-finalize.sh 用 raw_file="$ISSUES_DIR/$raw_id/issue.md"，把入参直接当目录名。项目 B1 目录统一为 raw-<key>，而修复提示（raw-reconciliation 输出 / 部分 skill 文本）给的是裸 key，二者不一致。

## 影响
任何在 fix 工位触发 raw-reconciliation 的 agent 按提示命令执行都会失败一次，浪费一轮，并可能误判为其他问题（本次自吃狗粮实测发生）。

## 期望
1) 修复提示改为 freely issue-sync promote-finalize raw-<key>；或 2) cmd-promote-finalize 对裸 key 自动补 raw- 前缀；并同步 pr-create-guarded / pr-merge-guarded 与相关 skill 文档示例，使提示命令可直接执行成功。
3) 回归断言：裸 key 与 raw-<key> 两种入参都能定位 docs/B1-docs/raw-<key>/issue.md。

## 证据
- 实测：裸 key → docs/B1-docs/20261104T080152Z/issue.md not found；raw-<key> → 成功（GitHub #4174 / Gitee IKSWC2 均已关闭）。
- 代码：bin/issue-sync.d/cmd-promote-finalize.sh:10。

> **Freely 治理**：这是 raw issue `raw-20261208T045902Z`。实现前请用 `wt-create --raw-key 20261208T045902Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T051132Z
- source: system
- event: promote_finalized
- children: ["I-20261208T045902Z-A"]

拆解为以下任务:
1. [I-20261208T045902Z-A](will-be-updated)
