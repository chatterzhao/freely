---
schema_version: '1'
local_id: raw-20261210T105100Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T105100Z-A
platform_ids:
  github:
    issue_id: '5297'
    url: https://github.com/chatterzhao/freely/issues/5297
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T10:51:00Z'
updated_at: '2026-12-10T11:31:10Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T105100Z-A
source_candidate: ''
completed_at: '2026-12-10T19:30:00Z'
closeout_note: ''
severity: P2
---

# fix: scan 重复上报 platform-open 项并误路由到收口

## 现象

对任一纯平台侧 OPEN 且本地无 docs 的 raw issue，`freely task-source-scan` 把同一个 key 上报两次：
- 一份 category=1_not_started, subcategory=1a_fresh, station=B1_proposed
- 一份 category=1_not_started, subcategory=1c_platform_only, station=收口

total/ready/by_station 全部翻倍；且 `收口` 的 next_action 仍是「wt-create → B1 预研」，与 station 语义（closeout）冲突，误导 Manager 把未开始工作当收口处理。

## 根因

docs/system/workspace/scripts/runtime/task-lifecycle-scan.py：

1. 主决策树循环（all_keys，约 868 行）对「无 worktree + 无 raw_on_develop + platform_open」产出 1a_fresh（约 1044 行）。
2. 之后独立的 1c 循环（约 1115 行）再次遍历 platform_issues，对同批 key 产出 1c_platform_only；该循环只用 seen_keys 自去重（775 行初始化、1121 行检查），不与主循环 1a_fresh 去重，同一 key 报两遍。
3. _detect_station（约 163 行）只把 (1a_fresh, 1b_reopen) 路由到 B1_proposed（约 190 行），1c_platform_only 没命中任何 case，落到 219 行兜底 `return "收口"`，造成 station 误标。

## 建议修复

- 将 1c_platform_only 与 1a_fresh/1b_reopen 统一归入 B1_proposed。
- 消除双报：让主循环 1a_fresh 与 1c 循环互斥去重，或直接删除冗余的 1c 循环（场景已被主循环 1a_fresh 覆盖）。

## 验收

- 对「platform OPEN 且本地无 docs」的 raw issue，scan 只产出 1 条 station=B1_proposed 的 item，不再出现 station=收口 重复项。
- summary 的 total/ready 不再翻倍；补充 test-freely-task-source-scan* 去重/路由断言。

> **Freely 治理**：这是 raw issue `raw-20261210T105100Z`。实现前请用 `wt-create --raw-key 20261210T105100Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
