---
schema_version: '1'
local_id: raw-20261211T154406Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T154406Z-A
platform_ids:
  gitee:
    issue_id: IL28ZB
    url: https://gitee.com/zhaoquan/freely/issues/IL28ZB
    synced_at: ''
  github:
    issue_id: '5466'
    url: https://github.com/chatterzhao/freely/issues/5466
    synced_at: '2026-12-11T16:03:44Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T15:44:06Z'
updated_at: '2026-12-11T16:08:47Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: docs/B1-docs/raw-20261211T154406Z/candidates.md#C-20261211T154406Z-A
completed_at: '2026-12-11T16:10:00Z'
closeout_note: ''
severity: P1
---

# fix: freely init 在全新项目仍因 agent-table 的 raw_key worktree 假设 fail-closed

## 现象
按活动扫码签到场景新建本地项目 /root/workspace/codespace/dogfood-freely（git remote=gitee），执行 freely init --reset --auto：
- tooling 同步已生效：bin/(126)、docs/system/workspace/scripts/(1155)、docs/system/workspace/agents/(4) 均出现 —— raw-20261210T082550Z 的抽取+接线修复已验证。
- 但随后仍报：`[ERROR] agent-table: target worktree has no issue raw_key (fail-closed): /root/workspace/codespace/dogfood-freely`，init 非正常完成。

## 根因
agent-table 绑定路径仍假设「目标目录名含 raw_key（YYYYMMDDTHHMMSSZ）」。全新项目路径不含时间戳，fail-closed。这正是 raw-20261210T082550Z issue 正文列出的两个前置条件之一，抽取 tooling sync 时只放宽了「源 config 缺失」，未放宽该 worktree 假设。

## 期望
init 场景下 agent-table 绑定不得要求目标路径含 raw_key；应以项目身份（local_id / 显式参数）而非目录名推断。

## 复现
1. mkdir 新项目 + git init + gitee remote。
2. freely init --reset --auto --project <path> --intent ... --constitution ...
3. 观察 bin/scripts/agents 已同步但 agent-table 报 raw_key fail-closed。

> **Freely 治理**：这是 raw issue `raw-20261211T154406Z`。实现前请用 `wt-create --raw-key 20261211T154406Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
