---
schema_version: '1'
local_id: raw-20261208T115303Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T115303Z-A
platform_ids:
  gitee:
    issue_id: IL1ERO
    url: https://gitee.com/zhaoquan/freely/issues/IL1ERO
    synced_at: ''
  github:
    issue_id: '5054'
    url: https://github.com/chatterzhao/freely/issues/5054
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T115303Z/issues/I-20261208T115303Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T11:53:03Z'
updated_at: '2026-12-08T19:53:43+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261208T115303Z-A
source_candidate: ''
completed_at: '2026-12-08T11:56:00Z'
closeout_note: ''
severity: P1
---

# fix: gitee search 合并后旧测试断言 state=all 致 CI 红

## 现象
raw-20261208T110554Z 的 PR 把 gitee search_raw_issue 改为 open+closed 两次搜索并合并到 develop，但 test-gitee-issue-search.py:231 仍断言 --state all，test-gitee-search-state-all-fix.py 也未随 PR 合并。develop 上跑该测试：17 tests / 1 failure。

## 根因
两阶段落地时，代码修复走 deadlock lane 合并，原 gitee-search lane 的测试更新未合并，造成代码与测试不同步。

## 期望
1. 更新 test-gitee-issue-search.py 的 state 断言为 open/closed 两次读取。
2. 将 test-gitee-search-state-all-fix.py 纳入 develop。
3. 回归：两条测试文件在 develop 全绿。

## 研究边界（不实现）
本 issue 只记录发现。修复需在专属 fix 工位执行。

> **Freely 治理**：这是 raw issue `raw-20261208T115303Z`。实现前请用 `wt-create --raw-key 20261208T115303Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
