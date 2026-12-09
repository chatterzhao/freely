---
schema_version: '1'
local_id: raw-20261209T084530Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T084530Z-A
platform_ids:
  gitee:
    issue_id: IL1NPC
    url: https://gitee.com/zhaoquan/freely/issues/IL1NPC
    synced_at: ''
  github:
    issue_id: '5197'
    url: https://github.com/chatterzhao/freely/issues/5197
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/issues/I-20261209T084530Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T08:45:32Z'
updated_at: '2026-12-09T09:15:46Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T084530Z-A
source_candidate: ''
completed_at: '2026-12-09T09:20:00Z'
closeout_note: ''
severity: P1
---

# fix: merge 锁持有者进程死亡后不回收，kill -0 误判致所有 merge 卡死

<!-- workflow_kind: fix -->

## 现象
`freely pr-merge-guarded` 在**没有任何 merge 在跑**的情况下，永久卡在等待锁：

```
[MERGE-GUARD] another merge is in progress (pid 2529); waiting 2s (0s/300s) before retry...
[MERGE-GUARD] another merge is in progress (pid 2529); waiting 2s (2s/300s) before retry...
...（持续到 300s 超时后中止）
```

锁目录 `<git-common-dir>/freely-merge-lock` 的 `pid` 文件写着 `2529`，但该进程**早已不存在**：

```
$ tasklist //FI "PID eq 2529"
信息: 没有运行的任务匹配指定标准。
```

同时 `develop` 未前进、无任何 merge 进程在跑。锁是**陈旧（stale）**的。

## 根因
`docs/system/workspace/scripts/worktree/pr-merge-guarded` 的 `acquire_merge_lock()` 用 `kill -0 "$lock_pid"` 判存活：

```bash
if [[ -n "$lock_pid" ]] && kill -0 "$lock_pid" 2>/dev/null; then
  # Bounded polling queue (raw-20261207T095916Z): a second session waits
  # for the live lock to free instead of fail-fast. ...
```

在 Windows / Git-Bash（MSYS）环境下，**`kill -0` 对已死亡 PID 会误判为存活**，于是：

1. 持有者进程异常退出（本次是上游 `pr-merge-guarded` 被 `timeout` 终止），锁目录与 `pid` 文件残留；
2. 后续每次 merge 都判定「另一个 merge 仍在进行」，进入 300s 轮询；
3. 300s 后**中止**，而不是回收陈旧锁；
4. 结果：**所有 merge 永久阻塞**，必须人工 `rm -rf` 锁目录才能恢复。

## 影响面
- 任何被中断（`timeout` / Ctrl-C / 进程崩溃）的 `pr-merge-guarded` 都会留下陈旧锁。
- 陈旧锁会阻塞**整个仓库**的所有后续 merge，不只是原分支。
- 门禁自述的并发设计是「第二个 session 排队等 live lock」，但没有「持有者已死」的回收路径 —— 设计不完整。
- 与 `docs/CROSS_PLATFORM_CONTRACT.md` 的进程/锁条款相关（该契约是跨平台唯一真源，但未见「陈旧锁回收」要求）。

## 期望
1. `acquire_merge_lock()` 增加**陈旧锁回收**：当 `pid` 文件指向的进程已不存在时，判定为 stale，回收锁目录并继续，而不是排队 300s 后中止。
2. 存活判定必须跨平台可靠：Windows 下不能只依赖 MSYS `kill -0`（已实测误判）。应改用可移植判据（例如 `tasklist` / `ps` 交叉验证，或平台原生探测），并在 `docs/CROSS_PLATFORM_CONTRACT.md` 补对应规则。
3. 回收前必须二次确认：锁目录 mtime + pid 存活 + develop ref 是否前进，避免误回收**真正在跑**的 merge。
4. 陈旧锁回收要留可审计日志（谁回收、何时、stale 判据是什么）。

## 边界
- 不放宽 merge 互斥语义：真正在跑的 merge 仍必须被保护。
- 不允许用「忽略锁」的方式绕过（那会破坏 develop 串行合并保证）。
- 判据进 `CROSS_PLATFORM_CONTRACT.md`，实现引用，不重复写。

## 验收
- GREEN：持有者进程已死时，`pr-merge-guarded` 能回收陈旧锁并正常完成 merge（不等待 300s）。
- GREEN：持有者进程**存活**时，第二个 session 仍排队等待（现有语义不变）。
- GREEN：有针对性单测覆盖 stale 回收与 live 排队两条路径。
- 回归：正常 merge 路径不受影响。

## 来源
推进 `raw-20261209T054003Z`（dropped 收口）时实测：上游 `pr-merge-guarded` 被 `timeout` 终止后留下陈旧锁（pid 2529，`tasklist` 确认不存在），导致后续 merge 全部卡在 300s 轮询；需人工 `rm -rf <git-common-dir>/freely-merge-lock` 才恢复。

> **Freely 治理**：这是 raw issue `raw-20261209T084530Z`。实现前请用 `wt-create --raw-key 20261209T084530Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
