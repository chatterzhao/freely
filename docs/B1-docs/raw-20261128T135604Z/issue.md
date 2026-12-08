---
schema_version: '1'
local_id: raw-20261128T135604Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IKYP3Q
    url: https://gitee.com/zhaoquan/freely/issues/IKYP3Q
    synced_at: ''
  github:
    issue_id: '4766'
    url: https://github.com/chatterzhao/freely/issues/4766
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-28T13:56:04Z'
updated_at: '2026-12-08T21:11:39+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-08T13:15:00Z'
closeout_note: '诉求已由 raw-20261129T064402Z (feature/raw-20261129T064402Z-dropped-docs-only-lane, commit 198416156, merged 5319ca614) 实现并合入 develop：worktree-common.sh:freely_wt_raw_closeout_lane + raw-reconciliation-gate.py --dropped-docs-only 已提供 dropped+docs-only 放行判据，pr-merge-guarded 四命令统一继承。本 raw 的 5 条期望已全部覆盖，不重复实现。'
severity: P1
---

# fix: pr-merge dry-run 仍用副本对账阻断 dropped 文档 PR

## fix: pr-merge dry-run 仍用副本对账阻断 dropped 文档 PR

| Field | Value |
|-------|-------|
| local_id | `raw-20261128T135604Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-28T13:56:04Z |
| updated | 2026-11-28T13:56:04Z |

---

> **Freely 治理**：这是 raw issue `raw-20261128T135604Z`。实现前请用 `wt-create --raw-key 20261128T135604Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

`pr-create-guarded` 已按 #4762 放开「dropped + 纯治理文档」的分支（实测输出 `Step 0b/4: phase_state=dropped (docs-only closeout) ✓`，并成功在双平台建 PR：GitHub #4765 / Gitee #167）。

但同一命令的 Step 4/4 dry-run merge gate 又被副本对账挡住：

```
[raw-reconciliation] local: content_diverged — local canonical content differs from platforms
[raw-reconciliation] local: missing_local_title — .../docs/B1-docs/raw-20260717T121710Z/issue.md: no H1 outside fenced code blocks; re-materialize with raw-issue-pull
[MERGE-GUARD] raw replicas are inconsistent; resolve explicitly, then retry.
dry-run 门禁未通过。
```

## 根因

判定类 raw 在平台侧早已 CLOSED，body 冻结在创建时刻；而 develop 侧的判定留痕（`issue.md` 的 phase/completed_at、`brainstorms.md`）本身就是「事后补写」的。`pr-merge-guarded` 的只读副本对账要求 local canonical body 与平台副本逐字一致，于是这类 PR 永远无法通过 dry-run——这与 #4762 修掉的 Step 0b 是同一个矛盾，只是发生在合并路径上。

`raw-issue-pull` 不是解：它会把本地判定文档覆盖回平台旧 body，判定证据再次丢失。

## 期望

1. `pr-merge-guarded` 的副本对账沿用 #4762 的判据：当被触碰 raw 的 `phase_state=dropped` 且本次 diff 只落在治理文档白名单内时，跳过（或降级为 WARNING）副本对账，输出 `raw replicas: skipped (dropped docs-only closeout)`。
2. `dropped + 代码路径` 仍 fail-closed；`absorbed` 路径完全不变。
3. 判据复用 `docs/system/workspace/scripts/worktree/phase_gate.py`，不得在 pr-merge 里复制第二份白名单。
4. AT：dropped+docs → dry-run 放行；dropped+code → 仍拦；absorbed+diverged → 仍拦（回归）。
5. 附带缺陷：`docs/B1-docs/raw-20260717T121710Z/issue.md` 在判定过程中丢失了 H1（`missing_local_title`）。修复应保证判定文档的 H1 结构完整（或在合并前用 `raw-issue-pull` 恢复骨架后重放判定段）。

## 边界

- 不放宽 `absorbed` 的副本对账；不引入 `FREELY_SKIP_IBM_GATE` 式的绕过；
- 不删除平台副本、不关闭已关闭的 raw；
- 本 issue 完成后，用它解封 #4765 / Gitee #167。
