---
schema_version: '1'
local_id: raw-20261210T122017Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T122017Z-A
platform_ids:
  github:
    issue_id: '5324'
    url: https://github.com/chatterzhao/freely/issues/5324
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/command-wrapper/implementation-projection/raw-20261210T122017Z/issues/I-20261210T122017Z-A.md
last_synced_comment_at:
  github: '2026-12-10T13:37:33Z'
hash: ''
created_at: '2026-12-10T12:20:17Z'
updated_at: '2026-12-11T07:38:17Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T122017Z-A
source_candidate: ''
completed_at: '2026-12-10T13:30:00Z'
closeout_note: ''
severity: P2
---

# fix: 文档声明的 freely issue-index 子命令未接线（unknown command），并核对同类 bin 脚本路由

## 现象

AGENTS.md「常用工具路径」明确列出 `freely issue-index — Issue 索引管理`，并在同节声明「这些命令通过 `freely <name>` 调用，底层脚本位于 `bin/` 目录」。但实际执行 `freely issue-index` 直接报 `unknown command` 退出。

## 最小复现（本机 dev 源码树，FREELY_VERSION=20261210T1132Z-nightly）

```
$ cd <freely-project>
$ bin/freely issue-index
  ▸ freely [dev]
[.....Z] [ERROR] unknown command: issue-index
$ echo $?
1
```

底层脚本存在且是标准 thin wrapper（目标脚本也在）：

```
$ cat bin/issue-index
  exec bash "$ROOT_DIR/docs/system/workspace/scripts/lifecycle/issue-index" "$@"
$ ls docs/system/workspace/scripts/lifecycle/issue-index   # 存在
```

## 根因（源码级，双处分发均缺失）

1. `bin/freely` 的 thin-command 分发块显式拦截了 `meta/auth/docs/commands/issue-adopt/credentials-setup/wt-adopt-pr` 等，但**没有 `issue-index` 分支**（对照：`issue-adopt` 有），于是落到末尾 `exec .../scripts/runtime/freely "$@"`。
2. `scripts/runtime/freely` 的 `main()` `case "$cmd"` 分发表（约 27209 行起）内**没有 `issue-index)` 分支**，最终命中 `*) log_error "unknown command: $cmd"; usage; exit 1`（约 27302 行）。

即 `issue-index` 既不在 bin/freely 的 thin 分发清单，也不在 runtime 分发表，两处皆缺 → 必然 `unknown command`。`git log -S issue-index -- bin/freely` 无记录，判断为从未接线（文档先行、实现未跟）。

## 影响范围（是否比单条更大）

用 `freely <name> --help` 实测同样报 `unknown command` 的还有：`governance-merge-gate`、`governance-promotion-gate`、`governance-closeout-gate`、`merge-guarded`、`new-review`、`gitee-issue`、`issue-sync-bootstrap`（对应 bin 脚本均存在，但均无 `freely` 路由）。说明 `bin/` 脚本集合、`bin/freely` thin 分发清单、runtime 分发表、AGENTS「常用工具路径」四处存在系统性 drift（属「文档与实现错位」类）。其中 `issue-index` 是唯一在 AGENTS 中被明确写成 `freely issue-index` 的用户可见命令，故本 issue 以其为准，其余作为范围提示，不要求本条一并修。

## 期望 / 建议（需维护者定方向）

- 方案 1（推荐，符合 bin/freely 头注释「thin commands are dispatched here so the runtime monolith stays within its line budget」）：在 `bin/freely` thin 分发块为 `issue-index` 补 `exec "$ROOT_DIR/bin/issue-index" "$@"`（与 `issue-adopt` 同型）。
- 方案 2：若 `issue-index` 并非面向用户的 `freely` 子命令，则修正 AGENTS.md 该行，避免声明不可执行的命令。
- 无论哪种，建议顺带核对「同类无路由 bin 脚本」是补接线还是从文档移除，形成一致口径。

## 无退化边界 / 关联读者

- 仅改分发表或文档，不改 `scripts/lifecycle/issue-index` 本身逻辑。
- 关联校验：`bin/check-bin-projection`、`check-bin-*` 等对 bin 投影/分发的检查需保持通过。

## 验收

- 方案 1：`freely issue-index <子命令>` 可执行；或方案 2：AGENTS 不再声明该命令；
- 相关 check（check-bin-projection 等）保持通过。

> **Freely 治理**：这是 raw issue `raw-20261210T122017Z`。实现前请用 `wt-create --raw-key 20261210T122017Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261210T133727Z
- source: system
- event: promote_finalized
- children: ["I-20261210T122017Z-A"]

拆解为以下任务:
1. [I-20261210T122017Z-A](will-be-updated)
