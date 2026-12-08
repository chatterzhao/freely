---
schema_version: '1'
local_id: raw-20261128T123607Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261128T123607Z-A
platform_ids:
  gitee:
    issue_id: IKYOXS
    url: https://gitee.com/zhaoquan/freely/issues/IKYOXS
    synced_at: ''
  github:
    issue_id: '4760'
    url: https://github.com/chatterzhao/freely/issues/4760
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/tooling/impl-in-bin-batch2/raw-20261128T123607Z/issues/I-20261128T123607Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-28T12:36:07Z'
updated_at: '2026-12-08T23:09:34+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
- I-20261128T123607Z-A
source_candidate: ''
completed_at: '2026-12-08T15:20:00Z'
closeout_note: ''
severity: P2
---

# feat: 批次② runtime+agents implementation-in-bin 迁移

## feat: 批次② runtime+agents implementation-in-bin 迁移

| Field | Value |
|-------|-------|
| local_id | `raw-20261128T123607Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-28T12:36:07Z |
| updated | 2026-11-28T12:36:07Z |

---

> **Freely 治理**：这是 raw issue `raw-20261128T123607Z`。实现前请用 `wt-create --raw-key 20261128T123607Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 背景
raw-20261113T110656Z 批次①已合并（merge 9d378277e），registry 中 implementation-in-bin 从 13 条减至 10 条。
## 范围
以 registry 实际条目为准：agent-table-query → scripts/agents/；freely-cycle、cache-baseline、freely-watchdog、pre-init-runtime → scripts/runtime/。
## 验收
- bin 入口 ≤8 行 exec 真源；真源可执行；registry 删除条目。
- check-bin-projection 全绿；projection.lock 刷新；行为与 develop 基线一致。
- 改到 scripts/runtime/ 的入口补 tests/unit/t-*.sh（R27 契约）。
## 边界
不放宽门禁；不改 dispatcher；不夹带批次③。
