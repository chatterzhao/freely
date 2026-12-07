---
schema_version: '1'
local_id: raw-20261207T042711Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T042711Z-A
platform_ids:
  github:
    issue_id: '4925'
    url: https://github.com/chatterzhao/freely/issues/4925
    synced_at: ''
  gitee:
    issue_id: IL0YNS
    url: https://gitee.com/zhaoquan/freely/issues/IL0YNS
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/raw-reconcile-h1-strip/raw-20261207T042711Z/issues/I-20261207T042711Z-A.md
last_synced_comment_at:
  github: '2026-12-07T04:58:07Z'
  gitee: '2026-12-07T04:58:07Z'
hash: ''
created_at: '2026-12-07T04:27:11Z'
updated_at: '2026-12-07T05:13:55Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T042711Z-A
source_candidate: ''
completed_at: '2026-12-07T04:58:06Z'
closeout_note: ''
severity: P2
---

# fix: feedback 本地 body 未归一导致对账永久漂移

workflow_kind: fix

## fix: feedback 本地 body 未归一导致对账永久漂移

| Field | Value |
|-------|-------|
| local_id | `raw-20261207T042711Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-07T04:27:11Z |
| updated | 2026-12-07T04:27:11Z |

---

> **Freely 治理**：这是 raw issue `raw-20261207T042711Z`。实现前请用 `wt-create --raw-key 20261207T042711Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
freely feedback 创建的 raw（#4917）本地 issue.md 正文含「# 标题」H1 与重复「## 标题」H2；平台 body 由 platform_body() 用 strip_local_h1 + strip_repeated_header 去掉这两层。raw_reconciliation.canonical_projection/_body 未做同样归一化，pr-create 把 local 判为 content_diverged，feedback 创建的 raw 无法过 pr-create。

## 证据
- platform_body: issue_create_contract.py 的 strip_local_h1 / strip_repeated_header
- raw_reconciliation._body 只归一 comment 块、governance note、updated 行（4791 补 phase_state/canonical），缺 h1/重复 header
- 实测 #4917 pr-create: local content_diverged，github/gitee fp_no_labels 相同、local 不同（首字节差即 H1 标题行）

## 根因
canonical_projection 的 body 归一化与 platform_body 渲染未共享同一套 strip 规则，feedback 本地正文与平台投影结构性不平。

## 建议
raw_reconciliation 复用 strip_local_h1 / strip_repeated_header（或抽共享 helper），先归一再比较。

## 复现
feedback 创建任意 raw → promote-finalize → pr-create-guarded 即复现 local content_diverged。

### comment-20261207T045807Z
- source: system
- event: promote_finalized
- children: ["I-20261207T042711Z-A"]

拆解为以下任务:
1. [I-20261207T042711Z-A](will-be-updated)
