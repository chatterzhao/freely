---
schema_version: '1'
local_id: raw-20261208T145938Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T145938Z-A
platform_ids:
  gitee:
    issue_id: IL1FMX
    url: https://gitee.com/zhaoquan/freely/issues/IL1FMX
    synced_at: ''
  github:
    issue_id: '5109'
    url: https://github.com/chatterzhao/freely/issues/5109
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/worktree/develop-ref-sync/raw-20261208T145938Z/issues/I-20261208T145938Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T14:59:39Z'
updated_at: '2026-12-08T23:14:14+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261208T145938Z-A
source_candidate: docs/B1-docs/raw-20261208T145938Z/candidates.md#C-20261208T145938Z-A
completed_at: '2026-12-08T15:30:00Z'
closeout_note: ''
severity: P2
---

# fix: develop 反复 merge 同一 raw 产生重复 merge commit 与残留冲突标记

<!-- workflow_kind: fix -->

## 现象
develop 反复出现"脏东西"：同一 raw issue 产生大量 merge commit，且 docs/milestones.md 等文件残留冲突标记，需要事后 cleanup commit。

## 证据（2026-12-08 实测）
- `git log` 显示 raw-20261208T105122Z 一个 issue 产生 **19 次** merge commit，模式为：
  - `Merge origin/develop into fix-branch` → `Merge fix-branch into test-pre-merge` → `Merge origin/develop into test-pre-merge` → 循环
- 两个事后 cleanup commit：
  - `e90bfbaaa fix(raw-20261208T105122Z): remove residual merge markers`（platform-adapter.py 1 行残留标记）
  - `7295219ad docs(merge): remove residual conflict markers in milestones`（milestones.md 6 行残留标记）
- 其他 raw 同样重复：20260509T090210Z 17 次、20260616T030213Z 12 次等。

## 根因
1. develop 频繁被其他会话并发 merge，导致每个 fix 工位不断落后；
2. 每次 `pr-create`/`pr-merge` 前的同步都是 `git merge origin/develop`，产生 merge commit；
3. `docs/milestones.md` 每次 merge 都冲突，解决方式常是机械删除所有冲突标记并保留两边 → 重复条目 + 残留标记；
4. 没有机制阻止"同一 fix 分支被反复 merge 回 develop"或检测残留冲突标记。

## 期望
1. 定位产生重复 merge 的具体命令/实现（pr-create Step 3 的 `git pull --no-rebase`、test-pre-merge 同步、并发 merge 联锁）并修复；
2. 在 develop 受保护分支的 pre-commit/reference-transaction hook 增加"残留冲突标记"检测，fail-closed；
3. 对同一 raw 分支二次 merge develop 做保护（幂等或拒绝重复 merge）；
4. 补回归测试。

## 边界
- 不删除已有历史 merge commit；
- 不放宽 develop 保护；
- 与已有 merge guard / develop dirty guard 协同，不重复实现。

> **Freely 治理**：这是 raw issue `raw-20261208T145938Z`。实现前请用 `wt-create --raw-key 20261208T145938Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-platform-1
- source: platform
- event: mirrored

#### resolution-20261208T152900Z
- status: adopted
- reason: 补充根因分析（update-ref 只改 ref 不改工作区、hook 无冲突标记检测）被采纳；已落实到 pr-create Step 1b 的 checked-out ff-only 同步、conflict-marker guard 与 pr-merge 幂等保护。
- resolved_by: codebuddy-agent

## 补充根因分析（2026-12-08 深挖）

### 直接原因：`git update-ref refs/heads/develop` 只改 ref 不改工作区
`docs/system/workspace/scripts/worktree/pr-create-guarded:152`（Step 1b）：
```
git update-ref "refs/heads/$base" "$_origin_head"
```
该命令在 **fix 工位**内执行，但改的是**共享的 develop ref**。主仓（develop checkout 所在工作区）的文件不随之更新 → `git status` 出现大量 D/M（"很旧的东西冒出来"：AGENTS.md 旧写法、lib-frontmatter 缺 Windows 修复等，都是 ref 指向的新 commit 与工作区旧树不一致的表现）。

### 为什么门禁拦不住
1. `git update-ref` **不触发 pre-commit / commit-msg hook**；
2. reference-transaction hook 只拦受保护分支的**非 fast-forward**更新，这里是合法的 ff，放行；
3. 没有任何 gate 检查"ref 变了但工作区没同步"。

### 并发放大（其他设备也脏的原因）
每个 fix 工位跑 pr-create 都会 update-ref develop；多个设备/会话并发执行 → 主仓工作区反复与 ref 脱节 → 反复脏。reflog 中大量 `reset: moving to origin/develop` + 手工 merge 就是症状。

### 修复建议
1. pr-create Step 1b 不要用 `git update-ref` 改 develop ref；改为只读使用 `origin/develop` 作为 gate 基准（`--range origin/develop..HEAD`），或在主仓用 `git merge --ff-only` 同步（会更新工作区）；
2. develop 主仓加 pre-commit/reference-transaction 检查：`git diff --quiet develop` 才允许 pr-merge；
3. 补测试：模拟 fix 工位 pr-create 后，断言 develop 主工作区仍 clean。

