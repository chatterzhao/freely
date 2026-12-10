---
schema_version: '1'
local_id: raw-20261210T080507Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T080507Z-A
platform_ids:
  github:
    issue_id: '5254'
    url: https://github.com/chatterzhao/freely/issues/5254
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:05:08Z'
updated_at: '2026-12-10T08:16:17Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T080507Z-A
source_candidate: ''
completed_at: '2026-12-10T08:20:00Z'
closeout_note: ''
severity: P2
---

# fix: develop 保护工位 pre-commit 调用未定义 helper，拒绝信息变成晦涩报错

## 背景

`docs/system/workspace/hooks/pre-commit.sh:450` 调用 `freely_wt_existing_dedicated_for_branch "$branch"`，但 `docs/system/workspace/scripts/worktree/worktree-common.sh` 中**没有定义**该函数（只有 `freely_wt_existing_for_branch`）。该调用在 b5ea3dcf3（bootstrap merge governance infrastructure）引入，疑似改名遗漏。

## 设计链路核对（结论：设计正确，实现有 bug）

- `docs/CONSTITUTION.md` §2/§5、`docs/LAWS.md` 第 2/3 条：`main`/`develop` 是受保护工位，禁止 add/commit，只接受 merge。
- 允许在 develop 上产生的**唯一**提交是 `pr-merge-guarded` 的受控 merge completion：`MERGE_HEAD` + `FREELY_GUARDED_MERGE_COMPLETION=1` + `freely-guarded-merge-state` + commit message 的 `Freely-Merge-Path` / `Freely-Bypass-Mode` / `Freely-Source-Branch` trailer。pre-commit.sh:336-343 与 commit-msg.sh:137-165 已实现该早退/handshake。
- `develop` 本地领先 tracked remote 的短暂 followthrough 由 LAWS 4d/4g 允许，合规操作是 `freely develop-push attempt` / `defer` / `clear`，不得 force push。
- `docs/system/workspace/hooks/post-checkout.sh:61` 用的是**正确**的 `freely_wt_existing_for_branch`，并显式排除 primary worktree（"如果 branch 当前挂在 primary worktree，视为尚无 dedicated worktree"）。

## 实际症状

在 develop 上做非受控提交（手工 merge、或任何直接 commit）时，pre-commit 在 line 450 触发 `command not found`，`set -e` 让 hook 以晦涩 shell 错误退出，而不是输出设计中指向 `CONSTITUTION.md` §2 的清晰拒绝信息。受控 merge 因早退路径存在仍可完成，所以门禁强度没有降级，但诊断质量与可维护性差的 bug 真实存在。

## 期望

1. 修正 helper 名称（或补一个与 post-checkout 语义一致的 `freely_wt_existing_dedicated_for_branch`：复用 `freely_wt_existing_for_branch` 并排除 primary worktree）。
2. 保证 develop 上手提交得到"受保护分支，请走 wt-create → PR → pr-merge-guarded"的清晰提示；guarded merge handshake 路径不受影响。
3. 补测试：baseline 断言 hand commit 被清晰拒绝且含宪法引用；guarded completion 通过；helper 在 worktree-common 中有定义。

## 边界

不放宽任何门禁；不修改 `.githooks/` 包装层削弱检查；不改 protected branch 语义。

> **Freely 治理**：这是 raw issue `raw-20261210T080507Z`。实现前请用 `wt-create --raw-key 20261210T080507Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
