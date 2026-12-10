---
schema_version: '1'
local_id: raw-20261210T083332Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T083332Z-A
platform_ids:
  github:
    issue_id: '5290'
    url: https://github.com/chatterzhao/freely/issues/5290
    synced_at: ''
  gitee:
    issue_id: IL1WNC
    url: https://gitee.com/zhaoquan/freely/issues/IL1WNC
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/issues/I-20261210T083332Z-A.md
last_synced_comment_at:
  github: '2026-12-10T13:47:36Z'
  gitee: '2026-12-10T13:47:36Z'
hash: ''
created_at: '2026-12-10T08:33:33Z'
updated_at: '2026-12-10T14:01:50Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T083332Z-A
source_candidate: ''
completed_at: '2026-12-10T13:47:00Z'
closeout_note: ''
severity: P2
---

# fix: init 仍有破坏性副作用：--force 覆盖 .gitignore、每次重置 .freely/ai-auth、无条件覆盖 core.hook

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**valid-bug，但需剔除已被修复的自举部分。**

## 已修复（初版混入了已解决问题）

`docs/B1-docs/raw-20261208T155032Z`（GH #5135 / **Gitee IL0376**）→ `docs/B2-docs/runtime/selfhost-init/raw-20261208T155032Z/prd.md`：「自举 init 不删除 .githooks，拷贝失败不破坏现状；`source==target` 短路；临时目录 `cp` + `mv` 原子替换」，`phase_state: completed`。初版提到的「`sync_repo_hook_assets_from_source` 在源不存在时静默 return 0 → 项目拿到空 `.githooks`」属于这一族，需先复核是否仍存在，不应再作为新发现。

## 仍然成立的破坏性行为

1. **`.gitignore` 整体重写**（`freely:21648-21693`）：缺失**或传 `--force`** 时整体重写为 freely 专用模板，覆盖项目已有 `.gitignore`，**不做备份**。
2. **`.freely/ai-auth/` 每次 `rm -rf`**（`freely:21638-21641`）：先删再从模板复制，用户在该目录下的本地改动会被清空。
3. **`core.hooksPath` 无条件覆盖**：`ensure_repo_hooks_enabled_or_fail`（`freely:1234`）无条件 `git config core.hooksPath .githooks`，覆盖项目已有设置，无备份无告警；目标不是 git 仓库时直接 `exit 1`（init 无法引导非 git 目录）。
4. **`chmod +x` 全部文件**：`sync_repo_hook_assets_from_source`（`freely:6190`）对 `.githooks/` 下**每个文件**执行 `chmod +x`，包括 `.gitignore` 等非 hook 文件。

## 修复方向

- `.gitignore` 改为**追加缺失项**、保留原文件并备份。
- `.freely/ai-auth` 只在不存在时初始化。
- `core.hooksPath` 覆盖前先检查并告警；非 git 目录给出可执行指引而不是 `exit 1`。

## 建议 severity

维持 P2。

> **Freely 治理**：这是 raw issue `raw-20261210T083332Z`。实现前请用 `wt-create --raw-key 20261210T083332Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261210T134736Z
- source: system
- event: promote_finalized
- children: ["I-20261210T083332Z-A"]

拆解为以下任务:
1. [I-20261210T083332Z-A](will-be-updated)
