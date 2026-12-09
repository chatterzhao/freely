# Implementation Decision Note — I-20261209T084530Z-A

- issue_id: I-20261209T084530Z-A

## Implementation Decision Note

- decision: 在 `pr-merge-guarded` 内局部实现 `_merge_lock_pid_alive()`（`ps -p` 优先、`kill -0` 仅回退），并新增 `_reclaim_stale_merge_lock()`：pid 文件二次确认 + 判死 + 锁 age/develop_ref 证据 + JSON 审计，随后删除锁目录继续。
- why_this: CP-004 已指定 `ps -p` 为 MSYS pid 权威判据，`freely_lock.process_alive` 已把同一结论落在 Python 侧；锁阶段引入跨 worktree `worktree-common.sh` 会带来 develop/source 版本错配风险，所以选择在锁脚本内做局部 helper。审计写到 git-common-dir，工位删除后仍可追溯。
- alternatives_considered: (A) 只替换 `kill -0` 为 `ps -p`——满足判活但缺二次确认/审计；(B) 抽共享 shell helper 到 `worktree-common.sh`——单点可测但锁阶段 source 目标版本不确定；(C) 仅靠 `develop_ref` 变化判 stale——无法区分真正长时间 merge。最终选 A+C 的局部实现。
- boundary_non_goals: 不改 merge 互斥语义与超时/间隔默认值；不回收「pid 存活但 develop 未前进」的锁（可能是正常长 merge）；不新增跨 worktree 依赖；不改 `MERGE_LOCK_TIMEOUT`。
- residual_risk: 极端环境无 `ps` 时回退 `kill -0`，Windows 下仍可能误判；审计记录 `ps_available=false` 便于发现。锁目录 mtime 精度依赖文件系统，age 仅作证据不作唯一判据。
