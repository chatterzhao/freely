---
schema_version: 1
local_id: raw-20261201T061313Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261201T061313Z-A
platform_ids:
  github:
    issue_id: '4789'
    url: https://github.com/chatterzhao/freely/issues/4789
    synced_at: ''
  gitee:
    issue_id: IKZA3X
    url: https://gitee.com/zhaoquan/freely/issues/IKZA3X
    synced_at: '2026-12-08T14:05:45Z'
primary_platform: github
canonical_issue_path: null
last_synced_comment_at: {}
hash: null
created_at: '2026-12-01T06:13:15Z'
updated_at: '2026-12-08T14:09:07Z'
intake_id: null
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261201T061313Z-A
source_candidate: null
completed_at: '2026-12-08T14:10:00Z'
closeout_note: null
---


# fix: 平台配置漂移导致单平台静默关闭

## fix: 平台配置漂移导致单平台静默关闭

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T061313Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-01T06:13:15Z |
| updated | 2026-12-01T06:13:15Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T061313Z`。实现前请用 `wt-create --raw-key 20261201T061313Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

仓库配置了两个远端（GitHub chatterzhao/freely 与 Gitee zhaoquan/freely），但 `.freely/config.toml` 的 FREELY_REPO_PLATFORMS 曾是单一 `gitee`。结果：raw-20261130T095609Z 的 Gitee 副本 IKZ2BK 已关闭，而 GitHub 孪生 #4783 仍 OPEN；本地 platform_state=closed 与 GitHub 实际状态矛盾。同类：Gitee-only raw（如 raw-20261130T150738Z / IKZ4S0）没有 GitHub 孪生，多平台要求无法满足。

## 根因

1. `configured_platforms()` 只读 FREELY_REPO_PLATFORMS（env 再 config.toml），平台自动探测只在 `freely start` / `daemon start` 发生；用户直接跑 issue-sync/feedback 时不会刷新配置，配置与 git remotes 漂移后无人发现。
2. `close_local_id` / `find_open_replicas_by_local_id` 只遍历“已配置”平台：少配一个平台就永远不 close/不检查该平台，platform_state 仍写 closed，形成自我认证。
3. 没有“配置平台集合 vs git remotes”的一致性校验；创建 raw 时也只写已配置平台，缺孪生的 raw 不会被批量补齐。

## 影响

用户配置多平台时，任何一次配置缺失都会造成“一个平台关了、另一个还开着”或“只在单平台存在”，且本地状态显示成功。关闭/同步结果不可信，双平台交付证据失效（本仓库的 dogfood 流程即被此问题影响）。

## 修复方案

1. 所有平台写入口（feedback/issue-sync/pr-*）在读取配置时增加与 git remotes 的一致性检查：配置缺失的托管平台给出显式警告并记录 sync-debt，或在受控参数下自动补齐。
2. close/reconcile 不再只遍历已配置平台：对“远端存在但未配置”的平台显式报告 blocked/未覆盖，而不是写 closed。
3. 提供批量对账：扫描所有 open raw 的 platform_ids，对缺失孪生补齐（create）或对已合并的关闭（close），输出每个平台的真实状态。
4. Windows 下需先修复 issue-sync frontmatter 读取（另一 raw），否则对账仍读不到 platform_ids。

## 验收

- 配置单平台但远端有两个时，issue-sync/feedback 输出显式漂移告警并记 sync-debt（不静默成功）。
- 对已关闭 raw 执行对账后，两个平台 issue 状态一致（open/closed），platform_state 不再自我认证。
- 现有 GitHub #4783 与 Gitee 孪生状态、以及 Gitee-only raw 的 GitHub 孪生补齐有真实记录（ls-remote/平台查询证据）。
