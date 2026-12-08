---
b1_id: B1-20261207T095916Z
phase_state: completed
source_raw: raw-20261207T095916Z
source_url: https://github.com/chatterzhao/freely/issues/4960
produced_candidate: C-20261207T095916Z-A
created_at: 2026-12-08
---

# B1_IBM: 并发 merge 排队能力 + dry-run 前置引导

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）：
  - 机制名 `acquire_merge_lock` / `MERGE_LOCK_TIMEOUT` / `waited` / `interval` → 仅命中 `docs/system/workspace/scripts/worktree/pr-merge-guarded:79-130`（定义处 + 调用处 `:715`），无其它使用点。
  - 命令名 `pr-merge-guarded` / `--dry-run` / `MERGE-GUARD` → `docs/system/workspace/scripts/worktree/pr-merge-guarded`、`docs/system/workspace/scripts/bin-inventory.md`、`docs/system/workspace/commands.md`。
  - 历史 raw key `raw-20260619T045626Z` / `raw-20260701T081450Z` → `docs/B1-docs/raw-20260619T045626Z/candidates.md`（在 do_initial_merge 前加锁）、`docs/B1-docs/raw-20260701T081450Z/issue.md`（mkdir 与 pid 写入竞态 / 孤儿锁诊断）。
- 怀疑多份文档：是——存在「当前生效实现（pr-merge-guarded）」「历史局部文档（旧 raw 讨论孤儿锁/加锁时机）」「当前权威恢复点（pr-merge-guarded 现状 + 相关契约测试）」三类，不能只读一份 issue 即下结论。
- 三类分层表：
  - 当前生效实现：`docs/system/workspace/scripts/worktree/pr-merge-guarded:74-145`（锁目录、acquire/release、stale/orphan 清理）——权重：现状。
  - 历史局部文档：`docs/B1-docs/raw-20260701T081450Z/issue.md`（孤儿锁/竞态）、`docs/B1-docs/raw-20260619T045626Z/candidates.md`（加锁时机）——权重：仅背景。
  - 当前权威恢复点：`pr-merge-guarded` 现状 + `docs/system/workspace/scripts/tests/test-merge-guarded`、`test-freely-start-times-out-on-active-slot-switch-lock`——权重：当前真相与验收范式。
- 矛盾清单：
  1. `:81` 定义 `MERGE_LOCK_TIMEOUT=300 / waited=0 / interval=2` 并 `:129` 打印 `waited ${waited}s`，暗示存在排队等待；但 `:86-96` LIVE_LOCK 分支命中活跃锁后直接 `return 1`（fail-fast），`waited` 从不自增 → 配置/提示与真实行为矛盾（dead config）。
  2. `raw-20260701T081450Z` 讨论的是「无 pid 时直接等超时」，与当前已实现 stale/orphan 自动清理不再一致——该历史文档已过期，不能当现状。
- 二元决策：**继续**。方向：落地轮询排队（Option A），并在超时/忙碌提示中引导并行 dry-run 预判；正式 merge 拿锁后照旧重验。

### 外部锚点（引用原文，至少两类）

- 设计文档（dead config 即意图证据）：`pr-merge-guarded:81`「local timeout="${MERGE_LOCK_TIMEOUT:-300}" waited=0 interval=2」+ `:129`「echo "[MERGE-GUARD] merge lock acquired (waited ${waited}s)."」——设计本意是轮询等待。
- 门禁源码注释/理由：`pr-merge-guarded:75-77`「Use --git-common-dir so the lock is in the main repo, not a worktree subdir … the lock must protect the shared develop branch.」——锁必须跨 worktree 保护 develop，排队不应改变共享范围。
- 既有同类实现（轮询+超时范式）：`docs/system/workspace/scripts/tests/test-freely-start-times-out-on-active-slot-switch-lock`「freely start should time out ... behind an active ... lock」——同一仓库已有「活跃锁 → 轮询 → 超时干净失败」的验收范式。
- 既有验收测试：`docs/system/workspace/scripts/tests/test-merge-guarded`（合并门禁行为基线）。
- 现有 dry-run 只读语义：`pr-merge-guarded:711-716`「if [[ "$dry_run" != "1" ]]; then ... acquire_merge_lock ...」+ `:827`「--dry-run complete.」——dry-run 不拿锁、不产生 merge 副作用。

- 判定（五选一，必须给证据）：**实现未完成**。设计（超时/轮询参数、共享锁保护 develop）已存在，stale/orphan 清理已实现，仅「活跃锁 → 轮询等待 → 超时中止」这一段未落地，且提示缺 dry-run 引导。
- 与既有断言的冲突：无。现有 fail-fast 无测试钉死「第二会话必须立即失败」；实现排队不推翻任何既有断言。正式 merge 拿锁后重验的语义保持不变。
- 影响面：`pr-merge-guarded` 的 acquire_merge_lock 活跃锁分支、LIVE_LOCK/超时提示文案、`--help`/命令文档中的并发语义说明；新增契约测试。不改锁目录位置、不改 dry-run 只读语义、不加 waiver。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（workflow capability）——merge 门禁的并发调度能力。
- Q2 职责边界：与「锁目录 / stale-orphan 清理 / 正式 merge 重验」同属 pr-merge-guarded 的 merge-lock 机制，由该脚本独家拥有判定；不新增第二套锁。
- Q3 结构性冲突：无。排队只是让同一把锁的争用更友好，不要求「每个文档一个工位」「每次同步都走 IBM」这类反设计。
- Q4 门禁失配：现有门禁（PR verdict / review / local↔remote / evidence / projection）测的是合并正确性，与「是否等待」正交；本轮不改这些判据，只在拿锁前增加有界等待。不绕过任何门禁。

## Input

- raw-20261207T095916Z（GitHub #4960 / Gitee IL138Z），P2，kind=feature。
- 现象：多会话/多 worktree 并发合并 develop 时，第二个 merge 直接 fail-fast；存在从未使用的排队配置（dead config）；dry-run 只读预判能力已具备但无引导。

## Problem

- `acquire_merge_lock` 在检测到 LIVE_LOCK 时立即 `return 1`，`MERGE_LOCK_TIMEOUT/waited/interval` 全部是 dead config。
- 并发场景下后到者需人工反复重试；dead config 又误导维护者以为有 300s 排队。
- dry-run 是安全只读的，却未被提示可在他人合并期间并行预判。

## Brainstorm

### Option A: 实现轮询排队（推荐）
- 活跃锁时 `sleep interval` + `waited += interval` 轮询，最多 `MERGE_LOCK_TIMEOUT` 秒；超时打印明确中止（含 pid/lock/已等待时长/可并行跑 `--dry-run` 预判的引导）后返回 1。
- 好处：兑现既有配置意图；多会话并发从「人工重试」变为「自动排队」；保留 stale/orphan 自动清理与共享锁范围。
- 代价：单个 merge 最长等待 300s（有界，可 env 覆盖）；需补契约测试。

### Option B: 维持 fail-fast + 删除 dead config
- 删除 `MERGE_LOCK_TIMEOUT/waited/interval`，把「立即失败、请稍后重试」写进提示与文档。
- 好处：实现最小、语义诚实。
- 代价：放弃排队体验；并发仍靠人工重试；与「优秀 freely」方向相悖。

## Decision: Option A（实现轮询排队）+ dry-run 前置引导

- 理由：既有配置已声明排队意图，Option A 兑现设计、消除 dead config 误导，并显著改善多会话并发体验；风险可控（仅活跃锁分支，有界等待，超时干净失败，锁范围与门禁不变）。
- 保底约束：正式 merge 拿锁后仍按原顺序重验（PR verdict / review / local↔remote sync / evidence / projection 均在 acquire_merge_lock 之后执行，天然满足）；dry-run 只作预判、不替代正式 merge。

## Candidate

- candidate_id: C-20261207T095916Z-A
- status: promoted
- milestone: M-20261207T095916Z-A
- promoted_issue_id: I-20261207T095916Z-A
