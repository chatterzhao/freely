---
schema_version: '1'
local_id: raw-20261128T125145Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261128T125145Z-A
platform_ids:
  github:
    issue_id: '4762'
    url: https://github.com/chatterzhao/freely/issues/4762
    synced_at: ''
  gitee:
    issue_id: IKYP04
    url: https://gitee.com/zhaoquan/freely/issues/IKYP04
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261128T125145Z/issues/I-20261128T125145Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-28T12:51:45Z'
updated_at: '2026-11-28T13:42:16Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261128T125145Z-A
source_candidate: docs/B1-docs/raw-20261128T125145Z/candidates.md
completed_at: '2026-11-28T13:24:00Z'
closeout_note: ''
severity: P1
---

# fix: pr-create 只认 absorbed，dropped 判定文档 PR 无合法通道

workflow_kind: fix

## fix: pr-create 只认 absorbed，dropped 判定文档 PR 无合法通道

| Field | Value |
|-------|-------|
| local_id | `raw-20261128T125145Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-28T12:51:45Z |
| updated | 2026-11-28T12:51:45Z |

---

> **Freely 治理**：这是 raw issue `raw-20261128T125145Z`。实现前请用 `wt-create --raw-key 20261128T125145Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

`freely pr-create-guarded` 的 Step 0b（`docs/system/workspace/scripts/worktree/pr-create-guarded` 第 55-103 行）要求当前分支 raw key 对应的 `docs/B1-docs/<raw>/issue.md` 的 `phase_state` 必须是 `absorbed`，否则硬失败并提示改状态。

但「判定类」工位（把一批 raw 判为 dropped 并把证据文档合并进 develop）的 raw 本身就是 `dropped`，永远不可能变成 `absorbed`。结果：`fix/raw-20260717T121710Z-cluster-drop-verdict` 工位里 14 个文档改动（469 行，7 条 raw 的 dropped 判定证据）无法通过任何封装命令提交，只能作为永久 debt 挂在本地工位。

## 为什么这是 bug 而不是设计

`governance-merge-gate`（第 1065-1084 行）已经明确允许 `phase_state: dropped` 的 raw 在「只改 `docs/B1-docs/`、`docs/B2-docs/`、`docs/milestones.md`、`AGENTS.md`、`docs/system/workspace/agents/`」时通过合并校验——这正是判定文档的合法形态。也就是说下游门禁已经认可这类 PR，上游 `pr-create-guarded` 却不给入口，两层判据自相矛盾。

判断原本的意图是「dropped 不能夹带代码」，而不是「dropped 不能有任何 PR」。

## 期望

1. Step 0b 增加一条窄判据：当 `phase_state=dropped` 且当前分支相对 base 的变更**全部**落在治理文档路径（与 governance-merge-gate 的白名单一致）时，放行，并打印 `phase_state=dropped (docs-only closeout) ✓`。
2. 反例必须 fail-closed：`dropped` + 任何代码路径（`docs/system/workspace/scripts/`、`bin/`、`src/` 等）仍拒绝，并保留原有提示。
3. `absorbed` 分支行为完全不变（吸收态仍需 replica 对账）；`proposed` 仍拒绝。
4. AT 覆盖四种矩阵：dropped+纯文档 → 放行；dropped+含代码 → 拒绝；absorbed+文档 → 放行；proposed → 拒绝。
5. 单元测试锁住判据函数，避免以后再把白名单写死在两个地方（复用同一份路径集合）。

## 边界

- 不放宽 `governance-merge-gate` 的 dropped 校验，也不得用 `FREELY_SKIP_IBM_GATE` 绕过；
- 不引入新的平台写通道；PR 仍走 `pr-create-guarded` → `pr-review-guarded` → `pr-merge-guarded`；
- 本 issue 自身完成后，用它解封 `fix/raw-20260717T121710Z-cluster-drop-verdict` 工位的文档合并（同一 PR 或紧随其后）。
