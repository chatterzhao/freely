---
schema_version: '1'
local_id: raw-20261210T142020Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T142020Z-A
platform_ids:
  github:
    issue_id: '5367'
    url: https://github.com/chatterzhao/freely/issues/5367
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/runtime/command-dispatch/raw-20261210T142020Z/issues/I-20261210T142020Z-A.md
last_synced_comment_at:
  github: '2026-12-11T08:34:54Z'
hash: ''
created_at: '2026-12-10T14:20:20Z'
updated_at: '2026-12-11T09:01:31Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T142020Z-A
source_candidate: ''
completed_at: '2026-12-11T08:46:00Z'
closeout_note: ''
severity: P1
---

# fix: milestone-close 的 bin 脚本以 100644 入库导致命令不可执行

## 现象

合入 develop 后，在全新 checkout 的仓库里执行 `freely milestone-close <issue-id>` 报 `Permission denied`：`bin/milestone-close` 在 git 索引中的模式是 `100644`（非可执行）。需在 worktree 内手工 `chmod +x` 才能运行，但该 chmod 未被提交。

## 根因

本环境 git 配置 `core.fileMode=false`，工作树 chmod 不会反映到索引；提交时未显式 `git update-index --chmod=+x bin/milestone-close`，导致新增 bin 脚本以 100644 入库。`bin/freely` 用 `exec "$ROOT_DIR/bin/milestone-close"` 直接调用，依赖可执行位。

## 影响

新安装的 freely 中 `freely milestone-close` 命令不可用；该命令是 milestone 收口能力入口，影响自举治理闭环。

## 修复方案

1. 将 bin/milestone-close 索引模式改为 100755（`git update-index --chmod=+x`）并提交。
2. 更稳妥：`bin/freely` 分发改为 `exec bash "$ROOT_DIR/bin/milestone-close" "$@"`，不依赖可执行位；并对所有新增 bin 脚本做模式检查（pre-commit 或 check-bin-projection）。

## 证据

`git ls-tree HEAD bin/milestone-close` 输出 `100644 blob ... bin/milestone-close`；直接执行报 Permission denied。

## 当前阻塞

本机 gitee/github develop 分叉（gitee 15cd6ece3，github 35d4a5436），`freely wt-create` 拒绝新建 lane，需先按 raw-20261210T135411Z 恢复平台一致性。

> **Freely 治理**：这是 raw issue `raw-20261210T142020Z`。实现前请用 `wt-create --raw-key 20261210T142020Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261211T083445Z
- source: system
- event: promote_finalized
- children: ["I-20261210T142020Z-A"]

拆解为以下任务:
1. [I-20261210T142020Z-A](will-be-updated)
