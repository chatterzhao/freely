---
schema_version: '1'
local_id: raw-20261208T134959Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T134959Z-A
platform_ids:
  gitee:
    issue_id: IL1FEY
    url: https://gitee.com/zhaoquan/freely/issues/IL1FEY
    synced_at: ''
  github:
    issue_id: '5091'
    url: https://github.com/chatterzhao/freely/issues/5091
    synced_at: '2026-12-08T14:04:51Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/ibm/claim-lease-atomic/raw-20261208T134959Z/issues/I-20261208T134959Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T13:49:59Z'
updated_at: '2026-12-08T14:09:25Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T134959Z-A
source_candidate: docs/B1-docs/raw-20261208T134959Z/candidates.md#C-20261208T134959Z-A
completed_at: '2026-12-08T14:10:00Z'
closeout_note: ''
severity: P2
---

# fix: 重开 claim 租约 lane（原工位分支污染，需干净重做）

## 背景

原 raw-20261208T134959Z 的 claim 租约实现（platform-adapter.py 的 TTL/心跳/过期接管 + test-claim-lease-ttl.py）已完成代码与治理，但过程中多次 merge develop 导致分支混入他人改动（daemon-stop-unbound 等 37 文件 diff），test 工位落后 develop 98 commits，且治理文档曾删除他人 candidate 文件以过 GATE 1——不符合一工位一 issue 规范，无法合并。

平台 issue（GH #4835 / Gitee IL0HAE）已 closed，无法在原工位继续。

## 本 issue 目标

以干净工位重新实现相同改动：基于最新 develop，仅 cherry-pick 以下 12 个文件的改动：
- docs/system/workspace/scripts/sync/platform-adapter.py（_claim_lease_minutes / _claim_lease_fields / claim_is_expired / write_local_ownership 租约字段 / wt_claim_decision 过期接管）
- docs/system/workspace/scripts/tests/test-claim-lease-ttl.py（4 项契约测试）
- 对应的 B1/B2 治理文档（docs/B1-docs/raw-20261208T134959Z/、docs/B2-docs/ibm/claim-lease-atomic/raw-20261208T134959Z/）
- docs/epics-map.svg / docs/milestones.md 中本 lane 的条目

## 验收

- 干净工位（无他人改动混入）
- test 工位与 develop 对齐，证据有效
- 4 项契约测试全绿
- 走完整 pr-create → merge → wt-close

## 关联

reopen_of: raw-20261208T134959Z（GH #4835 / Gitee IL0HAE，已 closed）
不重叠：raw-20261208T124327Z（wt-adopt-pr，已合并）

> **Freely 治理**：这是 raw issue `raw-20261208T134959Z`。实现前请用 `wt-create --raw-key 20261208T134959Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
