---
schema_version: '1'
local_id: raw-20261104T080132Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080132Z-A
platform_ids:
  gitee:
    issue_id: IKSWBR
    url: https://gitee.com/zhaoquan/freely/issues/IKSWBR
    synced_at: ''
  github:
    issue_id: '4171'
    url: https://github.com/chatterzhao/freely/issues/4171
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/state-atomic/raw-20261104T080132Z/issues/I-20261104T080132Z-A.md
last_synced_comment_at:
  github: '2026-12-08T16:17:43Z'
  gitee: '2026-12-08T16:17:43Z'
hash: ''
created_at: '2026-11-04T08:01:32Z'
updated_at: '2026-12-08T16:30:47Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261104T080132Z-A
source_candidate: docs/B1-docs/raw-20261104T080132Z/candidates.md#C-20261104T080132Z-A
completed_at: '2026-12-08T16:20:00Z'
closeout_note: ''
---

# fix: session 状态机依赖文件系统，缺少原子写与恢复

## 根因
session 状态以文件为真相（`.freely/run/*.env`、state 文件），写入无原子性、无版本号、无租约；并发与崩溃场景下状态可能损坏或停留在中间态。

## 证据
- `.freely/run/` 下多个 `.env` 状态文件由 `source` 读入。
- `runtime/freely:14992-15039` 用 heredoc 写状态，变量直接插值无转义。
- 状态写入无 tmp+rename，无 fsync；崩溃可能留下半写文件。
- 无分布式锁，多工位并发写同一状态目录时无互斥。

## 影响
- 崩溃后状态可能不可解析，恢复流程判断错误。
- 并发写导致状态互相覆盖。
- 无法从状态文件判断写入者与写入时间。

## 修复方案
1. 状态写入统一为 `tmp + rename` 原子写，带 `schema_version`、`writer_pid`、`updated_at`。
2. 读侧校验版本与完整性，解析失败进入显式 `corrupt` 状态而非默认值。
3. 多工位场景用目录级锁或 db 单写者，禁止并发直接写同一文件。
4. 为状态机补一张合法转移表，非法转移即报错。

## 验收标准
- RED：写入过程中 kill 进程，重启后状态文件必须可解析或显式标记 corrupt；当前可能半写。
- GREEN：所有状态写入走同一原子写函数，无裸重定向写状态文件。
- GREEN：状态文件含 `schema_version`/`writer_pid`/`updated_at`。
- GREEN：非法状态转移有测试断言报错。

### comment-20261208T161743Z
- source: system
- event: promote_finalized
- children: ["I-20261104T080132Z-A"]

拆解为以下任务:
1. [I-20261104T080132Z-A](will-be-updated)
