---
schema_version: '1'
local_id: raw-20261209T023737Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T023737Z-A
platform_ids:
  github:
    issue_id: '5175'
    url: https://github.com/chatterzhao/freely/issues/5175
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/issues/I-20261209T023737Z-A.md
last_synced_comment_at:
  github: '2026-12-09T04:40:28Z'
hash: ''
created_at: '2026-12-09T02:37:38Z'
updated_at: '2026-12-09T05:04:02Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T023737Z-A
source_candidate: ''
completed_at: '2026-12-09T04:30:00Z'
closeout_note: ''
severity: P2
---

# fix: pr-create 按 raw key 检查已存在的 PR，阻塞并引导处置

<!-- workflow_kind: fix -->

## 现象（v3 — 与用户确认后的最终分析）

`freely pr-create-guarded` 在 push 分支时只按「完整分支名」分类（platform-adapter.py:2600 + pr_lifecycle.py:41）：
- 同名分支分叉 → `diverged` → fail_closed，但引导只是通用的「同步后重试」，没有「对方正在做」的语义；
- 不同名分支（freely 要求分支含 raw key，但 slug 由人/agent 自定，如 `-b1` vs `-schema-corpus-scale`）→ 远端视为「新分支」→ push 成功 → 同一 raw 出现两个 PR，彼此不可见。

本轮实测：`raw-20261104T080305Z`/`20261208T112238Z`/`20261208T145938Z` 均由他人用不同 slug 分支先实现合入，我在 pr-create 阶段才发现，且只能 `--force --discard-unmerged` 丢弃本地重复工位。

## 根因
1. push 前检查按「完整分支名」而非「raw key」——freely 强制分支含 raw key（`fix/raw-<key>-<slug>`），key 才是稳定身份，slug 是变量。
2. 没有「同一 raw 已存在 PR」的全局可见性检查（含 open/merged/closed）。
3. `diverged` 的引导没有「他人正在实现」的处置语义。

## 期望（两层检查，都在 pr-create 封装内）

### 检查 A：push 前按 raw key 查所有 PR（新增，核心）
从本地分支提取 `raw-<key>`（freely 强制命名，必有）。按 **key** 查双平台所有 PR（state=all：open/merged/closed），
匹配判据：PR 的 head ref **含该 key**（不是完整名相等）。
- 无匹配 PR → 正常继续（现有流程不变）。
- 有匹配 PR → **阻塞，打印引导**，不静默 push/建 PR。

### 检查 B：同名分支分叉（现有 classify 增强引导）
`diverged` 时若在检查 A 中已发现同 key 的他人 PR，输出同一套引导（而非通用「同步后重试」）。

### 「自己的 vs 别人的」判据：commit id（不是分支名）
对每个匹配 PR：
- 取 `head.sha`；用 `git merge-base --is-ancestor <pr_head_sha> <local_head>` 判断：
  - 是祖先（`equal`/`behind` 语义）→ **这个 PR 是我的**：分支同链，正常继续 append。
  - 不是祖先（分叉）→ **别人的 PR**。

### 引导内容（阻塞时打印）
```
检测到 raw-<key> 已存在 PR（平台/编号/状态/head.sha）：
- 若判定为「我的」：确认内容后继续 append 到该 PR（pr-create 正常流程）。
- 若判定为「别人的」：
  1) 对方实现完整无缺陷 → 丢弃本地重复工位：
     freely wt-close --raw-key <key> --force --discard-unmerged --reason "等价实现已由他人 PR#N 合入"
  2) 对方实现有缺陷/不完整 → 不覆盖对方；用 feedback 新建 raw 修复：
     freely feedback --kind fix --title "fix: ..." --body "引用原 raw-<key> 与具体缺陷"
     再丢弃本地旧工位：
     freely wt-close --raw-key <key> --force --discard-unmerged --reason "已由 feedback 新 raw 承接"
```

## 边界
- 只按 key 匹配（slug 是变量，不作为身份判据）。
- 判据用 commit 祖先关系，不用分支名相等。
- 不放宽任何门禁；不静默 force push；不自动关闭他人 PR。
- 平台读取失败按 debt/unknown，不伪造「无 PR」。
- 与 `wt-adopt-pr` duplicate 检测、`pr_lifecycle.classify_branch` 衔接，不重复实现。

## 验收
- GREEN：同 raw 不同 slug 的 PR 能被检查 A 发现并阻塞。
- GREEN：同名分叉 PR 走增强引导。
- GREEN：自己的 PR（commit 祖先）继续 append；别人的 PR 走两条处置分支。
- GREEN：平台读取失败 fail-closed 为 unknown/debt。

> **Freely 治理**：这是 raw issue `20261209T023737Z`。实现前请用 `wt-create --raw-key 20261209T023737Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261209T044025Z
- source: system
- event: promote_finalized
- children: ["I-20261209T023737Z-A"]

拆解为以下任务:
1. [I-20261209T023737Z-A](will-be-updated)
