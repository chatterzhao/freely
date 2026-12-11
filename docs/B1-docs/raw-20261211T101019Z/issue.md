---
schema_version: '1'
local_id: raw-20261211T101019Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T101019Z-A
platform_ids:
  gitee:
    issue_id: IL27J6
    url: https://gitee.com/zhaoquan/freely/issues/IL27J6
    synced_at: ''
  github:
    issue_id: '5494'
    url: https://github.com/chatterzhao/freely/issues/5494
    synced_at: '2026-12-11T18:41:39Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T10:10:23Z'
updated_at: '2026-12-11T18:41:39Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261211T101019Z-A
source_candidate: docs/B1-docs/raw-20261211T101019Z/candidates.md#C-20261211T101019Z-A
completed_at: '2026-12-11T18:43:00Z'
closeout_note: '已物化为 I-20261211T101019Z-A 并完成 gate 基线修复'
severity: P2
---

# fix: develop 假脏时 pr-create 保留过期本地 ref 致 foreign raw 误报

<!-- workflow_kind: fix -->

## 现象

主仓 develop 工作区 dirty 时（含手工 `git reset` 后的 untracked/假脏、`freely init` 追加 AGENTS.md 等），`pr-create-guarded` Step 1b 在 `pr-create-guarded:200-201` 命中 dirty guard，打印 `keeping local ref` 跳过同步。随后治理门禁用**过期的本地 develop ref** 跑 `governance-merge-gate --range develop..HEAD`，把别的设备刚合入 origin/develop 的 raw 当成"本 PR 混入的 foreign raw"，报 `GATE 1: timestamp mismatch`，本 PR 被误拦（本次实测一次报 35 个 foreign key）。

## 复现

1. 主仓 develop 工作区有任意 dirty（untracked `docs/B1-docs/raw-*` 或已跟踪文件 M）。
2. 在 fix 工位跑 `freely pr-create-guarded`。
3. Step 1b 输出 `warning: develop checked out in primary worktree but dirty; keeping local ref`。
4. Step 2c 治理门禁误报 foreign raw，PR 创建被拦。

## 根因

`raw-20261208T145938Z` 为修 `update-ref` 只改 ref 不改工作区的问题，把 checked-out 分支改成 `merge --ff-only`，并加了 dirty guard——develop dirty 时直接跳过同步。但该跳过路径没有回到 `raw-20261208T050226Z` 的并发安全目标：门禁基线仍绑定本地可变 develop ref，而没有改用本次已 fetch 的 origin/develop。两个修复在该场景相互打架。

## 证据

dirty 的 7 个 raw 文档（123321Z/124043Z/130200Z/073212Z/075636Z/080419Z/080613Z）的 issue.md 均已在 origin/develop（`git cat-file -e` 验证 YES），属假脏，可安全由 origin 快进恢复；本地 HEAD `082527f2` 落后 origin/develop 109 提交。其中 `task-lifecycle-scan.py`、`deploy-skills` 工作区内容已等于 origin/develop。

## 期望

1. pr-create Step 1b 在主仓 develop dirty 无法 ff 时，不要静默用过期本地 ref；改用本次已 fetch 的 origin/develop (FETCH_HEAD) 作为 gate 基线（`gate --range origin/develop..HEAD`），保证只含本分支改动。
2. 或明确报可操作错误（提示先同步/清理 develop），不要误判 foreign raw。
3. 补回归测试：develop dirty + 本地落后 origin 时，断言门禁基线取 origin/develop，不误报 foreign。
4. 与 raw-20261208T050226Z / raw-20261208T145938Z / raw-20261210T130754Z 协同，不重复实现、不放宽门禁。

## 边界

不放宽 develop 保护；不用 `update-ref` 改 checked-out 分支；不丢弃他人未提交工作。

> **Freely 治理**：这是 raw issue `raw-20261211T101019Z`。实现前请用 `wt-create --raw-key 20261211T101019Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
