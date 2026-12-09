---
schema_version: '1'
local_id: raw-20261209T104351Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T104351Z-A
platform_ids:
  gitee:
    issue_id: IL1P0B
    url: https://gitee.com/zhaoquan/freely/issues/IL1P0B
    synced_at: ''
  github:
    issue_id: '5209'
    url: https://github.com/chatterzhao/freely/issues/5209
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104351Z/issues/I-20261209T104351Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T10:43:51Z'
updated_at: '2026-12-09T18:58:00+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261209T104351Z-A
source_candidate: ''
completed_at: '2026-12-09T11:05:00Z'
closeout_note: ''
severity: P2
---

# fix: scan 平台 issue 只按标题区分 [RAW-*]/[I-*]

## 现象
`extract_raw_key` 在「title + body」里搜 `raw-YYYYMMDDTHHMMZ`。`[I-*]` issue 是 raw issue 的 B2 过程产物（frontmatter/正文含 `promoted_from: raw-...` 等 raw 引用），会被误识别为某个 raw 的 key → 平台侧 `[I-*]` 被错绑成该 raw 的副本。

## 期望
1. 平台 issue 归 raw 时只看标题，不扫 body。
2. 按标题前缀区分：`[RAW-*]` → raw；`[I-*]`（或 `I-...` 开头）→ linked，直接归 linked、不进 raw 索引。
3. 无前缀的旧标题做最小的 `raw-*` 标题回退解析（保持兼容），但不再把 body 里的 raw 引用当身份。

## 边界
- 不回退到扫 body。
- 改动限定 scan 的平台 issue → raw 关联，不影响本地 docs 目录的 raw/linked 识别。

## 验收
- `[I-*]` 平台 issue 不产生任何 `raw-*` 候选/错绑。
- `[RAW-*]` 平台 issue 正常匹配到 raw。

> **Freely 治理**：这是 raw issue `raw-20261209T104351Z`。实现前请用 `wt-create --raw-key 20261209T104351Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
