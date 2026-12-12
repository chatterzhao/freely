---
schema_version: '1'
local_id: raw-20261211T073616Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T073616Z-A
platform_ids:
  gitee:
    issue_id: IL256Y
    url: https://gitee.com/zhaoquan/freely/issues/IL256Y
    synced_at: '2026-12-11T17:20:00Z'
  github:
    issue_id: '5394'
    url: https://github.com/chatterzhao/freely/issues/5394
    synced_at: '2026-12-11T17:20:00Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/doing-label-api/raw-20261211T073616Z/issues/I-20261211T073616Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T07:36:18Z'
updated_at: '2026-12-12T07:22:56Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261211T073616Z-A
source_candidate: ''
completed_at: '2026-12-11T17:30:00Z'
closeout_note: ''
severity: P1
---

# feat: doing label API with platform param, time and takeover refresh

来源 gitee IL256Y / github #5394。

## 复盘结论
- 现有 `doing_status()` 只返回 bool；平台标签时间不可观测，无法判定「已被他人接手」。
- 重复 add doing 在 Gitee/GitHub 幂等，不刷新时间；接管必须 remove 再 add。
- `merge_lane.classify_pr(doing_since=...)` 无生产者，超时接管不可判定。
- 本轮交付统一 doing 标签 API（读/打/摘/接管）、时间 fail-closed 读取、审计与 `doing_since` 生产者。
- PR 维度标签写入抽象属同日 PR doing raw，本轮仅做读侧 target=issue|pr 同构。
