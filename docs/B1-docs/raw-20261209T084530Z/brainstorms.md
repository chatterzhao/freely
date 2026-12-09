---
b1_id: B1-20261209T084530Z
phase_state: completed
source_raw: raw-20261209T084530Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1NPC
produced_candidate: C-20261209T084530Z-A
created_at: 2026-12-09
---

# B1_IBM: merge 锁陈旧持有者回收（跨平台存活判据）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- **关键词族表（搜 `docs/`、`bin/`、`.freely/`、`docs/system/workspace/scripts/`）**
  - 机制名 `merge lock` / `freely-merge-lock` / `acquire_merge_lock` → `docs/system/workspace/scripts/worktree/pr-merge-guarded`、`docs/system/workspace/scripts/tests/test-pr-merge-lock-queue`
  - 进程判据 `kill -0` / `ps -p` / `process_alive` / MSYS pid → `docs/system/workspace/scripts/runtime/freely_lock.py`、`docs/CROSS_PLATFORM_CONTRACT.md`、`docs/system/workspace/scripts/quality/cross-platform-gate.py`
  - 并发来源 raw key `raw-20261207T095916Z`（排队语义）→ `test-pr-merge-lock-queue` 的 AT-001..AT-003
- **怀疑多份文档**：同一「锁存活判据」至少三处表述——① 当前实现（`pr-merge-guarded` 内联 `kill -0`）；② 跨平台契约（CP-004 要求 `ps -p`/`process_alive`）；③ 静态门禁规则（`cross-platform-gate.py` RULE_HELP）。三者不一致，不能只读当前实现。
- **三类分层表**

| 层次 | 路径 | 权重 |
|---|---|---|
| 当前生效实现 | `docs/system/workspace/scripts/worktree/pr-merge-guarded:95-158`（`acquire_merge_lock`） | 现状，但不是正确性依据 |
| 历史局部文档 | `docs/system/workspace/scripts/tests/test-pr-merge-lock-queue`（raw-20261207T095916Z 的排队契约） | 仅背景：证明了「排队」语义，未覆盖「死持有者」 |
| 当前权威恢复点 | `docs/CROSS_PLATFORM_CONTRACT.md` CP-004 + `docs/system/workspace/scripts/runtime/freely_lock.py:process_alive` | 当前真相：MSYS pid 必须用 `ps -p`/`process_alive` |

- **矛盾清单**
  - `pr-merge-guarded` 用裸 `kill -0` 判锁持有者存活；`CROSS_PLATFORM_CONTRACT.md` CP-004 明令 MSYS pid 用 `ps -p`/`process_alive`。二者直接冲突，契约优先。
  - `acquire_merge_lock` 已有 `kill -0` 返回假时的自动清锁分支，但 Windows 上 `kill -0` 对死 PID 返回真，该分支永远走不到——「有回收代码」不等于「回收生效」。
  - `test-pr-merge-lock-queue` 只覆盖 live 排队/超时/dry-run，没有 dead-holder 用例，缺口未被测试锁定。
- **二元决策**：**继续**。方向：把锁存活判据改为跨平台可靠的 `ps -p`（Python `process_alive` 的 shell 等价物），并补齐回收前二次确认与审计；不放宽互斥语义。

### 外部锚点（引用原文）

- **跨平台契约**：`docs/CROSS_PLATFORM_CONTRACT.md` CP-004「MSYS pid 用 `ps -p`/`process_alive`」；§约定分层 5「pid 检查用 `ps -p`」。
- **权威实现**：`docs/system/workspace/scripts/runtime/freely_lock.py:40-59` `process_alive()` docstring 原文：「Git Bash reports MSYS pids in $$, so ps (which agrees with that space) is authoritative; os.kill(pid, 0) and OpenProcess use Windows pids instead.」
- **静态门禁**：`docs/system/workspace/scripts/quality/cross-platform-gate.py:31` CP-004「MSYS pids must be checked with ps -p / process_alive, not bare os.kill(pid, 0)」。
- **既有并发契约**：`docs/system/workspace/scripts/tests/test-pr-merge-lock-queue` 文件头「AT-001: a second session WAITS behind a live lock and acquires after it frees」「AT-002: waiting past MERGE_LOCK_TIMEOUT aborts ... does not clobber the live lock」。
- **现状实现**：`pr-merge-guarded` 的 `if [[ -n "$lock_pid" ]] && kill -0 "$lock_pid" 2>/dev/null; then`。

- **判定**：**实现偏差**。契约（CP-004）与权威 helper 已给出正确判据，`pr-merge-guarded` 的锁实现未遵循；同时回收路径缺少「二次确认 + 可审计日志」两项防御，属于实现未完成部分。
- **与既有断言的冲突**：有。CP-004 与裸 `kill -0` 冲突，应改实现（把锁判活切到 `ps -p`），不得改契约放宽。
- **影响面**：`pr-merge-guarded` 锁获取/释放、`projection-gate.sh` 的 `release_merge_lock`、`test-pr-merge-lock-queue`（新增 stale 用例）、`CROSS_PLATFORM_CONTRACT.md`（补「陈旧锁回收」要求）。

## 0.1 全局适配反思（四问）

- **Q1 类别**：流程能力（受保护分支串行合并的锁可靠性），非生命周期/副本传播变更。
- **Q2 职责边界**：与 `freely_lock.process_alive`（存活判据唯一真源）、`merge_lock_dir`/`release_merge_lock`（锁生命周期）共享职责；最终判定归 `pr-merge-guarded`，判据归 CP-004。
- **Q3 结构性冲突**：不会。按字面实现只替换判活函数并补二次确认，不改变「同一仓库串行合并」语义，无需每文档/每同步建工位。
- **Q4 门禁失配**：现有静态门禁只查 Python `os.kill(pid,0)`，不查 shell `kill -0`，维度不完全一致；本轮把判据收敛到可测的 shell helper，并用契约条目 + 单测锁定，不放宽门禁。

## Input

- raw：`raw-20261209T084530Z`（Gitee IL1NPC / GitHub #5197），P1。
- 现象：上游 `pr-merge-guarded` 被 `timeout` 终止后，`.git/freely-merge-lock/pid` 残留死 PID（2529）；Windows/Git-Bash 下 `kill -0` 误判其存活，后续所有 merge 排队 300s 后中止，须人工 `rm -rf` 锁目录。

## Problem

1. 存活判据跨平台不可靠：裸 `kill -0` 在 MSYS 对死 PID 返回真。
2. 陈旧锁回收分支存在但不可达（被误判存活挡住）。
3. 回收缺二次确认（锁 mtime / develop ref / pid 文件一致性）与审计留痕。
4. 既有测试无 dead-holder 用例。

## Brainstorm

### Option A: 只把 `kill -0` 换成 `ps -p`（最小改动）

- 优点：直接符合 CP-004，改一行判据；风险最低。
- 缺点：回收仍无二次确认/审计；测试只覆盖「能回收」，不锁「误回收防护」。

### Option B: 抽 shell helper `freely_pid_alive()` 放共享库，锁改用 helper + 二次确认 + 审计

- 优点：判据单点可测；`worktree-common.sh` 已被多个 worktree 脚本使用；回收可审计。
- 缺点：`pr-merge-guarded` 当前未 source `worktree-common.sh`，引入依赖需处理 develop/source-branch 版本错配。

### Option C: 锁目录内写 `started_at` + `develop_ref`，结合 `ps -p` 判活做二次确认

- 优点：满足 issue 验收第 3 条「锁 mtime + pid 存活 + develop ref 是否前进」；证据齐全。
- 缺点：多写两个小文件；`release_merge_lock` 需同步清理。

## Decision: Option A + C（不引入跨树 source 依赖）

- `pr-merge-guarded` 内联 `_merge_lock_pid_alive()`：优先 `ps -p`（CP-004），仅在 `ps` 不可用时回退 `kill -0`；判据与 `freely_lock.process_alive` 语义一致。
- 获取锁时写 `pid` / `started_at` / `develop_ref`；回收前二次确认：pid 文件未变、`ps -p` 判死、锁目录 age 与 develop 是否前进写入审计。
- 回收/孤儿锁清理统一写审计日志（git-common-dir 下 `freely-merge-lock-audit.log`，JSON line）。
- `release_merge_lock` 删除新增文件后移除锁目录，避免残留。
- 扩展 `test-pr-merge-lock-queue`：AT-004 dead-holder 立即回收、AT-005 静态断言锁判活不使用裸 `kill -0`。
- 更新 `CROSS_PLATFORM_CONTRACT.md`：锁/进程条款补「陈旧锁回收必须可审计、判据用 `ps -p`」。

## Candidate

- candidate_id: C-20261209T084530Z-A
- status: promoted
- milestone: M-20261209T084530Z-A
- promoted_issue_id: I-20261209T084530Z-A
