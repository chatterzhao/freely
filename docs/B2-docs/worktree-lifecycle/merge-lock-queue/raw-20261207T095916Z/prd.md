# PRD: 并发 merge 排队 + dry-run 前置引导

- issue_id: I-20261207T095916Z-A
- raw: raw-20261207T095916Z (GitHub #4960 / Gitee IL138Z)
- epic/story: worktree-lifecycle / merge-lock-queue

## Goal

消除 `pr-merge-guarded` merge-lock 的 dead config，落地「活跃锁 → 有界轮询排队 → 超时明确中止」，
并在忙碌/超时提示中引导并行只读 `--dry-run` 预判；dry-run 保持无锁无副作用，正式 merge 拿锁后照旧重验全部门禁。

## 实现方案

1. `docs/system/workspace/scripts/worktree/pr-merge-guarded`
   - `acquire_merge_lock` LIVE_LOCK 分支：把「立即 return 1」替换为有界轮询：
     - `if [[ "$timeout" -le 0 ]]` 时保持 fail-fast（兼容）；
     - 否则若 `waited >= timeout` → 打印超时中止块（含 pid、锁路径、已等待秒数/上限，并引导
       `freely pr-merge-guarded --dry-run <target> <source>` 只读预判；声明正式 merge 拿锁后仍重验）→ return 1；
     - 否则 `echo 等待提示; sleep "$interval"; waited=$((waited+interval)); continue`。
   - 保留 stale/orphan 清理、`--git-common-dir` 锁目录、release/trap。
   - 更新 usage/help 文本：说明并发时排队等待、超时清理、dry-run 只读预判引导。
2. 新增契约测试 `docs/system/workspace/scripts/tests/test-pr-merge-lock-queue`，并登记进 `bin/test-all` 的 CORE 与 CI_CORE。
3. 同步并发语义到命令文档（`docs/system/workspace/commands.md` 若含 pr-merge 条目）。

## Dev-Loop Handoff

- 文件：`docs/system/workspace/scripts/worktree/pr-merge-guarded`、`docs/system/workspace/scripts/tests/test-pr-merge-lock-queue`、`bin/test-all`、命令文档。
- RED：先写测试，确认「当前实现下第二会话立即失败、无 waited 累计、dry-run 行为」中至少排队/超时断言为 RED。
- GREEN：实现轮询后测试全绿；跑 `bin/test-all` 相关子集不回归。
- 不改锁范围、不加 waiver、不改 dry-run 语义。
