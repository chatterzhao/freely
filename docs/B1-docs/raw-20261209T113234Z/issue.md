---
schema_version: '1'
local_id: raw-20261209T113234Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T113234Z-A
platform_ids:
  github:
    issue_id: '5221'
    url: https://github.com/chatterzhao/freely/issues/5221
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T11:32:34Z'
updated_at: '2026-12-09T11:49:19Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T113234Z-A
source_candidate: ''
completed_at: '2026-12-09T11:45:00Z'
closeout_note: ''
severity: P1
---

# fix: update-ref 移动 checkout 的 develop 造成假脏

## 现象

raw-20261209T060938Z 的 pr-merge-guarded 被主管工位 develop 的「假脏 staged 变更」拦住。取证：
- HEAD = `f2643d5d4`（含 raw-20261209T084530Z 的 merge）
- `git write-tree`（index）= `9977fd47` == `ee79a679b^{tree}`（该 merge 的父提交树）

即「ref 前进到 f2643d5d4、index 卡在父提交树」——这是 `git update-ref refs/heads/develop` 移动了主管工位 checkout 着的 develop ref 后，ref 动了、index/worktree 没动的经典假脏（与 raw-20261208T095516Z / IL1DX3 同类）。

## 根因：IL1DX3 修复只封了一半

IL1DX3（raw-20261208T095516Z，已 closed）只改了 pr-merge-guarded；同类 `update-ref refs/heads/develop` 仍散在多处，且 guard 判据用错「当前工位在不在该分支」而非「该 ref 有没有在主管工位被 checkout」：

1. `pr-create-guarded:173`（本次触发）：`if [[ "$_current_branch" == "$base" ]]` 查的是当前 fix/feature 工位的分支，永远 != develop → 走 else `git update-ref "refs/heads/$base"` → 移动主管工位 checkout 的 develop → 假脏。
2. `wt-close:1759`（潜伏）：`if git diff --quiet HEAD` 只查「当前工位干净」，随后 `git update-ref refs/heads/develop "$authoritative_sha"` → 在主管工位把 checked-out develop 打脏；仅当 local develop != authoritative 时触发。
3. `pr-merge-guarded:829`（边缘）：对 `$target=develop` 安全（主管工位跑、`_current_branch==develop` 命中 ff-only）；但 `$target=main` 且 main 在别工位 checkout 时仍走 update-ref。

正确判据参考 `wt-create:1080`：用 `_checked_out="$(git -C "$ROOT_DIR" rev-parse --abbrev-ref HEAD)"`（查主管工位 HEAD），命中 develop 才 `git -C "$ROOT_DIR" merge --ff-only`，否则才 update-ref。

## 期望

1. 统一「是否 checkout」判据为该 ref 是否在主管工位（或任意工位）被 checkout（`git worktree list` / 主工位 HEAD）；checkout 的 develop 一律走 `git merge --ff-only`（仅干净时），fix/feature 工位不做 develop 的 ref 推进。
2. 收口 `pr-create-guarded` Step 1b 与 `wt-close` Phase 7；`pr-merge-guarded` 对非 develop target 补同款保护。
3. 更新把 buggy update-ref 固化的既有测试：`test-develop-ff-before-merge.py`（:19/:22 `assertIn('update-ref "refs/heads/$base"')`）。
4. 补契约测试：断言任何命令都不得对「主管工位 checkout 的 develop」用 update-ref。

## 边界

- 只改 ref 同步方式，不改 merge 语义与 gate 判据。
- `refs/remotes/*` 跟踪引用（runtime/freely:9241）不在范围（永不被 checkout）。

## 验收

- 主管工位 develop 不再出现「ref 前进 / index 停在旧树」的假脏 staged。
- fix/feature 工位跑 pr-create 后，主管工位 `git status` 干净。
- 既有 + 新增契约测试全绿。

> **Freely 治理**：这是 raw issue `raw-20261209T113234Z`。实现前请用 `wt-create --raw-key 20261209T113234Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
