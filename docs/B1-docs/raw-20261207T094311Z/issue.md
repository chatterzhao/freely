---
schema_version: '1'
local_id: raw-20261207T094311Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T094311Z-A
platform_ids:
  gitee:
    issue_id: IL131O
    url: https://gitee.com/zhaoquan/freely/issues/IL131O
    synced_at: ''
  github:
    issue_id: '4958'
    url: https://github.com/chatterzhao/freely/issues/4958
    synced_at: '2026-12-07T13:57:24Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/projection-lock-gate/raw-20261207T094311Z/issues/I-20261207T094311Z-A.md
last_synced_comment_at:
  gitee: '2026-12-07T13:53:47Z'
  github: '2026-12-07T14:02:42Z'
hash: ''
created_at: '2026-12-07T09:43:11Z'
updated_at: '2026-12-08T03:51:54Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T094311Z-A
source_candidate: docs/B1-docs/raw-20261207T094311Z/candidates.md#C-20261207T094311Z-A
completed_at: '2026-12-07T13:55:00Z'
closeout_note: ''
severity: P1
---

# fix: 投影 record 不更新副本且 verify 不在 git 门禁，漂移可合入 develop

## 问题

`projection.lock` 一致性机制有两个独立缺口，导致"改真源不重录投影"的提交能一路合进 develop，CI 恒红也拦不住。

## 证据（2026-12-07 实测）

develop 上三个 sha 互不相同：
- `projection.lock` 记录的 truth sha：`ae55c9bc`
- 真源 `docs/system/workspace/hooks/pre-commit.sh`：`8d72c254`
- 副本 `.githooks/pre-commit`：`1457ba76`

缺口 1 — `projection_verify.py` 的 `record()`（约 :260-263）只写 `projection.lock`，**从不更新副本内容**；设计注释自称 "Nothing here mutates a projection"。所以改真源后跑 record，只是把 lock 的 hash 刷成新值，副本文件永远是旧的。

缺口 2 — `projections verify` 没有任何 pre-commit / pr-merge 门禁调用点。全仓搜索只有 `test-projection-consistency.py` 和 `deploy-skills` 调用它；`docs/system/workspace/hooks/` 与 `.githooks/` 里都没有。于是漂移只能在 `bin/test-all --ci` 里事后被发现。

触发实例：并发会话提交 `3fc7958f8` 只改 hook 真源 17 行、未同步副本也未重录 lock，随合并进 develop（`e84db9abf`）。叠加 pr-merge 证据门禁 fail-open（raw-20261207T082750Z），CI 恒红仍不阻塞合并。

## 影响

- Git hook 真源与执行副本不一致：门禁行为以旧副本为准，新的 `HOOK` 检查根本不生效。
- develop 上 `bin/test-all --ci` 恒红 3 项（test-projection-consistency / test-runtime-tdd-evidence / test-runtime-unit，后两者经 unit corpus 间接受影响）。
- 手工 `record` 不能修复，因为它不写副本——必须手工同步副本 + 重录 lock，操作反直觉，容易做错。

## 期望

1. `record` 在改真源后应能同步副本（或提供明确的 `--sync` 动作），使"改真源后重录"成为可自愈的正确操作，而不是制造第二种不一致。
2. `projections verify` 必须在阻塞式门禁中调用：至少 pre-commit（改真源/副本时）与 pr-merge（合并前），漂移时 fail-closed 中止，不允许漂移进 develop。
3. 保留 verify 的 fail-closed 语义（lock 缺失/不可读 exit 2），不得降级为 warning。
4. 补契约测试：改真源未重录时 pre-commit 阻止提交；pr-merge 遇漂移非零退出且不 merge；record 后副本与真源一致。

## 明确边界

- 不引入显式 waiver / scope-skipping（已否决）。
- 不照搬外部 fork-sync 工具链（本仓库无对应文件）。
- 与 raw-20261207T082750Z（fail-open 证据门禁）、raw-20261207T083400Z（跑测试前对齐上游）独立，不合并——两者都不覆盖"record 不写副本 + verify 不进门禁"这两点。

> **Freely 治理**：这是 raw issue `raw-20261207T094311Z`。实现前请用 `wt-create --raw-key 20261207T094311Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261207T135347Z
- source: system
- event: promote_finalized
- children: ["I-20261207T094311Z-A"]

拆解为以下任务:
1. [I-20261207T094311Z-A](will-be-updated)
