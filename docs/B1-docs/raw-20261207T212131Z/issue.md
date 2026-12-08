---
schema_version: '1'
local_id: raw-20261207T212131Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T212131Z-A
platform_ids:
  gitee:
    issue_id: IL15NM
    url: https://gitee.com/zhaoquan/freely/issues/IL15NM
    synced_at: ''
  github:
    issue_id: '4976'
    url: https://github.com/chatterzhao/freely/issues/4976
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/issues/I-20261207T212131Z-A.md
last_synced_comment_at:
  github: '2026-12-08T04:15:45Z'
  gitee: '2026-12-08T04:15:45Z'
hash: ''
created_at: '2026-12-07T21:21:31Z'
updated_at: '2026-12-08T04:15:59Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T212131Z-A
source_candidate: docs/B1-docs/raw-20261207T212131Z/candidates.md#C-20261207T212131Z-A
completed_at: '2026-12-08T04:25:00Z'
closeout_note: ''
severity: P1
---

# fix: Gitee search_raw_issue 全量枚举在网络抖动下卡死 raw-reconciliation gate

## 现象
吃狗粮合并 raw-20261207T094311Z 时，pr-create-guarded / pr-merge-guarded 在 raw replica reconciliation 阶段卡死数小时（每小时无进展）：
- pr-create 卡在 raw_title_normalize.py 的 list_open_issue_records() 全量拉取，逐条打印 [title] skip（400+ issue）。
- pr-merge 卡在 raw-reconciliation-gate.py → discover_raw_replicas → GiteeHandler.search_raw_issue。
网络 curl api.github.com=200，但 gh/gitee CLI 间歇 TLS timeout，每页 20s。

## 根因
platform-adapter.py:897 GiteeHandler.search_raw_issue 注释「Gitee has no server-side raw-key search: enumerate every page」，最多 20 页 × 100 issue × 每页 _run timeout=20s。网络抖动时单平台读取可达 400s+；helper freely_wt_assert_raw_reconciled_readonly 还重试 3 次。pr-create 的 raw_title_normalize 同样全量 list_open_issue_records。

## 期望
用本地 raw issue.md 已记录的 platform_ids 直查（fetch_issue）替代全量枚举；或给 Gitee 读取更短 timeout + 明确 degraded 判据。让 reconcile gate 在网络抖动下 fail-fast 为 unknown/debt，而非卡死。

## 影响
合并硬门禁因工具链自身的全量扫描 + 网络抖动卡死数小时，PR 全绿却无法合并，反复人工 kill 进程重试。

## 证据
- platform-adapter.py:897-925（20 页枚举）。
- raw_title_normalize.py:90（list_open_issue_records 全量）。
- worktree-common.sh:328（3 次重试）。
- 多次 pr-create/pr-merge 进程卡在 raw-reconciliation-gate / gitee-issue.py 超 1 小时。

> **Freely 治理**：这是 raw issue `raw-20261207T212131Z`。实现前请用 `wt-create --raw-key 20261207T212131Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T041545Z
- source: system
- event: promote_finalized
- children: ["I-20261207T212131Z-A"]

拆解为以下任务:
1. [I-20261207T212131Z-A](will-be-updated)
