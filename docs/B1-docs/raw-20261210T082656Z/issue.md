---
schema_version: '1'
local_id: raw-20261210T082656Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082656Z-A
platform_ids:
  gitee:
    issue_id: IL1WJE
    url: https://gitee.com/zhaoquan/freely/issues/IL1WJE
    synced_at: ''
  github:
    issue_id: '5265'
    url: https://github.com/chatterzhao/freely/issues/5265
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:26:57Z'
updated_at: '2026-12-12T02:24:57+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T082656Z-A
source_candidate: docs/B1-docs/raw-20261210T082656Z/candidates.md#C-20261210T082656Z-A
completed_at: '2026-12-11T18:26:00Z'
closeout_note: '已物化为 I-20261210T082656Z-A 并完成提示修复'
severity: P1
---

# fix: 分支门禁的 master 特判只覆盖本地分支，远端独有 master 仍阻断 init 且提示必然失败

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**部分 already-fixed；剩余缺口是新的。**

`raw-20261208T155929Z`（GH #5140 / Gitee IL037I）→ `I-20261208T155929Z-A`（GH #5144 / IL1FUO），`phase_state: completed`、`platform_state: closed`，PRD：「分支校验错误块增加 master 特判提示」。该修复**已落地**：`freely:1272-1277` 现在会输出一行 `git -C "$repo_root" branch -m master main`。

其 `implementation-decision-note.md` 记的 `residual_risk` 是「仅覆盖 master，其它非法名仍走通用提示」，并明确「不放宽校验」—— 也就是说**拒绝 `master` 是刻意决定**，不是疏漏。

## 仍然成立的缺口（本次新证据）

`validate_project_branch_names`（`freely:1249`）在 `freely:1256` 用 `sed 's|remotes/[^/]*/||'` 把**所有**远端分支名折叠成本地名后再过白名单，不区分本地/远端，也不区分哪个远端是主平台。

Gitee 是 freely 的一等平台，而 Gitee 新建仓库的默认分支就是 `master`。因此任何用 Gitee 默认设置创建的仓库都无法 init：

```
[ERROR] 项目包含不符合 freely 规范的分支名:
[ERROR]   - master
[ERROR] 最简修复（在终端执行）:
[ERROR]   git -C <p> branch -m master main        # <-- 必然失败
```

本例中 `master` 只存在于 `remotes/gitee/master`，本地没有该分支（`git rev-parse --verify master` → `fatal: Needed a single revision`），所以这条提示**必然失败**。备用建议更荒谬：把平台默认分支重命名成 `fix/raw-<ts>-master` 并为它建两个 worktree。

门禁无豁免：`--force` 不影响它。

## 修复方向（不触碰「不放宽校验」的既有决定）

1. 提示生成前先 `git show-ref --verify --quiet refs/heads/<name>`，分支不在本地就不要给出 `git branch -m`。
2. 区分「本仓库自有分支」与「远端默认分支」：远端 `master` 不应阻断 init，或提供显式接管开关（如 `--allow-legacy-remote-branches`）。

## 建议 severity

维持 P1。本 issue 应作为 `I-20261208T155929Z-A` 的 follow-up，而非独立方向。

> **Freely 治理**：这是 raw issue `raw-20261210T082656Z`。实现前请用 `wt-create --raw-key 20261210T082656Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
