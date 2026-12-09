# PRD: merge 锁陈旧持有者回收（跨平台存活判据）

## Goal

让 `freely pr-merge-guarded` 在锁持有者进程已死亡时自动、可审计地回收陈旧 merge 锁并继续，而不是因 Windows/Git-Bash 下 `kill -0` 误判存活而排队到 300s 超时；同时保持「真正存活的持有者仍被排队保护」这一互斥语义不变。

## 实现方案

1. **跨平台判活 helper**
   - 在 `pr-merge-guarded` 新增 `_merge_lock_pid_alive(pid)`：
     - pid 必须为纯数字，否则判死；
     - `ps` 可用时用 `ps -p "$pid"`（CP-004 权威判据，与 `freely_lock.process_alive` 同语义）；
     - `ps` 不可用才回退 `kill -0`。
   - `acquire_merge_lock()` 的存活判定改调该 helper，删除裸 `kill -0` 作为唯一判据。
2. **锁元数据**
   - 获取锁后写 `pid`、`started_at`（epoch）、`develop_ref`（当前 develop SHA，缺失则空）。
3. **陈旧锁回收**
   - 新增 `_reclaim_stale_merge_lock(lock_dir, pid, reason)`：
     - 二次确认：重新读取 `pid` 文件确认仍是同一 pid；`_merge_lock_pid_alive` 仍判死；
     - 读取 `started_at` 计算 age；读取当前 develop SHA 与 `develop_ref` 比较是否前进；
     - 追加 JSON line 到 `<git-common-dir>/freely-merge-lock-audit.log`（ts、pid、reason、age_secs、develop_ref、develop_now、develop_advanced）；
     - `rm -rf` 锁目录并返回 0。
   - `acquire_merge_lock()` 在 pid 判死时调用回收；无 pid 文件的孤儿锁也走同一审计路径。
4. **释放**
   - `projection-gate.sh` 的 `release_merge_lock()` 删除 `pid`/`started_at`/`develop_ref` 后移除锁目录。
5. **契约**
   - `docs/CROSS_PLATFORM_CONTRACT.md` §约定分层 5 与规则表补：锁持有者判活用 `ps -p`，陈旧锁回收必须二次确认并可审计。
6. **测试**
   - 新建 `docs/system/workspace/scripts/tests/test-merge-lock-stale-reclaim.py`：行为测试 helper（死 pid -> 非 0，活 pid -> 0）+ 静态断言（`ps -p` 优先、锁路径无裸 `kill -0` 唯一判据）。
   - 扩展 `docs/system/workspace/scripts/tests/test-pr-merge-lock-queue`：AT-004 死持有者锁被立即回收且写审计；AT-005 回收后能正常 acquire。

## Dev-Loop Handoff

- 实现文件：
  - `docs/system/workspace/scripts/worktree/pr-merge-guarded`
  - `docs/system/workspace/scripts/worktree/projection-gate.sh`
  - `docs/CROSS_PLATFORM_CONTRACT.md`
- 测试文件：
  - `docs/system/workspace/scripts/tests/test-merge-lock-stale-reclaim.py`（新增）
  - `docs/system/workspace/scripts/tests/test-pr-merge-lock-queue`（扩展）
- RED：先写测试，断言 `_merge_lock_pid_alive` 存在且死 pid 返回非 0；当前脚本无该函数 → 失败。
- GREEN：实现 helper + 回收 + 审计 + 释放清理；两个测试全绿。
- 运行 lane：`feature-local`；命令：`python3 docs/system/workspace/scripts/tests/test-merge-lock-stale-reclaim.py`、`bash docs/system/workspace/scripts/tests/test-pr-merge-lock-queue`。
