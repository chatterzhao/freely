---
schema_version: '1'
local_id: raw-20261208T095516Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T095516Z-A
platform_ids:
  gitee:
    issue_id: IL1DX3
    url: https://gitee.com/zhaoquan/freely/issues/IL1DX3
    synced_at: ''
  github:
    issue_id: '5027'
    url: https://github.com/chatterzhao/freely/issues/5027
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/worktree-lifecycle/merge-guard-issue-sync-scope/raw-20261208T095516Z/issues/I-20261208T095516Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T09:55:16Z'
updated_at: '2026-12-08T19:32:04+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261208T095516Z-A
source_candidate: ''
completed_at: '2026-12-08T11:35:00Z'
closeout_note: ''
severity: P1
---

# fix: pr-merge 的 update-ref 违反受保护 ref 同步既有模式，造成假脏死循环

## 现象（吃狗粮实测 + 受控实验）

在 raw-20261208T050226Z lane 我为 pr-merge-guarded 加了「fetch 后 fast-forward 本地 develop」逻辑，用 `git update-ref refs/heads/$target "$_origin_head"`。随后多个 lane 出现反复死循环：主仓 develop 反复出现未解释的 staged/dirty 文件 → gate 拦 dirty → 反复 stash → 反复失败。受控实验（临时 git 仓库，checkout develop 后 update-ref develop 到新 commit）复现：工作目录出现假的 `D g`（HEAD 移动但 index/worktree 未更新）。

## 根因（查全原逻辑设计后的结论）

本地 develop ref 同步在本项目**既有正确模式**（grep update-ref 全代码库）：
- wt-create:1066、wt-close:1745、runtime/freely:9178 都会 update-ref refs/heads/develop，但它们：① 在 fix/feature 工位运行（cwd=worktree），develop **不是**该工位的 checkout 分支；② wt-close 先 `git diff --quiet HEAD` 确认干净才做。
- pr-merge-guarded 文件头明确：**must run from the main repo (develop)**，`check_branch_context "$target"` 要求当前分支 = develop。所以我在 pr-merge 里的 update-ref 移的正是 **checked-out 的 develop** → HEAD 动、worktree/index 不动 → 假脏。

我违反了既有设计：把「工位里更新非 checkout 的 develop」模式错误套用到「主仓 checkout develop」场景。

## 证据

- 受控实验：checkout develop → update-ref develop 到新 commit → `git status` 出现 `D g`（假删除）。
- 死循环日志：多个 merge-proj*.log 反复出现 dirty/stash/evidence stale。
- 既有模式对比：wt-close:1738-1746（干净检查 + 非 checkout 分支）；pr-merge-guarded:6-14 + :755（checkout develop）。

## 期望

1. 研究并恢复 pr-merge 的正确 develop 同步方式：要么移除该 update-ref（git merge 本身用 merge-base，本地落后不影响正确性），要么改用 `git merge --ff-only` 且仅在干净时执行。
2. 保留 raw-20261208T050226Z 的原始诉求（gate 基线用最新 origin），但用不破坏 worktree 的方式实现。
3. 补契约测试：断言 pr-merge 不对 checked-out target 用 update-ref；ff 前检查工作目录干净。
4. 全量回归：用 freely 开发一个小 issue 走完整流程，确认无假脏/死循环。

## 研究边界（不实现）

本 issue 只记录发现与研究结论。修复需另开工位，先查全所有 design 关键词（update-ref / ff-only / 受保护 ref / check_branch_context / CONS §5 / LAWS §313-323）再动手，不能想窄。

> **Freely 治理**：这是 raw issue `raw-20261208T095516Z`。实现前请用 `wt-create --raw-key 20261208T095516Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
