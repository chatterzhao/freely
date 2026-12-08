---
local_id: raw-20261208T155929Z
kind: raw
phase_state: absorbed
platform_ids:
  gitee:
    issue_id: IL037I
    url: https://gitee.com/zhaoquan/freely/issues/IL037I
    synced_at: ''
  github:
    issue_id: '5140'
    url: https://github.com/chatterzhao/freely/issues/5140
    synced_at: '2026-12-08T16:00:54Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/init-default-branch/raw-20261208T155929Z/issues/I-20261208T155929Z-A.md
last_synced_comment_at:
  github: '2026-12-08T16:03:33Z'
hash: ''
created_at: '2026-12-03T15:57:51+08:00'
updated_at: '2026-12-08T16:03:33Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
---

# fix: [其他新建项目] freely init 时 git 默认分支 master 被硬拒且无自动迁移

**问题场景（重点）**：在 **在已经创建 git 仓库的项目** 执行 `freely init`，该项目的主分支是 `master`时会阻塞（`git init` 在 git 2.33 上默认仍是 master）。

**复现**：
```
mkdir demo && cd demo && git init      # 默认 master
git remote add origin https://gitee.com/<you>/<repo>.git
freely init --project "$PWD" --intent "$PWD/docs/PROJECT_INTENT.md" --constitution "$PWD/docs/CONSTITUTION.md" --auto
```

**现象**：`[ERROR] 项目包含不符合 freely 规范的分支名: - master`，init 直接失败；报错只给较复杂的 worktree 迁移步骤，没有最简修复。

**期望**：识别常见默认分支 `master` 并阻塞，但是提醒用户执行 `git branch -m master main`，或看看 freely 是否能同时支持 main 或 master 两种命名；在报错里给一条命令的最简修复（如 freely的主仓库只支持 命名为 main，不支持 master，请判断影响，先在终端执行：`git branch -m master main`）。

**环境**：git 2.33（默认分支 master），linux/arm64。

### comment-platform-1
- source: platform
- event: mirrored

收养为 raw-20261208T155929Z，已进入 B1 生命周期：docs/B1-docs/raw-20261208T155929Z/issue.md


#### resolution-20261208T161500Z
- status: adopted
- reason: 平台收养镜像评论，仅记录 raw-key 铸造与 B1 归属；无待决内容。
- resolved_by: codebuddy
