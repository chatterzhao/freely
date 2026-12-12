---
schema_version: '1'
local_id: raw-20261210T102516Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IL1Y6N
    url: https://gitee.com/zhaoquan/freely/issues/IL1Y6N
    synced_at: ''
  github:
    issue_id: '5294'
    url: https://github.com/chatterzhao/freely/issues/5294
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T10:25:17Z'
updated_at: '2026-12-12T15:27:15+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T07:30:00Z'
closeout_note: 'duplicate/already-fixed — raw-20261210T102417Z (PR #435) added same-file cp guards in tooling-sync.sh; on develop'
severity: P1
---

# fix: sync-tooling 自举时对 config.toml 与 agent-roles.toml 同文件 cp 致终止

<!-- workflow_kind: fix -->

## 根因

`docs/system/workspace/scripts/runtime/freely` 的 `sync_project_tooling_from_source()`（`:6219`）在自举（source 与 target 为同一项目）时会对同一文件执行 `cp`：

- `:6247` `cp "$source_cfg" "$target_cfg"`（`.freely/config.toml`）
- `:6272` `cp "$_roles_src" "$_roles_dst"`（`docs/system/workspace/agents/agent-roles.toml`）

`:6254` 的 `bin` / `docs/system/workspace/scripts` / `docs/system/workspace/agents` 目录拷贝**有** `$_src_root != $_dst_root` 守卫，但上述两处 `cp` 在守卫之外。

## 影响

`cp` 对同一文件返回 1（实测：`cp: 'X' and 'X' are the same file`，rc=1）。`freely` 在 `:27` 开启 `set -euo pipefail`，`cmd_sync_tooling`（`:21782`）在 `:21798` 以普通命令调用该函数，因此自举下：

```
freely sync-tooling --source-project <self> --project <self>
```

会**直接终止**，且除 `cp` 自身 stderr 外没有可操作的错误信息。

## 与已修 issue 的关系

`docs/B1-docs/raw-20261208T155032Z/`（GH #5135 / Gitee IL0376）已修复 `sync_repo_hook_assets_from_source` 的 `source == target` 自举缺陷（hooks 全部变成 D）。本 issue 是**同一类缺陷的未修兄弟**：守卫只加在了 hook 同步与目录拷贝上，config 与 agent-roles 两条路径漏了。

## 修复方向

1. 把 `cp "$source_cfg" "$target_cfg"` 与 `cp "$_roles_src" "$_roles_dst"` 纳入同一个 `$_src_root != $_dst_root` 守卫，或各自加 `[[ "$a" != "$b" ]]` 前置判断。
2. 补一条回归测试：自举 `sync-tooling`（source == target）必须 rc=0 且不产生文件变更。

## 修复时的硬约束

`bin/check-runtime-size` 在 HEAD 已是 RED（`freely` 27309 行 > 预算 27166），修复需净减行或外抽。

## 关联

根目录表述统一见 `raw-20261210T102417Z`（freely_root / dev_project_root），其中「自举下已经出错的地方」一节记录了本条。

> **Freely 治理**：这是 raw issue `raw-20261210T102516Z`。实现前请用 `wt-create --raw-key 20261210T102516Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
