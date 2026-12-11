---
schema_version: '1'
local_id: raw-20261210T132952Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T132952Z-A
platform_ids:
  gitee:
    issue_id: IL1Z8D
    url: https://gitee.com/zhaoquan/freely/issues/IL1Z8D
    synced_at: ''
  github:
    issue_id: '5341'
    url: https://github.com/chatterzhao/freely/issues/5341
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/command-wrapper/commands-entry/raw-20261210T132952Z/issues/I-20261210T132952Z-A.md
last_synced_comment_at:
  github: '2026-12-10T13:38:57Z'
  gitee: '2026-12-10T13:38:57Z'
hash: ''
created_at: '2026-12-10T13:29:52Z'
updated_at: '2026-12-11T18:44:54+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T132952Z-A
source_candidate: ''
completed_at: '2026-12-10T13:37:00Z'
closeout_note: ''
severity: P2
---

# fix: freely commands 因 bin/commands 缺少执行位而失败

## 现象
在项目根目录执行 `freely commands` 返回 `bin/freely: line 86: .../bin/commands: Permission denied`，退出码 126。

## 根因
`bin/freely` 通过 `exec "$ROOT_DIR/bin/commands" "$@"` 调用命令清单 CLI，但 `bin/commands` 在 git 中的文件模式是 100644（不可执行），仓库中也没有任何 chmod 或安装步骤会补上执行位。干净 clone 后该命令必然失败。

## 影响
`freely commands` 是命令清单与覆盖率的唯一入口，CI 与 agent 流程都可能依赖它；当前实现等于该命令完全不可用。

## 期望
修正文件模式为 100755，或让调用方通过 `bash` 显式执行该脚本，使干净 clone 下 `freely commands` 可正常运行。

> **Freely 治理**：这是 raw issue `raw-20261210T132952Z`。实现前请用 `wt-create --raw-key 20261210T132952Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-platform-1
- source: platform
- event: mirrored

拆解为以下任务:
1. [I-20261210T132952Z-A](will-be-updated)


#### resolution-20261211T105000Z
- status: adopted
- reason: 该评论为自动拆解为 I-20261210T132952Z-A 的镜像记录，已采纳并按 B1/B2→dev→test 流程实现 git 模式修正。
- resolved_by: worker_01
