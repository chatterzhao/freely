# Tasks: I-20261209T084530Z-A

- [x] T1 在 `pr-merge-guarded` 新增 `_merge_lock_pid_alive()`（`ps -p` 优先，`kill -0` 仅回退），并用它替换 `acquire_merge_lock()` 中的裸 `kill -0`（owner: I-20261209T084530Z-A）
- [x] T2 获取锁时写 `pid`/`started_at`/`develop_ref`；新增 `_reclaim_stale_merge_lock()` 做 pid 二次确认 + 判死 + age/develop_ref 证据 + JSON 审计（owner: I-20261209T084530Z-A）
- [x] T3 `projection-gate.sh:release_merge_lock()` 清理新增元数据文件后移除锁目录（owner: I-20261209T084530Z-A）
- [x] T4 扩展 `docs/system/workspace/scripts/tests/test-pr-merge-lock-queue`：AT-004 dead-holder 立即回收 + audit；保留 AT-001..003 回归（owner: I-20261209T084530Z-A）
- [x] T5 新增 `docs/system/workspace/scripts/tests/test-merge-lock-stale-reclaim.py`：dead/live pid 行为 + 静态判据（ps -p 优先、无裸 kill -0）（owner: I-20261209T084530Z-A）
- [x] T6 `docs/CROSS_PLATFORM_CONTRACT.md` 补陈旧锁回收/`ps -p` 判活条款（owner: I-20261209T084530Z-A）
- [x] T7 RED→GREEN：先跑测试确认 RED，再实现后跑两个测试文件全绿（owner: I-20261209T084530Z-A）
