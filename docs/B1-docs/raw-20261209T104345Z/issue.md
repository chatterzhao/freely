---
schema_version: '1'
local_id: raw-20261209T104345Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T104345Z-A
platform_ids:
  gitee:
    issue_id: IL1P09
    url: https://gitee.com/zhaoquan/freely/issues/IL1P09
    synced_at: ''
  github:
    issue_id: '5208'
    url: https://github.com/chatterzhao/freely/issues/5208
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104345Z/issues/I-20261209T104345Z-A.md
last_synced_comment_at:
  github: '2026-12-09T12:26:53Z'
  gitee: '2026-12-09T12:26:53Z'
hash: ''
created_at: '2026-12-09T10:43:45Z'
updated_at: '2026-12-09T12:30:56Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T104345Z-A
source_candidate: ''
completed_at: '2026-12-09T12:27:00Z'
closeout_note: absorbed into I-20261209T104345Z-A
severity: P2
---


## 现象
freely 自驱（scan）找 issue 时经 `list_open_issue_records()` 获取平台 open issue，但该方法（Gitee + GitHub）都丢弃了 `labels` 字段，scan 也不过滤 `doing`。结果：被别的设备打了 `doing`（正在做）的 open issue 仍会被 scan 当候选挑走 → 自驱入口抢占他人任务。

## 根因
1. `GiteeHandler.list_open_issue_records` / `GitHubHandler.list_open_issue_records` 只取 title/body/state，不返回 labels。
2. scan 候选没有排除 `doing` 的过滤。

## 期望
1. `list_open_issue_records` 补返回 `labels`（Gitee 用 `GET /repos/{o}/{r}/issues` 返回的 labels 数组；GitHub `gh issue list --json` 增加 labels）。
2. scan 增加 `--label` 参数：不传 = 默认排除 doing；显式传 label = 按传的过滤、不再隐式排除 doing（以后想带 doing 一个参数解决）。
3. Gitee API 用法保持 v5 正确姿势（有界分页枚举 + 原子 label + Bearer/可配 timeout），不抓页面。

## 边界
- 不改 Gitee API 语义、不改全量枚举的有界性（20 页上限）。
- 默认排除只影响 scan 候选选取，不改 platform_state/副本门禁逻辑。

## 验收
- 默认 scan 不返回带 doing 的候选。
- `--label doing` 时能返回带 doing 的候选。
- Gitee/GitHub 两侧 labels 都能带出。

> **Freely 治理**：这是 raw issue `raw-20261209T104345Z`。实现前请用 `wt-create --raw-key 20261209T104345Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
### comment-20261209T122652Z
- source: system
- event: promote_finalized
- children: ["I-20261209T104345Z-A"]

拆解为以下任务:
1. [I-20261209T104345Z-A](will-be-updated)
