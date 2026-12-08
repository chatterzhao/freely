---
schema_version: '1'
local_id: raw-20261207T095916Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T095916Z-A
platform_ids:
  gitee:
    issue_id: IL138Z
    url: https://gitee.com/zhaoquan/freely/issues/IL138Z
    synced_at: ''
  github:
    issue_id: '4960'
    url: https://github.com/chatterzhao/freely/issues/4960
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/worktree-lifecycle/merge-lock-queue/raw-20261207T095916Z/issues/I-20261207T095916Z-A.md
last_synced_comment_at:
  github: '2026-12-08T04:40:50Z'
  gitee: '2026-12-08T04:40:50Z'
hash: ''
created_at: '2026-12-07T09:59:16Z'
updated_at: '2026-12-08T04:40:57Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T095916Z-A
source_candidate: ''
completed_at: '2026-12-08T04:40:49Z'
closeout_note: ''
severity: P2
---

# feat: 并发 merge 排队能力缺失（dead config）+ 缺 dry-run 前置引导

## 问题

多会话 / 多 worktree 并发合并 develop 时，第二个 merge 会直接 fail-fast 失败，而非排队等待。代码里存在一套从未被使用的排队配置（`MERGE_LOCK_TIMEOUT` / `waited` / `interval`），提示原本设计过轮询排队但没有实现，反而误导维护者以为有排队保护。

## 证据（2026-12-07 实测，`docs/system/workspace/scripts/worktree/pr-merge-guarded`）

- `:78 acquire_merge_lock` 中 `MERGE_LOCK_TIMEOUT=300`、`waited=0`、`interval=2` 在 `:80` 定义，但全仓无任何使用点（grep 仅命中定义行）。
- `:86-96` LIVE_LOCK 分支检测到活跃锁后直接 `return 1`（fail-fast），不 sleep、不轮询、不超时等待；`waited` 从不递增，`:128` 打印的 `waited ${waited}s` 恒为 0。
- 锁目录用 `--git-common-dir`（`:76`），多 worktree 共享、保护 develop，设计正确；stale/orphan 锁自动清理（`:97-124`）也正确。
- `:706-708` dry-run 不获取锁，`:815` 在测试工位副作用之前提前返回 → dry-run 是安全只读的，可在别人合并期间并行跑，但当前没有引导用户这么做。

## 影响

- 并发 merge 时后到者直接失败，需人工反复重试；多会话共享 `.git` 时表现为 develop / origin/develop 状态反复变化，增加理解式冲突处理的负担（本次 feedback-edit 收口即遇到）。
- dead config 让维护者误以为存在 300s 排队等待，实际是瞬时 fail-fast，排障预期不符。
- dry-run 预判能力已具备却未被引导使用，用户不知道可以在别人合并时先跑只读预判提前发现问题。

## 期望

1. 明确并发策略并二选一落地：(a) 实现排队——用上 `MERGE_LOCK_TIMEOUT` / `waited` / `interval`，活跃锁时轮询等待并在超时后给出明确中止；(b) 若确定维持 fail-fast——删除 dead config，并把 fail-fast 语义写进提示与文档，消除误导。无论哪种，正式 merge 拿锁后必须重验（PR verdict / review / local↔remote sync / evidence），dry-run 结果只作预判、不替代重验。
2. 引导前置 dry-run：在 fail-fast 提示中告知可先并行跑 `--dry-run` 做只读预判，提前发现 PR/证据/同步问题，减少并发冲突暴露到拿锁之后。
3. 补契约测试：并发锁下第二会话要么按策略排队并最终成功、要么超时后明确失败；dry-run 期间不获取锁、不产生副作用。

## 明确边界

- 不引入显式 waiver / scope-skipping（已否决）。
- 不改变锁的共享范围（继续用 `--git-common-dir` 保护 develop）。
- 不把 dry-run 当作正式 merge 的替代；dry-run 只读、正式 merge 拿锁后重验的现有语义保持不变。
- 与 raw-20261207T082750Z（证据门禁 fail-open）、raw-20261207T083400Z（跑测试前对齐上游）、raw-20261207T094311Z（projection record/verify）独立，不合并——它们都不覆盖"并发 merge 排队策略 + dead config + dry-run 前置引导"。

> **Freely 治理**：这是 raw issue `raw-20261207T095916Z`。实现前请用 `wt-create --raw-key 20261207T095916Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T044050Z
- source: system
- event: promote_finalized
- children: ["I-20261207T095916Z-A"]

拆解为以下任务:
1. [I-20261207T095916Z-A](will-be-updated)
