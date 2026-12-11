---
schema_version: '1'
local_id: raw-20261210T123126Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IL1YXZ
    url: https://gitee.com/zhaoquan/freely/issues/IL1YXZ
    synced_at: ''
  github:
    issue_id: '5330'
    url: https://github.com/chatterzhao/freely/issues/5330
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T12:31:27Z'
updated_at: '2026-12-11T06:45:36Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T06:38:26Z'
closeout_note: 'dropped: duplicate of raw-20261210T105100Z (GH #5297, absorbed into
  I-20261210T105100Z-A); same 1a/1c double-emit + station misroute already fixed by
  commit 7b07cbc50 on develop, verified by direct scan on 46972a3d7 (B1_proposed/1a_fresh=64,
  1c_platform_only=0). See brainstorms.md §0.'
severity: P2
---

# fix: scan double-emits platform-only open issues into two stations

## 现象
在 codearts 工位运行 freely 的 scan（task-lifecycle-scan.py）时，platform_health=ok 的情况下得到 54 个唯一 raw key，但 items 总数为 103：其中 49 个“平台 OPEN、无本地 raw 目录、无 worktree”的 platform-only key 被同时归类到两个 station，且两条 next_action 互相冲突：
- station=B1_proposed（subcategory 1a_fresh），next_action = wt-create ...
- station=收口（subcategory 1c_platform_only），next_action = raw-issue-pull ...

同一 issue 出现两条指令。

## 影响
Manager 消费 scan 结果时，同一平台 issue 得到相互矛盾的下一步动作（一条让开工位、一条让先拉本地目录），可能导致重复开位或动作选择困难；backlog 计数被放大约一倍（54 -> 103），影响调度与优先级判断。

## 根因（初步）
task-lifecycle-scan.py 主循环对每个 platform_open 且无 wt/raw 的 key 追加 1a_fresh；随后独立的 “1c: Platform-only issues without local raw dir” 循环对同样的 key 再追加 1c_platform_only。两者触发条件等价（都是“平台 OPEN + 无本地 raw/wt”），且主循环未写入 seen_keys，导致 1c 循环无法去重。

## 复现步骤
1. 项目配置 gitee 平台，且平台上存在无本地 raw 目录的 [RAW-*] open issue。
2. 运行：python3 docs/system/workspace/scripts/runtime/task-lifecycle-scan.py --project <root> --json
3. 观察 items 中同一 key 出现两次（B1_proposed + 收口），by_station 中 B1_proposed 与 收口 计数相等。

## 修复方向（待 B1 收敛）
二选一：①让 1a_fresh 与 1c_platform_only 互斥（主循环写入 seen_keys，或 1c 循环跳过已由 1a 覆盖的 key）；②合并二者为单一 station。是否为“平台-only”单独保留 1c 语义，由 B1 brainstorm 判定。

> **Freely 治理**：这是 raw issue `raw-20261210T123126Z`。实现前请用 `wt-create --raw-key 20261210T123126Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
