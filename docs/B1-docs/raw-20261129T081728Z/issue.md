---
schema_version: '1'
local_id: raw-20261129T081728Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IKYR0J
    url: https://gitee.com/zhaoquan/freely/issues/IKYR0J
    synced_at: ''
  github:
    issue_id: '4771'
    url: https://github.com/chatterzhao/freely/issues/4771
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-29T08:17:29Z'
updated_at: '2026-12-08T05:18:19Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-08T05:14:55Z'
closeout_note: 重复项：诉求（manual review 不应消耗 ACP 轮次预算）已由 raw-20261129T083825Z 实现并合并（absorbed_into=I-20261129T083825Z-A，commit
  081bbf6f6；pr-review-guarded:518-529 已将 increment/上限限定在 ACP 路径，manual 不计数不设上限，test-manual-review-round-budget.py
  覆盖 at-001/at-002 并通过）。本 raw 前提被推翻，dropped。
severity: P1
---

# fix: manual review 不应消耗 ACP 轮次预算

## fix: manual review 不应消耗 ACP 轮次预算

| Field | Value |
|-------|-------|
| local_id | `raw-20261129T081728Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-29T08:17:29Z |
| updated | 2026-11-29T08:17:29Z |

---

> **Freely 治理**：这是 raw issue `raw-20261129T081728Z`。实现前请用 `wt-create --raw-key 20261129T081728Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

owner lane（无 delegated worker 会话）下 `freely pr-review-guarded` 恒回退到人工审查（`Reviewer verdict: manual_required`），但**每次调用都会消耗一次 ACP 轮次预算**。同一工位连续调用 4 次后，即使 review 文档已写好 `- verdict: pass`，命令也会在第 4 次直接硬阻断并升级给 Manager：

```
Review round: 4 / 3
⚠️ TDD Review 超过 3 轮仍未通过
```

阻断点没有任何封装命令可解（无 `--reset-rounds`、无 adjudication 入口），实际效果是：**人工审查路径越认真复核，越早被自己的轮次计数锁死**。

## 根因

`docs/system/workspace/scripts/worktree/pr-review-guarded`：

1. `_review_round` 在 Step 3 之前无条件 `+1`（`:512-518`），与本次是 ACP 还是 manual 无关。
2. manual 分支把 verdict 设为 `manual_required`（`:642-647`），永远不进入 `pass` 分支，因此 `:670` 的 `ROUND=` 只增不减。
3. `:525` 的 `_review_round -gt MAX_ROUNDS` 判定发生在 manual 分支之前，所以 manual 调用也会撞上限。
4. 轮次状态存在 `.freely/run/review-session.env`（未跟踪的本地会话状态），不是合入证据；但阻断是真阻断。

## 影响

- 本环境所有 PR 的 review 都是 manual（ACP 不可用），任何一个工位只要复核超过 3 次（正常迭代很常见）就会卡死。
- `dropped` closeout 必然走 manual（无实现可审），因此**每个 dropped 工位的收口都会在 pr-review 处复现一次**，与「dropped 能正常走完生命周期」直接冲突。
- 绕过方式只能是手删本地会话状态文件，属无人监管的灰色操作。

## 修复方向

1. 轮次预算只对 ACP 路径生效：`_review_round` 的 `+1` 与 `:525` 的上限判定都放进 `_acp_available == 1` 分支内；manual 不计数、不设上限。
2. 若仍要为 manual 保留某种防抖，应改为「同一 review 文档未修改前重复调用不计数」，而不是消耗 ACP 轮次。
3. 补单测：ACP 不可用时连续调用 N（N>3）次，均返回 `manual_required` 且不产生「超过 3 轮」阻断。
4. 保持 `--verdict` 在 manual 模式下的拒绝行为不变（`:409-414`，这是正确的严格性）。

## 发现场景

2026-11-29 收口 `raw-20261129T064402Z`（dropped docs-only lane，PR #4770）与 `raw-20260717T121710Z`（首个真实 dropped closeout，PR #4765）时连续踩到；两次都是人工评审已通过、仅因重复调用而被轮次上限阻断。
