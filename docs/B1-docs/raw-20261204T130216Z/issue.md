---
schema_version: '1'
local_id: raw-20261204T130216Z
kind: raw
phase_state: proposed
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IL0H4D
    url: https://gitee.com/zhaoquan/freely/issues/IL0H4D
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-04T13:02:17Z'
updated_at: '2026-12-07T12:54:23+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: ''
closeout_note: ''
severity: P1
---

# fix: runtime 未初始化变量致 freely start/stop 崩溃

workflow_kind: fix

## fix: runtime 未初始化变量致 freely start/stop 崩溃

| Field | Value |
|-------|-------|
| local_id | `raw-20261204T130216Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-04T13:02:17Z |
| updated | 2026-12-04T13:02:17Z |

---

> **Freely 治理**：这是 raw issue `raw-20261204T130216Z`。实现前请用 `wt-create --raw-key 20261204T130216Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
`freely start --project "$PWD" --task-mode auto` 拉起 daemon 后主进程立即退出，日志末尾：
```
.../docs/system/workspace/scripts/runtime/freely:18512: recovered: unbound variable
```
另外 `freely daemon stop` 报：
```
.../runtime/freely:22278: watchdog_candidates: unbound variable
```

## 根因
`runtime/freely` 里 manager runtime 恢复期望运行工位的循环中，`recovered=$((recovered + 1))`（约 18512 行）在 `set -u` 下变量 `recovered` 未初始化即自增；`daemon stop` 路径里 `watchdog_candidates` 在使用前未初始化为空串即被 `[[ -n ... ]]` 引用。均为 set -u 未绑定变量崩溃。

## 期望修复
对应函数作用域内、使用前初始化：`local recovered=0`、`watchdog_candidates=""`（或等价赋值），不改其它逻辑。

## 验收
- `freely start` 不再因 `recovered: unbound variable` 使 daemon 退出；
- `freely daemon stop` 不再报 `watchdog_candidates: unbound variable`；
- `bash -n` 通过，其它行为不变。
